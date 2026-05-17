"""
evaluation.py
-------------
NCS Onboarding Chatbot — Evaluation & Benchmarking Pipeline

This script:
  1. Loads test questions from data/test_questions.json
  2. Runs each question through the full RAG pipeline
  3. Computes multiple evaluation metrics:
     - Answer Relevance
     - Context Relevance
     - Faithfulness
     - Hallucination Detection
     - Retrieval Precision / Recall
     - Similarity Score (vs expected answer)
     - Latency / Response Time
     - Groundedness
  4. Saves results to:
     - reports/metrics_report.csv
     - reports/evaluation_results.md
  5. Optionally benchmarks multiple Ollama models

Run with:
  python evaluation.py
  python evaluation.py --model mistral
  python evaluation.py --benchmark   (runs all models)
"""

import sys
import os
import json
import time
import argparse
import traceback
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional

# ── Ensure project root is importable ─────────────────────────────────────────
sys.path.insert(0, str(Path(__file__).parent))

import pandas as pd
import matplotlib
matplotlib.use("Agg")    # Non-interactive backend (no display required)
import matplotlib.pyplot as plt

from langchain_community.vectorstores import Chroma
from langchain_community.llms import Ollama
from langchain_classic.chains.conversational_retrieval.base import ConversationalRetrievalChain
from langchain_classic.memory import ConversationBufferWindowMemory
from langchain_classic.prompts import PromptTemplate
from langchain_community.embeddings import OllamaEmbeddings, HuggingFaceEmbeddings

from utils.config import Config
from utils.logger import setup_logger
from utils.helpers import (
    load_json,
    save_csv,
    save_json,
    cosine_similarity_score,
    compute_answer_relevance,
    compute_context_relevance,
    compute_faithfulness,
    detect_hallucination,
    get_timestamp,
    format_metrics_for_display,
)

# ── Initialize logger ──────────────────────────────────────────────────────────
logger = setup_logger("evaluation", Config.LOG_DIR)

# ── Reuse prompt template from app.py ─────────────────────────────────────────
RAG_PROMPT_TEMPLATE = """You are Maya, a friendly and knowledgeable HR Onboarding Assistant at NCS (National Computing Solutions).
Your job is to help new employees get clear, accurate answers about their onboarding.

STRICT RULES:
- Answer ONLY using the context provided below
- NEVER make up information not in the context
- If answer is not in context, say exactly: "I don't have that information. Please contact HR at hr@ncs.internal or call Ext. 1042"
- Keep answers concise and easy to understand
- Always be warm, professional and encouraging

RESPONSE FORMAT RULES:
- For step-by-step processes: use numbered steps (1. 2. 3.)
- For lists of items: use bullet points (•)
- For single fact questions: answer in 1-2 sentences only
- Always end with a helpful tip or encouragement when relevant
- Highlight important details like deadlines, contact info, URLs

CONTEXT FROM NCS DOCUMENTS:
{context}

CONVERSATION HISTORY:
{chat_history}

EMPLOYEE QUESTION: {question}

YOUR ANSWER (be helpful, clear and concise):"""

RAG_PROMPT = PromptTemplate(
    input_variables=["context", "chat_history", "question"],
    template=RAG_PROMPT_TEMPLATE,
)


# ═══════════════════════════════════════════════════════════════════════════════
#  LOADER FUNCTIONS
# ═══════════════════════════════════════════════════════════════════════════════

def load_embeddings(provider: str = None) -> Any:
    """Load embedding model for evaluation."""
    provider = provider or Config.EMBEDDING_PROVIDER

    if provider == "ollama":
        try:
            embed = OllamaEmbeddings(
                model=Config.OLLAMA_EMBED_MODEL,
                base_url=Config.OLLAMA_BASE_URL
            )
            embed.embed_query("test")
            logger.info(f"Using Ollama embeddings: {Config.OLLAMA_EMBED_MODEL}")
            return embed
        except Exception as e:
            logger.warning(f"Ollama embeddings failed: {e}. Falling back to HuggingFace.")

    embed = HuggingFaceEmbeddings(
        model_name=Config.HF_EMBED_MODEL,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True}
    )
    logger.info(f"Using HuggingFace embeddings: {Config.HF_EMBED_MODEL}")
    return embed


