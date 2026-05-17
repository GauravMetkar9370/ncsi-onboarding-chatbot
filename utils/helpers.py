"""
utils/helpers.py
----------------
Helper/utility functions used across the NCS Onboarding Chatbot.
Includes text cleaning, similarity scoring, and formatting utilities.
"""

import re
import time
import json
import csv
import os
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime


def clean_text(text: str) -> str:
    """
    Clean raw text by removing excessive whitespace, special characters,
    and normalizing line breaks. Used before embedding and retrieval.

    Args:
        text: Raw text string

    Returns:
        Cleaned text string
    """
    # Replace multiple newlines with double newline (preserve paragraph breaks)
    text = re.sub(r'\n{3,}', '\n\n', text)

    # Replace multiple spaces with single space
    text = re.sub(r' {2,}', ' ', text)

    # Remove leading/trailing whitespace
    text = text.strip()

    return text


def format_retrieved_chunks(chunks: List[Any]) -> str:
    """
    Format retrieved document chunks into a numbered context string
    for the LLM prompt.

    Args:
        chunks: List of LangChain Document objects

    Returns:
        Formatted string with numbered context sections
    """
    formatted = []
    for i, doc in enumerate(chunks, 1):
        # Extract metadata if available
        source = doc.metadata.get("source", "Unknown") if hasattr(doc, "metadata") else "Unknown"
        source_name = Path(source).name  # Just the filename, not full path

        # Format each chunk with its source
        chunk_text = f"[Context {i} - Source: {source_name}]\n{doc.page_content}"
        formatted.append(chunk_text)

    return "\n\n---\n\n".join(formatted)


def timer(func):
    """
    Decorator to measure function execution time.
    Returns both the function result and elapsed time.

    Usage:
        result, elapsed = timer(my_function)(args)
    """
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        elapsed = time.time() - start
        return result, elapsed
    return wrapper


def measure_time(func, *args, **kwargs):
    """
    Measure the execution time of a function call.

    Args:
        func: Function to call
        *args, **kwargs: Arguments to pass to the function

    Returns:
        Tuple of (result, elapsed_time_in_seconds)
    """
    start = time.time()
    result = func(*args, **kwargs)
    elapsed = round(time.time() - start, 4)
    return result, elapsed


def save_json(data: Any, filepath: str) -> None:
    """
    Save data as formatted JSON file.

    Args:
        data: Any JSON-serializable data
        filepath: Output file path
    """
    Path(filepath).parent.mkdir(parents=True, exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"✅ Saved JSON: {filepath}")


def load_json(filepath: str) -> Any:
    """
    Load JSON data from file.

    Args:
        filepath: Path to JSON file

    Returns:
        Parsed JSON data
    """
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def save_csv(data: List[Dict], filepath: str) -> None:
    """
    Save a list of dictionaries as a CSV file.

    Args:
        data: List of dictionaries (each dict = one row)
        filepath: Output file path
    """
    if not data:
        print("⚠️ No data to save to CSV.")
        return

    Path(filepath).parent.mkdir(parents=True, exist_ok=True)
    headers = list(data[0].keys())

    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(data)

    print(f"✅ Saved CSV: {filepath}")


def cosine_similarity_score(text1: str, text2: str) -> float:
    """
    Compute a simple word-overlap based similarity score between two texts.
    Used as a lightweight similarity metric (not true cosine similarity).
    For true cosine similarity, use embedding vectors.

    Args:
        text1: First text
        text2: Second text

    Returns:
        Float similarity score between 0 and 1
    """
    # Tokenize to lowercase words
    words1 = set(re.findall(r'\b\w+\b', text1.lower()))
    words2 = set(re.findall(r'\b\w+\b', text2.lower()))

    # Avoid division by zero
    if not words1 or not words2:
        return 0.0

    # Jaccard similarity: intersection / union
    intersection = words1 & words2
    union = words1 | words2

    return round(len(intersection) / len(union), 4)


def compute_faithfulness(response: str, context_chunks: List[str]) -> float:
    """
    Estimate faithfulness: how much of the response is grounded in context.
    Uses word overlap heuristic.

    Args:
        response: LLM generated response
        context_chunks: List of retrieved context strings

    Returns:
        Faithfulness score between 0 and 1
    """
    if not context_chunks or not response:
        return 0.0

    # Combine all context into one string
    full_context = " ".join(context_chunks)

    return cosine_similarity_score(response, full_context)


def compute_answer_relevance(question: str, answer: str) -> float:
    """
    Estimate answer relevance: how well the answer addresses the question.

    Args:
        question: User's question
        answer: LLM generated answer

    Returns:
        Relevance score between 0 and 1
    """
    return cosine_similarity_score(question, answer)


def compute_context_relevance(question: str, context_chunks: List[str]) -> float:
    """
    Estimate context relevance: how relevant the retrieved chunks are to the question.

    Args:
        question: User's question
        context_chunks: List of retrieved context strings

    Returns:
        Average relevance score between 0 and 1
    """
    if not context_chunks:
        return 0.0

    scores = [cosine_similarity_score(question, chunk) for chunk in context_chunks]
    return round(sum(scores) / len(scores), 4)


def detect_hallucination(response: str, context_chunks: List[str]) -> Dict[str, Any]:
    """
    Simple hallucination detection based on context grounding.
    If faithfulness score is low, the response may contain hallucinations.

    Args:
        response: LLM generated response
        context_chunks: Retrieved context chunks

    Returns:
        Dict with hallucination flag and confidence score
    """
    faithfulness = compute_faithfulness(response, context_chunks)

    # Threshold: below 0.15 suggests significant hallucination risk
    is_hallucinated = faithfulness < 0.15

    return {
        "is_hallucinated": is_hallucinated,
        "faithfulness_score": faithfulness,
        "risk_level": "HIGH" if faithfulness < 0.10 else "MEDIUM" if faithfulness < 0.20 else "LOW"
    }


def get_timestamp() -> str:
    """Return current timestamp string for filenames."""
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def format_metrics_for_display(metrics: Dict[str, float]) -> str:
    """
    Format a metrics dictionary into a human-readable string.

    Args:
        metrics: Dict of metric_name -> score

    Returns:
        Formatted string
    """
    lines = ["📊 Evaluation Metrics:", "─" * 30]
    for key, value in metrics.items():
        if isinstance(value, float):
            lines.append(f"  {key:<25} {value:.4f}")
        else:
            lines.append(f"  {key:<25} {value}")
    return "\n".join(lines)
