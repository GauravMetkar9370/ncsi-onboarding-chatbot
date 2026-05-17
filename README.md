# 🏢 NCS Onboarding Chatbot

> A fully local, production-grade RAG-based HR onboarding chatbot for NCS (National Computing Solutions).
> Built with LangChain, ChromaDB, Ollama, and Streamlit.

---

## 🌟 Overview

The NCS Onboarding Chatbot helps new employees get instant answers to onboarding-related questions using:

- **RAG (Retrieval-Augmented Generation)**: Finds relevant information from internal documents before generating responses
- **100% Local**: No cloud APIs, no data leaves your machine
- **Conversational Memory**: Remembers previous questions in the same session
- **Evaluation Framework**: Measures answer quality with 10+ metrics
- **Multi-Model Support**: Works with llama3, mistral, phi3, and more

---

## 🗂️ Project Structure

```
ncs_onboarding_chatbot/
│
├── app.py                    # 🚀 Main Streamlit application (chat UI + eval dashboard)
├── ingest.py                 # 📥 Document ingestion pipeline (run first!)
├── evaluation.py             # 📊 Evaluation & benchmarking pipeline
├── requirements.txt          # 📦 Python dependencies
├── .env                      # ⚙️ Configuration (edit this!)
├── README.md                 # 📖 This file
├── setup_guide.md            # 🛠️ Detailed setup instructions
│
├── data/                     # 📂 Onboarding documents (Markdown)
│   ├── leave_policy.md       # 🏖️ NCS leave types and rules
│   ├── vpn_setup.md          # 🔐 VPN setup for all platforms
│   ├── laptop_setup.md       # 💻 New laptop configuration guide
│   ├── onboarding_steps.md   # 📋 Day 1 to Week 2 onboarding steps
│   ├── project_access.md     # 🔑 GitLab, JIRA, cloud access guide
│   ├── internal_tools.md     # 🛠️ All internal tools reference
│   └── test_questions.json   # 🧪 25 test questions for evaluation
│
├── utils/                    # 🔧 Shared utilities
│   ├── __init__.py
│   ├── config.py             # Configuration loader (.env)
│   ├── logger.py             # Logging setup
│   └── helpers.py            # Utility functions (metrics, file I/O)
│
├── chroma_db/                # 💾 ChromaDB vector store (auto-created by ingest.py)
├── logs/                     # 📝 Log files (auto-created)
└── reports/                  # 📈 Evaluation reports (auto-created)
```

---

## 🛠️ Tech Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Frontend** | Streamlit | Chat UI, evaluation dashboard |
| **Framework** | LangChain | RAG pipeline orchestration |
| **LLM** | Ollama (llama3/mistral/phi3) | Local response generation |
| **Embeddings** | Ollama (nomic-embed-text) or HuggingFace | Text vectorization |
| **Vector DB** | ChromaDB | Semantic search index |
| **Data** | Pandas, Matplotlib | Evaluation analytics |
| **Config** | python-dotenv | Environment variable management |

