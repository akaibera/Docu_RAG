
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel

from backend.ingestion.document_loader import load_document
from backend.ingestion.text_processor import split_documents
from backend.services.vector_service import (
    add_documents,
    search_documents
)

router = APIRouter(prefix="/documents", tags=["Documents"])

BASE_DIR = Path(__file__).resolve().parents[2]
DOCUMENT_DIR = BASE_DIR / "documents"

DOCUMENT_DIR.mkdir(parents=True, exist_ok=True)

MAX_FILE_SIZE = 10 * 1024 * 1024


@router.post("/upload")
def upload_document(file: UploadFile = File(...)):

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="Filename is required."
        )

    extension = Path(file.filename).suffix.lower()

    if extension not in [".pdf", ".txt"]:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and TXT files are supported."
        )

    document_id = str(uuid4())

    # Use a generated filename to avoid path traversal
    # and collisions from user-supplied filenames.
    stored_path = DOCUMENT_DIR / f"{document_id}{extension}"

    try:
        content = file.file.read(MAX_FILE_SIZE + 1)

        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="Maximum upload size is 10 MB."
            )

        if not content:
            raise HTTPException(
                status_code=400,
                detail="The uploaded file is empty."
            )

        stored_path.write_bytes(content)

        # 1. Extract document text.
        documents = load_document(str(stored_path))

        # 2. Add document metadata.
        for document in documents:
            document.metadata["document_id"] = document_id
            document.metadata["filename"] = Path(file.filename).name

        # 3. Divide document into chunks.
        chunks = split_documents(documents)

        if not chunks:
            raise ValueError("No text chunks were generated.")

        # 4. Generate embeddings and save in ChromaDB.
        chunk_ids = [
            f"{document_id}_{index}"
            for index in range(len(chunks))
        ]

        total_chunks = add_documents(
            chunks,
            chunk_ids
        )

        return {
            "status": "success",
            "message": "Document uploaded and indexed successfully.",
            "document_id": document_id,
            "filename": Path(file.filename).name,
            "total_pages": len(documents),
            "total_chunks": total_chunks
        }

    except HTTPException:
        stored_path.unlink(missing_ok=True)
        raise

    except Exception as error:
        stored_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=500,
            detail=f"Document processing failed: {str(error)}"
        )


class SearchRequest(BaseModel):
    query: str
    k: int = 4


@router.post("/search")
def search(request: SearchRequest):

    if not request.query.strip():
        raise HTTPException(
            status_code=400,
            detail="Search query cannot be empty."
        )

    if not 1 <= request.k <= 10:
        raise HTTPException(
            status_code=400,
            detail="k must be between 1 and 10."
        )

    try:
        results = search_documents(
            request.query,
            request.k
        )

        return {
            "query": request.query,
            "results": [
                {
                    "content": document.page_content,
                    "filename": document.metadata.get("filename"),
                    "page_number": document.metadata.get("page_number"),
                    "document_id": document.metadata.get("document_id"),
                    "distance": float(score)
                }
                for document, score in results
            ]
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Document search failed: {str(error)}"
        )
