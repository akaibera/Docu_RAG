
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma

load_dotenv()

BASE_DIR = Path(__file__).resolve().parents[2]
CHROMA_DIR = BASE_DIR / "chroma_db"

embedding_model = OpenAIEmbeddings(
    model=os.getenv(
        "EMBEDDING_MODEL",
        "text-embedding-3-small"
    )
)


def get_vector_store():

    vector_store = Chroma(
        collection_name="documind_documents",
        embedding_function=embedding_model,
        persist_directory=str(CHROMA_DIR)
    )

    return vector_store


def add_documents(chunks, chunk_ids):

    vector_store = get_vector_store()

    vector_store.add_documents(
        documents=chunks,
        ids=chunk_ids
    )

    return len(chunks)


def search_documents(query: str, k: int = 4):

    vector_store = get_vector_store()

    results = vector_store.similarity_search_with_score(
        query,
        k=k
    )

    return results
