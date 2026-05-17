"""
ingest.py - NCS Onboarding Chatbot Document Ingestion Pipeline
Run: python ingest.py
"""

import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma

from utils.config import Config
from utils.logger import setup_logger
from utils.helpers import clean_text

logger = setup_logger("ingest", Config.LOG_DIR)


def load_embedding_model():
    provider = Config.EMBEDDING_PROVIDER.lower()
    logger.info(f"Loading embedding model — provider: {provider}")

    if provider == "ollama":
        try:
            from langchain_ollama import OllamaEmbeddings
            embeddings = OllamaEmbeddings(
                model=Config.OLLAMA_EMBED_MODEL,
                base_url=Config.OLLAMA_BASE_URL
            )
            _ = embeddings.embed_query("test connection")
            logger.info(f"✅ Ollama embeddings loaded: {Config.OLLAMA_EMBED_MODEL}")
            return embeddings
        except Exception as e:
            logger.error(f"❌ Ollama embedding failed: {e}")
            logger.warning("Falling back to HuggingFace embeddings...")

    from langchain_community.embeddings import HuggingFaceEmbeddings
    embeddings = HuggingFaceEmbeddings(
        model_name=Config.HF_EMBED_MODEL,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True}
    )
    logger.info(f"✅ HuggingFace embeddings loaded: {Config.HF_EMBED_MODEL}")
    return embeddings


def load_documents(data_dir: str) -> list:
    data_path = Path(data_dir)

    if not data_path.exists():
        raise FileNotFoundError(f"Data directory not found: {data_path}")

    md_files = list(data_path.glob("*.md"))

    if not md_files:
        raise ValueError(f"No .md files found in {data_dir}")

    logger.info(f"📂 Found {len(md_files)} Markdown files in {data_dir}")

    documents = []
    for md_file in md_files:
        logger.info(f"  Loading: {md_file.name}")
        try:
            loader = TextLoader(str(md_file), encoding="utf-8")
            docs = loader.load()

            for doc in docs:
                doc.metadata["source"] = str(md_file)
                doc.metadata["filename"] = md_file.name
                doc.metadata["file_stem"] = md_file.stem
                doc.page_content = clean_text(doc.page_content)

            documents.extend(docs)
            logger.info(f"    ✅ Loaded {len(docs)} doc(s) from {md_file.name}")

        except Exception as e:
            logger.error(f"    ❌ Failed to load {md_file.name}: {e}")
            continue

    logger.info(f"✅ Total documents loaded: {len(documents)}")
    return documents


def split_documents(documents: list) -> list:
    logger.info(f"✂️ Splitting documents into chunks...")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=Config.CHUNK_SIZE,
        chunk_overlap=Config.CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", "! ", "? ", ", ", " ", ""],
        length_function=len,
    )

    chunks = splitter.split_documents(documents)
    logger.info(f"✅ Created {len(chunks)} chunks from {len(documents)} documents")
    return chunks


def create_vector_store(chunks: list, embeddings) -> Chroma:
    chroma_path = Config.CHROMA_DB_PATH
    collection_name = Config.CHROMA_COLLECTION_NAME

    if not chunks:
        raise ValueError("No chunks to embed. Check that your .md files loaded correctly.")

    logger.info(f"💾 Creating ChromaDB vector store...")
    logger.info(f"   Documents to embed: {len(chunks)}")

    try:
        import chromadb
        client = chromadb.PersistentClient(path=chroma_path)
        existing = [c.name for c in client.list_collections()]
        if collection_name in existing:
            client.delete_collection(collection_name)
            logger.info(f"   🗑️ Deleted existing collection: {collection_name}")
    except Exception as e:
        logger.warning(f"   Could not delete existing collection: {e}")

    logger.info("   ⏳ Generating embeddings and storing in ChromaDB...")
    start_time = time.time()

    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        collection_name=collection_name,
        persist_directory=chroma_path,
    )

    elapsed = round(time.time() - start_time, 2)
    logger.info(f"✅ ChromaDB vector store created in {elapsed}s")
    return vector_store


def verify_vector_store(vector_store: Chroma) -> None:
    results = vector_store.similarity_search("What is the leave policy at NCS?", k=2)
    if results:
        logger.info(f"✅ Sanity check passed! Retrieved {len(results)} chunks.")
    else:
        logger.warning("⚠️ Sanity check: No results returned.")


def main():
    print("\n" + "=" * 60)
    print("   NCS Onboarding Chatbot — Document Ingestion")
    print("=" * 60 + "\n")

    Config.display()
    total_start = time.time()

    print("📂 Step 1/4: Loading Markdown documents...")
    documents = load_documents(Config.DATA_DIR)
    print(f"   ✅ Loaded {len(documents)} document(s)\n")

    print("✂️  Step 2/4: Splitting documents into chunks...")
    chunks = split_documents(documents)
    print(f"   ✅ Created {len(chunks)} chunks\n")

    print(f"🧠 Step 3/4: Loading embedding model ({Config.EMBEDDING_PROVIDER})...")
    embeddings = load_embedding_model()
    print(f"   ✅ Embedding model ready\n")

    print("💾 Step 4/4: Creating ChromaDB vector store...")
    vector_store = create_vector_store(chunks, embeddings)
    print(f"   ✅ Vector store created at: {Config.CHROMA_DB_PATH}\n")

    verify_vector_store(vector_store)

    total_time = round(time.time() - total_start, 2)
    print(f"\n{'=' * 60}")
    print(f"✅ Ingestion complete in {total_time} seconds!")
    print(f"   Documents: {len(documents)}")
    print(f"   Chunks:    {len(chunks)}")
    print(f"\n▶  Next step: streamlit run app.py")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()