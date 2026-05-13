from pydantic import BaseModel
from typing import List


class SearchRequest(BaseModel):
    query: str
    limit: int = 5


class SearchResult(BaseModel):
    id: int
    filename: str
    chunk_index: int
    content: str
    distance: float


class SearchResponse(BaseModel):
    query: str
    results: List[SearchResult]


class AskRequest(BaseModel):
    question: str
    limit: int = 5


class AskResponse(BaseModel):
    question: str
    answer: str
    sources: List[SearchResult]