from typing import List, TypedDict
from pydantic import BaseModel

class MCQ(BaseModel):
    question: str
    options: List[str]
    correct_answer: str

class MCQSet(BaseModel):
    mcqs: List[MCQ]

class MeetIQState(TypedDict):
    transcript: str
    retrieved_docs: list[str] = []
    summary: str = ""
    vectorstore: str = None
    qa_answers: list[str] = []
    mcqs: list[MCQ] = []