# from openai import OpenAI

# from app.config import OPENAI_API_KEY, EMBEDDING_MODEL

# client = OpenAI(api_key=OPENAI_API_KEY)


# def create_embedding(text: str) -> list[float]:
#     response = client.embeddings.create(
#         model=EMBEDDING_MODEL,
#         input=text
#     )

#     return response.data[0].embedding


from sentence_transformers import SentenceTransformer

model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2"
)



def create_embedding(text: str) -> list[float]:
    embedding = model.encode(text).tolist()

    return embedding
