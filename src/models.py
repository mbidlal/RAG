from pydantic import BaseModel, Field
from typing import List
import uuid


# index part
class MinimalSource(BaseModel):
    """
    Store a source chunk and its position in the original file.

    Attributes:
        file_path: Path of the original file.
        first_character_index: Starting position of the chunk.
        last_character_index: ending position of the chunk.
        content: Text content of the chunk.
    """
    file_path: str
    first_character_index: int
    last_character_index: int
    content: str = ""


# search data_set part
class UnansweredQuestion(BaseModel):
    """
    Store a question without its answer and source information.

    Attributes:
        question_id: Unique ID of the question.
        question: Text of question.
    """
    question_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    question: str


class AnsweredQuestion(UnansweredQuestion):
    """
    Store a question with its answer and source information.

    Attributes:
        sources: Source chunks related to answer.
        answer: Generated answer to the question.
    """
    sources: List[MinimalSource]
    answer: str


class RagDataset(BaseModel):
    """
    Store a collection of answered and unanswered questions.

    Attributes:
        rag_questions: List of collection of answered and unanswered.
    """
    rag_questions: List[AnsweredQuestion | UnansweredQuestion]


class MinimalSearchResults(BaseModel):
    """
    Store a question and its retrieved source chunks.

    Attributes:
        question_id: Unique ID of the question.
        question: Text of question.
        retrieved_sources: Source chunks retrieved for the question.

    """
    question_id: str
    question: str
    retrieved_sources: List[MinimalSource]


class StudentSearchResults(BaseModel):
    """
    Store search results for dataset.
    
    Attributes:
        search_results: List of questions with thier retieved sources.
        k: Number of source chunks retrieved per question.
    """
    search_results: List[MinimalSearchResults]
    k: int


# answer part
class MinimalAnswer(MinimalSearchResults):
    """
    Store search results with generated answer.

    Attributes:
        answer: Generated answer based on the retrieved sources.
    """
    answer: str


class StudentSearchResultsAndAnswer(BaseModel):
    """
    Store search results and generated answer for a dataset.

    Attributes:
        search_results: List of questions with thier retieved sources 
        and generated answer.
        k: Number of source chunks retrieved per question.
    """
    search_results: List[MinimalAnswer]
    k: int
