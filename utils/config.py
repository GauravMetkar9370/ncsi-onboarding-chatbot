"""
utils/config.py
---------------
Configuration loader for the NCS Onboarding Chatbot.
Reads settings from the .env file and provides default values.
All configuration is centralized here to make it easy to modify.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# ── Load .env file from project root ───────────────────────────────────────────
env_path = Path(__file__).parent.parent / ".env"
load_dotenv(dotenv_path=env_path)


class Config:
    """
    Central configuration class for NCS Chatbot.
    All settings can be overridden via .env file.
    """

    # ── Ollama / LLM Settings ─────────────────────────────────────────────────
    # Model to use for response generation (must be pulled via `ollama pull <model>`)
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "llama3")

    # Ollama embedding model (used to convert text to vectors)
    OLLAMA_EMBED_MODEL: str = os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text")

    # Ollama API base URL (local by default)
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

    # ── ChromaDB Settings ─────────────────────────────────────────────────────
    # Directory where ChromaDB stores its vector index
    CHROMA_DB_PATH: str = os.getenv("CHROMA_DB_PATH", "./chroma_db")

    # Collection name in ChromaDB
    CHROMA_COLLECTION_NAME: str = os.getenv("CHROMA_COLLECTION_NAME", "ncs_onboarding")

    # ── Document Ingestion Settings ───────────────────────────────────────────
    # Directory containing the onboarding Markdown documents
    DATA_DIR: str = os.getenv("DATA_DIR", "./data")

    # Number of characters per text chunk during splitting
    CHUNK_SIZE: int = int(os.getenv("CHUNK_SIZE", "800"))

    # Number of characters of overlap between consecutive chunks
    CHUNK_OVERLAP: int = int(os.getenv("CHUNK_OVERLAP", "150"))

    # ── Retrieval Settings ────────────────────────────────────────────────────
    # Number of top relevant chunks to retrieve for each query
    TOP_K: int = int(os.getenv("TOP_K", "4"))

    # ── LLM Generation Settings ───────────────────────────────────────────────
    # Maximum tokens the LLM can generate in a single response
    MAX_TOKENS: int = int(os.getenv("MAX_TOKENS", "1024"))

    # Temperature for LLM (0 = deterministic, 1 = creative)
    TEMPERATURE: float = float(os.getenv("TEMPERATURE", "0.1"))

    # ── Embedding Provider ────────────────────────────────────────────────────
    # "ollama" uses nomic-embed-text via Ollama
    # "huggingface" uses sentence-transformers locally
    EMBEDDING_PROVIDER: str = os.getenv("EMBEDDING_PROVIDER", "ollama")

    # HuggingFace model to use (if EMBEDDING_PROVIDER = "huggingface")
    HF_EMBED_MODEL: str = os.getenv("HF_EMBED_MODEL", "sentence-transformers/all-MiniLM-L6-v2")

    # ── Logging Settings ──────────────────────────────────────────────────────
    LOG_DIR: str = os.getenv("LOG_DIR", "./logs")

    # ── Reports Settings ──────────────────────────────────────────────────────
    REPORTS_DIR: str = os.getenv("REPORTS_DIR", "./reports")

    # ── App Settings ─────────────────────────────────────────────────────────
    APP_TITLE: str = "NCS Onboarding Assistant"
    APP_ICON: str = "🏢"

    @classmethod
    def display(cls) -> None:
        """Print current configuration (for debugging)."""
        print("\n📋 NCS Chatbot Configuration:")
        print(f"  LLM Model:         {cls.OLLAMA_MODEL}")
        print(f"  Embed Model:       {cls.OLLAMA_EMBED_MODEL}")
        print(f"  Ollama URL:        {cls.OLLAMA_BASE_URL}")
        print(f"  ChromaDB Path:     {cls.CHROMA_DB_PATH}")
        print(f"  Collection:        {cls.CHROMA_COLLECTION_NAME}")
        print(f"  Data Dir:          {cls.DATA_DIR}")
        print(f"  Chunk Size:        {cls.CHUNK_SIZE}")
        print(f"  Chunk Overlap:     {cls.CHUNK_OVERLAP}")
        print(f"  Top K:             {cls.TOP_K}")
        print(f"  Temperature:       {cls.TEMPERATURE}")
        print(f"  Embed Provider:    {cls.EMBEDDING_PROVIDER}")
        print()
