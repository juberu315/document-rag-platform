from sqlalchemy import text
from sqlalchemy.orm import Session
from openai import OpenAI

from app.config import OPENAI_API_KEY, CHAT_MODEL
from app.embeddings import create_embedding

client = OpenAI(api_key=OPENAI_API_KEY)


def semantic_search(
    db: Session,
    query: str,
    limit: int = 5
):
    query_embedding = create_embedding(query)

    sql = text("""
        SELECT 
            id,
            filename,
            chunk_index,
            content,
            embedding <=> CAST(:query_embedding AS vector) AS distance
        FROM document_chunks
        ORDER BY embedding <=> CAST(:query_embedding AS vector)
        LIMIT :limit
    """)

    result = db.execute(
        sql,
        {
            "query_embedding": str(query_embedding),
            "limit": limit
        }
    )

    rows = result.fetchall()

    return [
        {
            "id": row.id,
            "filename": row.filename,
            "chunk_index": row.chunk_index,
            "content": row.content,
            "distance": float(row.distance)
        }
        for row in rows
    ]


def generate_rag_answer(
    db: Session,
    question: str,
    limit: int = 5
):
    sources = semantic_search(db, question, limit)

    context = "\n\n".join(
        [
            f"Source {index + 1}:\n{source['content']}"
            for index, source in enumerate(sources)
        ]
    )

    prompt = f"""
You are a helpful AI assistant.

Answer the user's question using only the context below.
If the answer is not in the context, say:
"I don't know based on the provided document."

Context:
{context}

Question:
{question}
"""

    response = client.chat.completions.create(
        model=CHAT_MODEL,
        messages=[
            {
                "role": "system",
                "content": "You answer questions using retrieved document context."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2
    )

    answer = response.choices[0].message.content

    return {
        "question": question,
        "answer": answer,
        "sources": sources
    }