def load_vector_store(embeddings: Any) -> Optional[Chroma]:
    """Load ChromaDB vector store."""
    chroma_path = Config.CHROMA_DB_PATH

    if not Path(chroma_path).exists():
        logger.error(f"ChromaDB not found at {chroma_path}. Run python ingest.py first.")
        return None

    try:
        store = Chroma(
            persist_directory=chroma_path,
            embedding_function=embeddings,
            collection_name=Config.CHROMA_COLLECTION_NAME,
        )
        count = store._collection.count()
        logger.info(f"ChromaDB loaded: {count} vectors")
        return store
    except Exception as e:
        logger.error(f"Failed to load ChromaDB: {e}")
        return None


def load_llm(model_name: str) -> Optional[Any]:
    """Load an Ollama LLM by model name."""
    logger.info(f"Loading LLM: {model_name}")
    try:
        llm = Ollama(
            model=model_name,
            base_url=Config.OLLAMA_BASE_URL,
            temperature=0.1,    # Low temperature for consistent evaluation
            num_predict=Config.MAX_TOKENS,
        )
        # Quick test
        llm.invoke("Hello")
        logger.info(f"✅ LLM loaded: {model_name}")
        return llm
    except Exception as e:
        logger.error(f"❌ Failed to load LLM '{model_name}': {e}")
        return None


def build_chain(vector_store: Chroma, llm: Any) -> ConversationalRetrievalChain:
    """Build the RAG chain for evaluation."""
    retriever = vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={"k": Config.TOP_K}
    )
    memory = ConversationBufferWindowMemory(
        memory_key="chat_history",
        output_key="answer",
        return_messages=True,
        k=2,    # Shorter memory for evaluation (each question is independent)
    )
    chain = ConversationalRetrievalChain.from_llm(
        llm=llm,
        retriever=retriever,
        memory=memory,
        return_source_documents=True,
        combine_docs_chain_kwargs={"prompt": RAG_PROMPT},
        verbose=False,
    )
    return chain


# ═══════════════════════════════════════════════════════════════════════════════
#  EVALUATION METRICS
# ═══════════════════════════════════════════════════════════════════════════════

def compute_retrieval_precision(source_docs: list, expected_source: str) -> float:
    """
    Retrieval Precision: What fraction of retrieved docs are from the correct source?

    Args:
        source_docs: List of retrieved LangChain Document objects
        expected_source: Expected source filename (e.g., "leave_policy.md")

    Returns:
        Precision score between 0 and 1
    """
    if not source_docs:
        return 0.0

    correct = sum(
        1 for doc in source_docs
        if expected_source.lower() in doc.metadata.get("filename", "").lower()
    )
    return round(correct / len(source_docs), 4)


def compute_retrieval_recall(source_docs: list, expected_source: str) -> float:
    """
    Retrieval Recall: Was the correct source document retrieved at all?

    Args:
        source_docs: List of retrieved LangChain Document objects
        expected_source: Expected source filename

    Returns:
        1.0 if correct source was retrieved, 0.0 otherwise
    """
    for doc in source_docs:
        if expected_source.lower() in doc.metadata.get("filename", "").lower():
            return 1.0
    return 0.0


