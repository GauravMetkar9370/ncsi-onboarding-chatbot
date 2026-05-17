"""
utils/logger.py
---------------
Centralized logging setup for the NCS Onboarding Chatbot.
Logs are written to the logs/ directory with timestamps, log levels,
and structured format for easy debugging and audit trails.
"""

import logging
import os
from datetime import datetime
from pathlib import Path


def setup_logger(name: str = "ncs_chatbot", log_dir: str = "logs") -> logging.Logger:
    """
    Set up and return a logger instance.

    Args:
        name (str): Logger name (used as logger identifier)
        log_dir (str): Directory to store log files

    Returns:
        logging.Logger: Configured logger instance
    """

    # ── Create logs directory if it doesn't exist ──────────────────────────────
    Path(log_dir).mkdir(parents=True, exist_ok=True)

    # ── Generate log filename with timestamp ───────────────────────────────────
    log_filename = os.path.join(log_dir, f"chatbot_{datetime.now().strftime('%Y%m%d')}.log")

    # ── Create logger ──────────────────────────────────────────────────────────
    logger = logging.getLogger(name)

    # Prevent duplicate handlers if called multiple times
    if logger.handlers:
        return logger

    logger.setLevel(logging.DEBUG)

    # ── File Handler (logs everything to file) ─────────────────────────────────
    file_handler = logging.FileHandler(log_filename, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)

    # ── Console Handler (logs INFO and above to terminal) ──────────────────────
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)

    # ── Formatter ──────────────────────────────────────────────────────────────
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)

    # ── Add handlers to logger ─────────────────────────────────────────────────
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    logger.info(f"Logger initialized. Log file: {log_filename}")
    return logger


def log_query_event(logger: logging.Logger, query: str, retrieved_chunks: list,
                    response: str, latency: float) -> None:
    """
    Log a full RAG pipeline event: query → chunks → response → latency.

    Args:
        logger: Logger instance
        query: User's question
        retrieved_chunks: List of retrieved document chunks
        response: LLM generated response
        latency: Time taken in seconds
    """
    logger.info("=" * 60)
    logger.info(f"USER QUERY: {query}")
    logger.info(f"RETRIEVED CHUNKS ({len(retrieved_chunks)}):")
    for i, chunk in enumerate(retrieved_chunks, 1):
        # Log first 200 chars of each chunk to keep logs manageable
        chunk_preview = chunk[:200].replace("\n", " ") if isinstance(chunk, str) else str(chunk)[:200]
        logger.debug(f"  Chunk {i}: {chunk_preview}...")
    logger.info(f"LLM RESPONSE: {response[:300]}...")
    logger.info(f"LATENCY: {latency:.3f} seconds")
    logger.info("=" * 60)
