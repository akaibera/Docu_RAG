
from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document


def load_document(file_path: str) -> list[Document]:

    path = Path(file_path)
    extension = path.suffix.lower()

    if extension == ".pdf":

        loader = PyPDFLoader(str(path))
        documents = loader.load()

        # Convert zero-based PDF page indexes
        # into human-readable page numbers.
        for document in documents:
            document.metadata["page_number"] = (
                int(document.metadata.get("page", 0)) + 1
            )

    elif extension == ".txt":

        text = path.read_text(
            encoding="utf-8-sig",
            errors="replace"
        )

        documents = [
            Document(
                page_content=text,
                metadata={"page_number": 1}
            )
        ]

    else:
        raise ValueError(
            "Only PDF and TXT files are supported."
        )

    # Remove empty pages.
    documents = [
        document
        for document in documents
        if document.page_content.strip()
    ]

    if not documents:
        raise ValueError(
            "No readable text found in this document."
        )

    return documents