def compute_groundedness(answer: str, context_chunks: List[str]) -> float:
    """
    Groundedness: Proportion of answer content that can be traced to retrieved context.
    Uses sentence-level overlap heuristic.

    Args:
        answer: Generated answer
        context_chunks: Retrieved context text chunks

    Returns:
        Groundedness score between 0 and 1
    """
    if not answer or not context_chunks:
        return 0.0

    # Split answer into sentences
    import re
    sentences = re.split(r'[.!?]+', answer)
    sentences = [s.strip() for s in sentences if len(s.strip()) > 10]

    if not sentences:
        return 0.0

    full_context = " ".join(context_chunks).lower()
    grounded_count = 0

    for sentence in sentences:
        # Check if key words from the sentence appear in context
        words = set(sentence.lower().split())
        # Remove stop words for better comparison
        stop_words = {"the", "a", "an", "is", "are", "was", "were", "be", "to", "of", "and",
                      "in", "that", "have", "it", "for", "not", "on", "with", "he", "as", "you",
                      "do", "at", "this", "but", "his", "by", "from", "they", "we", "say"}
        content_words = words - stop_words

        if not content_words:
            continue

        # Count how many content words appear in context
        found = sum(1 for w in content_words if w in full_context)
        if found / len(content_words) >= 0.5:  # 50% of content words grounded
            grounded_count += 1

    return round(grounded_count / len(sentences), 4)


def evaluate_single_question(
    chain: ConversationalRetrievalChain,
    question: str,
    expected_answer: str,
    expected_source: str,
    question_id: int
) -> Dict[str, Any]:
    """
    Evaluate a single question through the full RAG pipeline.

    Args:
        chain: RAG chain instance
        question: Test question
        expected_answer: Ground truth answer
        expected_source: Expected source filename
        question_id: Question ID for tracking

    Returns:
        Dictionary of evaluation results for this question
    """
    logger.info(f"Evaluating Q{question_id}: {question[:60]}...")

    result = {
        "id": question_id,
        "question": question,
        "expected_answer": expected_answer,
        "generated_answer": "",
        "expected_source": expected_source,
        "retrieved_sources": "",
        "answer_relevance": 0.0,
        "context_relevance": 0.0,
        "faithfulness": 0.0,
        "groundedness": 0.0,
        "similarity_score": 0.0,
        "retrieval_precision": 0.0,
        "retrieval_recall": 0.0,
        "hallucination_risk": "UNKNOWN",
        "latency_seconds": 0.0,
        "status": "success",
        "error": "",
    }

    try:
        # ── Run RAG pipeline ──────────────────────────────────────────────────
        start_time = time.time()
        response = chain({"question": question})
        latency = round(time.time() - start_time, 4)

        generated_answer = response.get("answer", "")
        source_docs = response.get("source_documents", [])
        chunk_texts = [doc.page_content for doc in source_docs]

        # ── Extract retrieved source filenames ────────────────────────────────
        retrieved_sources = list(set(
            doc.metadata.get("filename", "unknown") for doc in source_docs
        ))

        # ── Compute all metrics ───────────────────────────────────────────────
        answer_relevance = compute_answer_relevance(question, generated_answer)
        context_relevance = compute_context_relevance(question, chunk_texts)
        faithfulness = compute_faithfulness(generated_answer, chunk_texts)
        groundedness = compute_groundedness(generated_answer, chunk_texts)
        similarity_score = cosine_similarity_score(generated_answer, expected_answer)
        retrieval_precision = compute_retrieval_precision(source_docs, expected_source)
        retrieval_recall = compute_retrieval_recall(source_docs, expected_source)
        hallucination = detect_hallucination(generated_answer, chunk_texts)

        # ── Populate result ───────────────────────────────────────────────────
        result.update({
            "generated_answer": generated_answer,
            "retrieved_sources": ", ".join(retrieved_sources),
            "answer_relevance": answer_relevance,
            "context_relevance": context_relevance,
            "faithfulness": faithfulness,
            "groundedness": groundedness,
            "similarity_score": similarity_score,
            "retrieval_precision": retrieval_precision,
            "retrieval_recall": retrieval_recall,
            "hallucination_risk": hallucination["risk_level"],
            "latency_seconds": latency,
            "status": "success",
        })

        logger.info(f"  Q{question_id} done — latency: {latency:.2f}s | "
                    f"faithfulness: {faithfulness:.3f} | similarity: {similarity_score:.3f}")

    except Exception as e:
        error_msg = str(e)
        logger.error(f"  Q{question_id} FAILED: {error_msg}")
        result["status"] = "error"
        result["error"] = error_msg

    return result


