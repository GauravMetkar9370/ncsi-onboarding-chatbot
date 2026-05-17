# NCS Onboarding Chatbot — Complete Setup Guide

> This guide walks you through setting up the NCS RAG-based Onboarding Chatbot
> from scratch on **Windows**, **macOS**, and **Linux**.
> Estimated time: 20–30 minutes

---

## Table of Contents

1. [Prerequisites](#1-prerequisites)
2. [Python Installation](#2-python-installation)
3. [Project Setup](#3-project-setup)
4. [Virtual Environment](#4-virtual-environment)
5. [Dependency Installation](#5-dependency-installation)
6. [Ollama Installation](#6-ollama-installation)
7. [Download Ollama Models](#7-download-ollama-models)
8. [ChromaDB Setup](#8-chromadb-setup)
9. [Configure Environment](#9-configure-environment)
10. [Run Document Ingestion](#10-run-document-ingestion)
11. [Run Streamlit App](#11-run-streamlit-app)
12. [Run Evaluation](#12-run-evaluation)
13. [Run Benchmark](#13-run-benchmark)
14. [Common Errors & Fixes](#14-common-errors--fixes)

---

## 1. Prerequisites

Ensure your system meets these requirements before proceeding:

| Requirement | Minimum | Recommended |
|-------------|---------|-------------|
| RAM | 8 GB | 16 GB |
| Storage | 10 GB free | 20 GB free |
| Python | 3.9 | 3.11 |
| Internet | Required (for download) | — |
| OS | Windows 10+, macOS 12+, Ubuntu 20.04+ | — |

---

## 2. Python Installation

### Windows

1. Download Python from: https://www.python.org/downloads/
2. During installation, **check "Add Python to PATH"**
3. Complete the installer
4. Verify in Command Prompt:

```cmd
python --version
pip --version
```

### macOS

```bash
# Option 1: Using Homebrew (recommended)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
brew install python@3.11

# Option 2: Download from python.org
# https://www.python.org/downloads/macos/

# Verify
python3 --version
pip3 --version
```

### Linux (Ubuntu/Debian)

```bash
sudo apt update
sudo apt install -y python3 python3-pip python3-venv python3-dev build-essential

# Verify
python3 --version
pip3 --version
```

---

## 3. Project Setup

```bash
# Clone or download the project
# If you have the ZIP, unzip it to your desired location

# Navigate to project directory
cd ncs_onboarding_chatbot

# Verify the folder structure
ls -la
```

Expected structure:
```
ncs_onboarding_chatbot/
├── app.py              ← Streamlit chatbot UI
├── ingest.py           ← Document ingestion pipeline
├── evaluation.py       ← Evaluation framework
├── requirements.txt    ← Python dependencies
├── .env                ← Configuration (edit this!)
├── README.md
├── setup_guide.md      ← This file
├── data/               ← Onboarding markdown documents
│   ├── leave_policy.md
│   ├── vpn_setup.md
│   ├── laptop_setup.md
│   ├── onboarding_steps.md
│   ├── project_access.md
│   ├── internal_tools.md
│   └── test_questions.json
├── utils/
│   ├── __init__.py
│   ├── config.py
│   ├── logger.py
│   └── helpers.py
├── chroma_db/          ← Created by ingest.py
├── logs/               ← Auto-created
└── reports/            ← Evaluation output
```

---

## 4. Virtual Environment

Creating a virtual environment isolates your project dependencies from system Python.

### Windows (Command Prompt or PowerShell)

```cmd
# Navigate to project folder
cd ncs_onboarding_chatbot

# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate

# You'll see (venv) in your prompt — you're inside the virtual environment
```

### macOS / Linux

```bash
# Navigate to project folder
cd ncs_onboarding_chatbot

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# You'll see (venv) in your prompt
```

---

## 5. Dependency Installation

With your virtual environment **activated**, install all Python packages:

```bash
# Install all dependencies
pip install -r requirements.txt

# This installs: LangChain, ChromaDB, Streamlit, Pandas,
# Matplotlib, HuggingFace, Sentence-Transformers, etc.

# Verify key packages
pip show langchain chromadb streamlit
```

> ⚠️ **Windows note**: If you get `Microsoft Visual C++ required` errors, install
> [Build Tools for Visual Studio](https://visualstudio.microsoft.com/visual-cpp-build-tools/)

> ⚠️ **macOS note**: If you get SSL errors, run:
> ```bash
> /Applications/Python\ 3.11/Install\ Certificates.command
> ```

---

## 6. Ollama Installation

Ollama runs LLMs locally on your machine — no internet required after download.

### Windows

1. Download Ollama installer: https://ollama.com/download/windows
2. Run `OllamaSetup.exe`
3. Ollama starts automatically as a system service
4. Verify:
```cmd
ollama --version
```

### macOS

```bash
# Download from: https://ollama.com/download/mac
# OR install via curl:
curl -fsSL https://ollama.com/install.sh | sh

# Verify
ollama --version
```

### Linux

```bash
# One-line installer
curl -fsSL https://ollama.com/install.sh | sh

# Start Ollama service
systemctl start ollama
systemctl enable ollama   # Start on boot

# Verify
ollama --version
ollama list
```

---

## 7. Download Ollama Models

You need to pull at least one LLM and the embedding model:

### Required — Embedding Model (for ChromaDB)

```bash
# Pull the embedding model (required for document indexing)
ollama pull nomic-embed-text
```

### Choose Your LLM (at least one required)

```bash
# Option 1: Llama 3 — Best quality, ~4.7GB
ollama pull llama3

# Option 2: Mistral — Fast and good quality, ~4.1GB
ollama pull mistral

# Option 3: Phi-3 — Lightweight, good for low-RAM systems, ~2.3GB
ollama pull phi3

# Option 4: Llama 2 (older but stable), ~3.8GB
ollama pull llama2
```

### Verify models are available

```bash
ollama list
# Should show: nomic-embed-text, llama3 (and others you pulled)
```

### Test Ollama is working

```bash
ollama run llama3 "What is the capital of India?"
# Should respond: New Delhi
```

---

## 8. ChromaDB Setup

ChromaDB is embedded in the project — no separate server needed!
It runs as a persistent local vector database in the `chroma_db/` folder.

```bash
# ChromaDB is installed via requirements.txt
# No additional setup needed — it's created automatically by ingest.py

# Optional: Verify ChromaDB is importable
python -c "import chromadb; print('ChromaDB OK:', chromadb.__version__)"
```

---

## 9. Configure Environment

Edit the `.env` file to configure your setup:

```bash
# Open .env in a text editor
# Windows:
notepad .env

# macOS/Linux:
nano .env
# or: code .env  (if VS Code is installed)
```

**Key settings to verify/change:**

```env
# Set your preferred LLM model (must be pulled via ollama pull)
OLLAMA_MODEL=llama3

# Embedding provider
EMBEDDING_PROVIDER=ollama   # Use "huggingface" if Ollama isn't working

# Temperature (keep low for factual Q&A)
TEMPERATURE=0.1

# Number of retrieved chunks (increase for broader context)
TOP_K=4
```

---

## 10. Run Document Ingestion

This step reads all `.md` files, generates embeddings, and stores them in ChromaDB.
**Run this ONCE before starting the chatbot**, and re-run whenever you add documents.

```bash
# Make sure virtual environment is activated first!
# (venv) should appear in your terminal prompt

# Run ingestion
python ingest.py
```

**Expected output:**
```
============================================================
   NCS Onboarding Chatbot — Document Ingestion
============================================================

📂 Step 1/4: Loading Markdown documents...
   ✅ Loaded 6 document(s)

✂️  Step 2/4: Splitting documents into chunks...
   ✅ Created 87 chunks

🧠 Step 3/4: Loading embedding model (ollama)...
   ✅ Embedding model ready

💾 Step 4/4: Creating ChromaDB vector store...
   ✅ Vector store created at: ./chroma_db

✅ Sanity check passed! Retrieved 2 chunks for test query.

============================================================
✅ Ingestion complete in 45.32 seconds!
   Documents: 6
   Chunks:    87
   DB Path:   ./chroma_db

▶  Next step: streamlit run app.py
============================================================
```

> 💡 Ingestion can take 30–120 seconds depending on your machine and model.

---

## 11. Run Streamlit App

```bash
streamlit run app.py
```

**Expected output:**
```
  You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
  Network URL: http://192.168.x.x:8501
```

Open your browser to: **http://localhost:8501**

**First steps in the app:**
1. In the left sidebar, verify model settings
2. Click **"🚀 Initialize Chatbot"**
3. Wait for "✅ Ready!" confirmation
4. Type your question in the chat box!

---

## 12. Run Evaluation

The evaluation script runs all 25 test questions automatically and generates detailed reports.

```bash
# Run with default model (from .env)
python evaluation.py

# Run with specific model
python evaluation.py --model mistral

# Run with phi3
python evaluation.py --model phi3
```

**Output files generated in reports/:**
- `metrics_report_llama3_YYYYMMDD_HHMMSS.csv` — Per-question metrics
- `evaluation_results_llama3_YYYYMMDD_HHMMSS.md` — Detailed markdown report
- `metrics_chart_llama3_YYYYMMDD_HHMMSS.png` — Visualization charts

---

## 13. Run Benchmark

Compare multiple models side by side:

```bash
# Benchmark all three models
python evaluation.py --benchmark

# Benchmark specific models
python evaluation.py --benchmark --models llama3 mistral
```

**Output:**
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

## 14. Common Errors & Fixes

---

### ❌ Error: `ModuleNotFoundError: No module named 'langchain'`

**Cause**: Virtual environment not activated or packages not installed.

**Fix**:
```bash
# Activate virtual environment first
source venv/bin/activate       # macOS/Linux
venv\Scripts\activate          # Windows

# Then install
pip install -r requirements.txt
```

---

### ❌ Error: `Connection refused` or `Ollama not running`

**Cause**: Ollama server is not running.

**Fix**:
```bash
# Start Ollama server
ollama serve

# Or check if it's running
curl http://localhost:11434/api/tags

# Linux: Check systemd service
systemctl status ollama
systemctl start ollama
```

---

### ❌ Error: `model 'llama3' not found`

**Cause**: Model hasn't been pulled yet.

**Fix**:
```bash
ollama pull llama3
ollama list   # Verify it's there
```

---

### ❌ Error: `ChromaDB not found at ./chroma_db`

**Cause**: Ingestion hasn't been run yet.

**Fix**:
```bash
python ingest.py
```

---

### ❌ Error: `No .md files found in ./data`

**Cause**: Running from wrong directory or data/ folder is empty.

**Fix**:
```bash
# Verify you're in the project root
ls data/    # Should show .md files

# Verify current directory
pwd

# Navigate to project root if needed
cd /path/to/ncs_onboarding_chatbot
```

---

### ❌ Error: `OMP: Error #15: Initializing libiomp5.dylib` (macOS)

**Fix**:
```bash
export KMP_DUPLICATE_LIB_OK=TRUE
```
Add this to your `~/.zshrc` or `~/.bashrc` to make it permanent.

---

### ❌ Error: `torch not found` or `sentence-transformers error`

**Fix**:
```bash
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install sentence-transformers
```

---

### ❌ Streamlit: `OSError: [Errno 98] Address already in use`

**Cause**: Port 8501 is already taken.

**Fix**:
```bash
# Run on a different port
streamlit run app.py --server.port 8502
```

---

### ❌ Error: `unstructured` package issues on Windows

**Fix**:
```bash
pip install "unstructured[md]"
# If still failing, try:
pip install markdown
```

---

### ⚠️ Ingestion is slow (>5 minutes)

**Cause**: Normal for large models on first run. The embedding model needs to process all documents.

**Fix**: This is expected on first run. Subsequent runs are faster if ChromaDB already exists. To speed up:
- Switch to `EMBEDDING_PROVIDER=huggingface` in `.env`
- Use a smaller model: `HF_EMBED_MODEL=sentence-transformers/all-MiniLM-L6-v2`

---

### ⚠️ Chatbot responses are slow

**Cause**: LLM inference speed depends on your hardware.

**Fix**:
- Use `phi3` (smallest/fastest model)
- Reduce `MAX_TOKENS` in `.env` (e.g., `MAX_TOKENS=512`)
- Reduce `TOP_K` in `.env` (e.g., `TOP_K=2`)

---

## Quick Command Reference

```bash
# Virtual environment
source venv/bin/activate          # macOS/Linux
venv\Scripts\activate             # Windows

# Pull Ollama models
ollama pull nomic-embed-text
ollama pull llama3
ollama pull mistral
ollama pull phi3

# Run ingestion (required before chatbot)
python ingest.py

# Run Streamlit chatbot
streamlit run app.py

# Run evaluation
python evaluation.py
python evaluation.py --model mistral
python evaluation.py --benchmark

# Check installed packages
pip list | grep langchain

# Deactivate virtual environment
deactivate
```

---

## Support

- **Documentation**: See README.md
- **Logs**: Check `logs/chatbot_YYYYMMDD.log`
- **Reports**: Check `reports/` folder after evaluation
