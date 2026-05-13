from fastapi import FastAPI, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models import DocumentChunk
from app.chunking import chunk_text
from app.embeddings import create_embedding
from app.schemas import SearchRequest, AskRequest
from app.rag import semantic_search, generate_rag_answer

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Semantic Search RAG API",
    description="Embedding + pgvector + RAG practice project",
    version="1.0.0"
)


@app.get("/")
def root():
    return {
        "message": "Semantic Search RAG API is running"
    }


@app.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    if not file.filename.endswith(".txt"):
        raise HTTPException(
            status_code=400,
            detail="Only .txt files are supported in this beginner version."
        )

    file_bytes = await file.read()

    try:
        text = file_bytes.decode("utf-8")
    except UnicodeDecodeError:
        raise HTTPException(
            status_code=400,
            detail="Could not decode file. Please upload UTF-8 text file."
        )

    chunks = chunk_text(text)

    if not chunks:
        raise HTTPException(
            status_code=400,
            detail="No text chunks found."
        )

    saved_count = 0

    for index, chunk in enumerate(chunks):
        embedding = create_embedding(chunk)

        document_chunk = DocumentChunk(
            filename=file.filename,
            chunk_index=index,
            content=chunk,
            embedding=embedding
        )

        db.add(document_chunk)
        saved_count += 1

    db.commit()

    return {
        "message": "Document uploaded successfully",
        "filename": file.filename,
        "chunks_created": saved_count
    }


@app.post("/search")
def search_documents(
    request: SearchRequest,
    db: Session = Depends(get_db)
):
    results = semantic_search(
        db=db,
        query=request.query,
        limit=request.limit
    )

    return {
        "query": request.query,
        "results": results
    }


@app.post("/ask")
def ask_question(
    request: AskRequest,
    db: Session = Depends(get_db)
):
    result = generate_rag_answer(
        db=db,
        question=request.question,
        limit=request.limit
    )

    return result


@app.delete("/documents")
def delete_all_documents(
    db: Session = Depends(get_db)
):
    deleted = db.query(DocumentChunk).delete()
    db.commit()

    return {
        "message": "All document chunks deleted",
        "deleted_chunks": deleted
    }


@app.get("/documents")
def list_documents(
    db: Session = Depends(get_db)
):
    chunks = db.query(DocumentChunk).all()

    return {
        "total_chunks": len(chunks),
        "chunks": [
            {
                "id": chunk.id,
                "filename": chunk.filename,
                "chunk_index": chunk.chunk_index,
                "content_preview": chunk.content[:150]
            }
            for chunk in chunks
        ]
    }