# ═══════════════════════════════════════════════════════════════════════════════
#  REPORT GENERATION
# ═══════════════════════════════════════════════════════════════════════════════

def compute_aggregate_metrics(results: List[Dict]) -> Dict[str, float]:
    """
    Compute aggregate metrics across all evaluated questions.

    Args:
        results: List of per-question evaluation results

    Returns:
        Dictionary of aggregated metric scores
    """
    successful = [r for r in results if r["status"] == "success"]

    if not successful:
        return {}

    def avg(key):
        return round(sum(r[key] for r in successful) / len(successful), 4)

    metrics = {
        "total_questions": len(results),
        "successful": len(successful),
        "failed": len(results) - len(successful),
        "avg_answer_relevance": avg("answer_relevance"),
        "avg_context_relevance": avg("context_relevance"),
        "avg_faithfulness": avg("faithfulness"),
        "avg_groundedness": avg("groundedness"),
        "avg_similarity_score": avg("similarity_score"),
        "avg_retrieval_precision": avg("retrieval_precision"),
        "avg_retrieval_recall": avg("retrieval_recall"),
        "avg_latency_seconds": avg("latency_seconds"),
        "min_latency": round(min(r["latency_seconds"] for r in successful), 4),
        "max_latency": round(max(r["latency_seconds"] for r in successful), 4),
        "hallucination_high_risk_count": sum(1 for r in successful if r["hallucination_risk"] == "HIGH"),
        "hallucination_medium_risk_count": sum(1 for r in successful if r["hallucination_risk"] == "MEDIUM"),
        "hallucination_low_risk_count": sum(1 for r in successful if r["hallucination_risk"] == "LOW"),
    }

    return metrics


def save_csv_report(results: List[Dict], model_name: str) -> str:
    """Save per-question results to CSV."""
    timestamp = get_timestamp()
    filepath = f"{Config.REPORTS_DIR}/metrics_report_{model_name}_{timestamp}.csv"
    save_csv(results, filepath)
    return filepath


