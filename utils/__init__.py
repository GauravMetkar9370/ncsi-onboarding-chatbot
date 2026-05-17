# utils/__init__.py
# Makes utils/ a Python package so imports work cleanly.

from utils.logger import setup_logger, log_query_event
from utils.config import Config
from utils.helpers import (
    clean_text,
    format_retrieved_chunks,
    measure_time,
    save_json,
    load_json,
    save_csv,
    cosine_similarity_score,
    compute_faithfulness,
    compute_answer_relevance,
    compute_context_relevance,
    detect_hallucination,
    get_timestamp,
    format_metrics_for_display,
)

__all__ = [
    "setup_logger",
    "log_query_event",
    "Config",
    "clean_text",
    "format_retrieved_chunks",
    "measure_time",
    "save_json",
    "load_json",
    "save_csv",
    "cosine_similarity_score",
    "compute_faithfulness",
    "compute_answer_relevance",
    "compute_context_relevance",
    "detect_hallucination",
    "get_timestamp",
    "format_metrics_for_display",
]