---

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- 8GB+ RAM (16GB recommended for llama3)
- [Ollama](https://ollama.com) installed

### 1. Install Python dependencies

```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Install Ollama and pull models

```bash
# Pull embedding model (required)
ollama pull nomic-embed-text

# Pull at least one LLM
ollama pull llama3     # Best quality (~4.7GB)
ollama pull mistral    # Faster (~4.1GB)
ollama pull phi3       # Lightweight (~2.3GB)
```

### 3. Ingest documents

```bash
python ingest.py
```

### 4. Start the chatbot

```bash
streamlit run app.py
```

Open: **http://localhost:8501**

---

## 💬 Features

### Chat Interface
- Natural language Q&A
- Conversation memory (remembers last 5 exchanges)
- Source document citations
- Response time tracking
- One-click suggested questions
- Clear chat button

### Sidebar Settings
- Model selection (llama3, mistral, phi3, etc.)
- Top-K retrieval tuning
- Temperature control
- System status indicator
- Session statistics
- Quick links to internal portals

### Evaluation Dashboard
- Live metrics from your session
- Per-question scorecard table
- Metrics trend charts
- Latency bar charts
- Hallucination risk distribution
- CSV export
- Load saved reports

---

## 📊 Evaluation Metrics

| Metric | Description |
|--------|-------------|
| **Answer Relevance** | How well the answer addresses the question |
| **Context Relevance** | How relevant the retrieved chunks are |
| **Faithfulness** | How grounded the response is in context |
| **Groundedness** | Sentence-level grounding in retrieved docs |
| **Hallucination Detection** | Risk assessment (LOW/MEDIUM/HIGH) |
| **Retrieval Precision** | Fraction of retrieved docs from correct source |
| **Retrieval Recall** | Was the correct source doc retrieved? |
| **Similarity Score** | Answer vs. expected answer overlap |
| **Response Time** | End-to-end latency in seconds |

---

## 🧪 Running Evaluation

```bash
# Evaluate with default model
python evaluation.py

# Evaluate with specific model
python evaluation.py --model mistral

# Benchmark all models
python evaluation.py --benchmark

# Benchmark specific models
python evaluation.py --benchmark --models llama3 mistral phi3
```

### Sample Benchmark Output

```
======================================================================
MODEL           FAITHFULNESS   SIMILARITY   LATENCY(s)     RECALL
----------------------------------------------------------------------
llama3              0.3241       0.2890        12.45       0.8200
mistral             0.3015       0.2710        10.22       0.8000
phi3                0.2698       0.2450         5.33       0.7400
======================================================================
```

---

## 📚 Sample Questions

```
✅ "How many days of annual leave do I get?"
✅ "How do I set up VPN on Windows?"
✅ "What is the maternity leave policy?"
✅ "How do I get access to GitLab?"
✅ "What mandatory training must I complete in week 1?"
✅ "What software must I install on my laptop?"
✅ "How do I raise an IT support ticket?"
✅ "What is the JIRA workflow?"
✅ "How many sick leave days am I entitled to?"
✅ "How do I reset my laptop password?"
```

---

## ⚙️ Configuration Reference

All settings are in `.env`:

| Variable | Default | Description |
|----------|---------|-------------|
| `OLLAMA_MODEL` | `llama3` | LLM model for generation |
| `OLLAMA_EMBED_MODEL` | `nomic-embed-text` | Embedding model |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama server URL |
| `EMBEDDING_PROVIDER` | `ollama` | `ollama` or `huggingface` |
| `CHROMA_DB_PATH` | `./chroma_db` | Vector DB location |
| `CHUNK_SIZE` | `800` | Text chunk size (chars) |
| `CHUNK_OVERLAP` | `150` | Chunk overlap (chars) |
| `TOP_K` | `4` | Chunks to retrieve per query |
| `TEMPERATURE` | `0.1` | LLM temperature (0–1) |
| `MAX_TOKENS` | `1024` | Max response length |

---

## 📝 Logging

All events are logged to `logs/chatbot_YYYYMMDD.log`:

```
2024-01-15 10:32:15 | INFO     | app | USER QUERY: How many sick leave days?
2024-01-15 10:32:15 | INFO     | app | RETRIEVED CHUNKS (4):
2024-01-15 10:32:27 | INFO     | app | LLM RESPONSE: NCS provides 7 days of sick leave...
2024-01-15 10:32:27 | INFO     | app | LATENCY: 12.340 seconds
```

---

## 📁 Generated Reports

After running `python evaluation.py`:

```
reports/
├── metrics_report_llama3_20240115_103215.csv       ← Per-question metrics table
├── evaluation_results_llama3_20240115_103215.md    ← Detailed report with Q&A
├── metrics_chart_llama3_20240115_103215.png        ← 6-panel metrics chart
└── benchmark_comparison_20240115_120000.csv        ← Multi-model comparison
```

---

## 🔒 Privacy & Security

- **100% local**: All processing happens on your machine
- **No cloud APIs**: No data sent to OpenAI, Anthropic, or any cloud service
- **No authentication**: Designed for internal corporate use behind VPN
- **Log sensitivity**: Logs contain queries and responses — store securely

---

## 🤝 Contributing

To add new onboarding documents:
1. Add your `.md` file to the `data/` folder
2. Re-run: `python ingest.py`
3. The chatbot automatically picks up new documents

To add test questions:
1. Edit `data/test_questions.json`
2. Follow the existing JSON format
3. Re-run: `python evaluation.py`

---

## 🆘 Support

- **Setup issues**: See `setup_guide.md`
- **Logs**: Check `logs/chatbot_YYYYMMDD.log`
- **IT Support**: itsupport@ncs.internal | Ext. 1099
- **HR Support**: hr@ncs.internal | Ext. 1042

---

## 📄 License

Internal use only — NCS (National Computing Solutions). All rights reserved.

---

*Built with ❤️ for the NCS onboarding team.*