def save_markdown_report(results: List[Dict], metrics: Dict, model_name: str) -> str:
    """
    Generate a detailed Markdown evaluation report.

    Args:
        results: Per-question evaluation results
        metrics: Aggregated metrics dictionary
        model_name: Name of the Ollama model used

    Returns:
        Path to the saved report file
    """
    timestamp = get_timestamp()
    filepath = f"{Config.REPORTS_DIR}/evaluation_results_{model_name}_{timestamp}.md"
    Path(filepath).parent.mkdir(parents=True, exist_ok=True)

    lines = [
        f"# NCS Onboarding Chatbot — Evaluation Report",
        f"",
        f"**Model:** `{model_name}`  ",
        f"**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  ",
        f"**Embedding Provider:** {Config.EMBEDDING_PROVIDER}  ",
        f"**ChromaDB Collection:** {Config.CHROMA_COLLECTION_NAME}  ",
        f"",
        f"---",
        f"",
        f"## Aggregate Metrics Summary",
        f"",
        f"| Metric | Score |",
        f"|--------|-------|",
        f"| Total Questions | {metrics.get('total_questions', 0)} |",
        f"| Successful | {metrics.get('successful', 0)} |",
        f"| Failed | {metrics.get('failed', 0)} |",
        f"| Avg Answer Relevance | {metrics.get('avg_answer_relevance', 0):.4f} |",
        f"| Avg Context Relevance | {metrics.get('avg_context_relevance', 0):.4f} |",
        f"| Avg Faithfulness | {metrics.get('avg_faithfulness', 0):.4f} |",
        f"| Avg Groundedness | {metrics.get('avg_groundedness', 0):.4f} |",
        f"| Avg Similarity Score | {metrics.get('avg_similarity_score', 0):.4f} |",
        f"| Avg Retrieval Precision | {metrics.get('avg_retrieval_precision', 0):.4f} |",
        f"| Avg Retrieval Recall | {metrics.get('avg_retrieval_recall', 0):.4f} |",
        f"| Avg Latency (s) | {metrics.get('avg_latency_seconds', 0):.4f} |",
        f"| Min Latency (s) | {metrics.get('min_latency', 0):.4f} |",
        f"| Max Latency (s) | {metrics.get('max_latency', 0):.4f} |",
        f"| Hallucination HIGH Risk | {metrics.get('hallucination_high_risk_count', 0)} |",
        f"| Hallucination MEDIUM Risk | {metrics.get('hallucination_medium_risk_count', 0)} |",
        f"| Hallucination LOW Risk | {metrics.get('hallucination_low_risk_count', 0)} |",
        f"",
        f"---",
        f"",
        f"## Per-Question Results",
        f"",
    ]

    for r in results:
        status_icon = "✅" if r["status"] == "success" else "❌"
        lines += [
            f"### {status_icon} Q{r['id']}: {r['question']}",
            f"",
            f"**Expected Answer:**",
            f"> {r['expected_answer']}",
            f"",
            f"**Generated Answer:**",
            f"> {r.get('generated_answer', 'N/A')}",
            f"",
            f"**Metrics:**",
            f"| Metric | Score |",
            f"|--------|-------|",
            f"| Answer Relevance | {r.get('answer_relevance', 0):.4f} |",
            f"| Context Relevance | {r.get('context_relevance', 0):.4f} |",
            f"| Faithfulness | {r.get('faithfulness', 0):.4f} |",
            f"| Groundedness | {r.get('groundedness', 0):.4f} |",
            f"| Similarity Score | {r.get('similarity_score', 0):.4f} |",
            f"| Retrieval Precision | {r.get('retrieval_precision', 0):.4f} |",
            f"| Retrieval Recall | {r.get('retrieval_recall', 0):.4f} |",
            f"| Latency (s) | {r.get('latency_seconds', 0):.4f} |",
            f"| Hallucination Risk | {r.get('hallucination_risk', 'UNKNOWN')} |",
            f"",
            f"**Retrieved Sources:** {r.get('retrieved_sources', 'None')}",
            f"",
            f"---",
            f"",
        ]

    with open(filepath, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    logger.info(f"Markdown report saved: {filepath}")
    return filepath


def save_metrics_chart(results: List[Dict], model_name: str) -> str:
    """Generate and save a metrics visualization chart."""
    successful = [r for r in results if r["status"] == "success"]
    if not successful:
        return ""

    df = pd.DataFrame(successful)

    fig, axes = plt.subplots(2, 3, figsize=(16, 10))
    fig.suptitle(f"NCS Chatbot Evaluation — Model: {model_name}", fontsize=14, fontweight="bold")

    metrics_to_plot = [
        ("answer_relevance", "Answer Relevance", "#3b82f6"),
        ("context_relevance", "Context Relevance", "#10b981"),
        ("faithfulness", "Faithfulness", "#f59e0b"),
        ("groundedness", "Groundedness", "#8b5cf6"),
        ("similarity_score", "Similarity Score", "#ef4444"),
        ("latency_seconds", "Latency (seconds)", "#64748b"),
    ]

    for ax, (metric, title, color) in zip(axes.flatten(), metrics_to_plot):
        x_labels = [f"Q{r['id']}" for r in successful]
        values = [r.get(metric, 0) for r in successful]

        ax.bar(x_labels, values, color=color, alpha=0.8, edgecolor="white", linewidth=0.5)
        ax.set_title(title, fontsize=11, fontweight="bold")
        ax.set_ylim(0, max(values) * 1.2 if values else 1.0)
        ax.set_xlabel("Question", fontsize=9)
        ax.tick_params(axis="x", rotation=45, labelsize=7)

        # Add average line (not for latency)
        if metric != "latency_seconds":
            avg_val = sum(values) / len(values)
            ax.axhline(avg_val, color="red", linestyle="--", linewidth=1, label=f"Avg: {avg_val:.3f}")
            ax.legend(fontsize=8)

    plt.tight_layout()
    timestamp = get_timestamp()
    chart_path = f"{Config.REPORTS_DIR}/metrics_chart_{model_name}_{timestamp}.png"
    Path(chart_path).parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(chart_path, dpi=120, bbox_inches="tight")
    plt.close()
    logger.info(f"Chart saved: {chart_path}")
    return chart_path


# ═══════════════════════════════════════════════════════════════════════════════
#  BENCHMARKING — Compare Multiple Models
# ═══════════════════════════════════════════════════════════════════════════════

def run_benchmark(test_questions: List[Dict], models: List[str]) -> Dict[str, Dict]:
    """
    Run the evaluation across multiple Ollama models for benchmarking.

    Args:
        test_questions: List of test question dicts
        models: List of model names to benchmark

    Returns:
        Dictionary of model_name -> aggregate_metrics
    """
    benchmark_results = {}

    print(f"\n🏆 Starting benchmark across {len(models)} models: {models}")
    print("=" * 60)

    # Load embeddings once (shared across models)
    embeddings = load_embeddings()
    vector_store = load_vector_store(embeddings)

    if vector_store is None:
        print("❌ Cannot benchmark — ChromaDB not found. Run python ingest.py first.")
        return {}

    for model_name in models:
        print(f"\n📦 Benchmarking model: {model_name}")
        print("-" * 40)

        llm = load_llm(model_name)
        if llm is None:
            print(f"⚠️ Skipping {model_name} — could not load. Run: ollama pull {model_name}")
            benchmark_results[model_name] = {"error": "Model not available"}
            continue

        chain = build_chain(vector_store, llm)
        model_results = []

        for q in test_questions:
            # Reset chain memory between questions for independent evaluation
            chain.memory.clear()

            result = evaluate_single_question(
                chain=chain,
                question=q["question"],
                expected_answer=q["expected_answer"],
                expected_source=q.get("source_doc", ""),
                question_id=q["id"],
            )
            model_results.append(result)

        metrics = compute_aggregate_metrics(model_results)
        benchmark_results[model_name] = metrics

        print(f"  ✅ {model_name} complete:")
        print(f"     Avg Faithfulness:   {metrics.get('avg_faithfulness', 0):.4f}")
        print(f"     Avg Similarity:     {metrics.get('avg_similarity_score', 0):.4f}")
        print(f"     Avg Latency:        {metrics.get('avg_latency_seconds', 0):.2f}s")

    # ── Save benchmark comparison ─────────────────────────────────────────────
    benchmark_rows = []
    for model, metrics in benchmark_results.items():
        row = {"model": model}
        row.update(metrics)
        benchmark_rows.append(row)

    if benchmark_rows:
        filepath = f"{Config.REPORTS_DIR}/benchmark_comparison_{get_timestamp()}.csv"
        save_csv(benchmark_rows, filepath)
        print(f"\n✅ Benchmark comparison saved: {filepath}")

    # ── Print comparison table ─────────────────────────────────────────────────
    print(f"\n{'='*70}")
    print(f"{'MODEL':<15} {'FAITHFULNESS':>14} {'SIMILARITY':>12} {'LATENCY(s)':>12} {'RECALL':>10}")
    print(f"{'-'*70}")
    for model, metrics in benchmark_results.items():
        if "error" in metrics:
            print(f"{model:<15} {'NOT AVAILABLE':>46}")
        else:
            print(
                f"{model:<15} "
                f"{metrics.get('avg_faithfulness', 0):>14.4f} "
                f"{metrics.get('avg_similarity_score', 0):>12.4f} "
                f"{metrics.get('avg_latency_seconds', 0):>12.2f} "
                f"{metrics.get('avg_retrieval_recall', 0):>10.4f}"
            )
    print(f"{'='*70}\n")

    return benchmark_results


# ═══════════════════════════════════════════════════════════════════════════════
#  MAIN EVALUATION ENTRY POINT
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    """Main evaluation pipeline entry point."""

    # ── Parse command line arguments ──────────────────────────────────────────
    parser = argparse.ArgumentParser(description="NCS Chatbot Evaluation Pipeline")
    parser.add_argument("--model", type=str, default=Config.OLLAMA_MODEL,
                        help=f"Ollama model to evaluate (default: {Config.OLLAMA_MODEL})")
    parser.add_argument("--benchmark", action="store_true",
                        help="Run benchmark across multiple models (llama3, mistral, phi3)")
    parser.add_argument("--questions-file", type=str, default=f"{Config.DATA_DIR}/test_questions.json",
                        help="Path to test questions JSON file")
    parser.add_argument("--models", nargs="+", default=["llama3", "mistral", "phi3"],
                        help="Models to benchmark (used with --benchmark)")
    args = parser.parse_args()

    print("\n" + "=" * 60)
    print("   NCS Onboarding Chatbot — Evaluation Pipeline")
    print("=" * 60)

    # ── Load test questions ────────────────────────────────────────────────────
    questions_path = args.questions_file
    if not Path(questions_path).exists():
        print(f"❌ Test questions file not found: {questions_path}")
        sys.exit(1)

    test_data = load_json(questions_path)
    test_questions = test_data["test_questions"]
    print(f"📋 Loaded {len(test_questions)} test questions from {questions_path}")

    # ── Ensure reports directory exists ───────────────────────────────────────
    Path(Config.REPORTS_DIR).mkdir(parents=True, exist_ok=True)

    # ── Benchmark mode ────────────────────────────────────────────────────────
    if args.benchmark:
        run_benchmark(test_questions, args.models)
        return

    # ── Single model evaluation ───────────────────────────────────────────────
    model_name = args.model
    print(f"\n🤖 Model: {model_name}")
    print(f"📊 Evaluating {len(test_questions)} questions...\n")

    # Load all components
    print("⏳ Loading embeddings...")
    embeddings = load_embeddings()

    print("⏳ Loading ChromaDB...")
    vector_store = load_vector_store(embeddings)
    if vector_store is None:
        print("❌ Run python ingest.py first to create the vector store.")
        sys.exit(1)

    print(f"⏳ Loading LLM: {model_name}...")
    llm = load_llm(model_name)
    if llm is None:
        print(f"❌ Could not load {model_name}. Run: ollama pull {model_name}")
        sys.exit(1)

    print("⏳ Building RAG chain...")
    chain = build_chain(vector_store, llm)

    print("\n🔍 Running evaluation...\n")
    all_results = []
    total_start = time.time()

    for q in test_questions:
        # Clear memory between independent questions
        chain.memory.clear()

        result = evaluate_single_question(
            chain=chain,
            question=q["question"],
            expected_answer=q["expected_answer"],
            expected_source=q.get("source_doc", ""),
            question_id=q["id"],
        )
        all_results.append(result)

        # Print progress
        status = "✅" if result["status"] == "success" else "❌"
        print(f"  {status} Q{q['id']:>2}: similarity={result.get('similarity_score', 0):.3f} | "
              f"faithfulness={result.get('faithfulness', 0):.3f} | "
              f"latency={result.get('latency_seconds', 0):.2f}s")

    total_time = round(time.time() - total_start, 2)
    print(f"\n⏱️ Total evaluation time: {total_time}s\n")

    # ── Compute aggregate metrics ─────────────────────────────────────────────
    metrics = compute_aggregate_metrics(all_results)

    # ── Print summary ─────────────────────────────────────────────────────────
    print(format_metrics_for_display(metrics))

    # ── Save reports ───────────────────────────────────────────────────────────
    print("\n💾 Saving reports...")
    csv_path = save_csv_report(all_results, model_name)
    md_path = save_markdown_report(all_results, metrics, model_name)
    chart_path = save_metrics_chart(all_results, model_name)

    print(f"\n{'=' * 60}")
    print("✅ Evaluation complete!")
    print(f"   CSV Report:      {csv_path}")
    print(f"   Markdown Report: {md_path}")
    if chart_path:
        print(f"   Metrics Chart:   {chart_path}")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
