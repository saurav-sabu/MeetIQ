# app/api/routes_mcq.py
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from models.meeting_state import MeetIQState
from services.summarizer_service import generate_summary
from services.mcq_service import generate_mcq
from typing import Optional

mcq_router = APIRouter(prefix="/mcq", tags=["MCQ"])

class MCQRequest(BaseModel):
    transcript: str
    summary: Optional[str] = None  # Optional: if missing, will generate
    vectorstore: Optional[str] = None  # optional, in case you want to pass existing vectorstore

@mcq_router.post("/")
def create_mcqs(request: MCQRequest):
    # Initialize state
    state: MeetIQState = {
        "transcript": request.transcript,
        "retrieved_docs": [],
        "summary": request.summary or "",  # If summary is missing, empty string
        "vectorstore": request.vectorstore,
        "qa_answers": [],
        "mcqs": []
    }

    # Generate summary if missing
    if not state["summary"]:
        try:
            state = generate_summary(state)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error generating summary: {str(e)}")

    # Generate MCQs
    try:
        state = generate_mcq(state)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating MCQs: {str(e)}")

    # Return MCQs and summary
    return {
        "summary": state["summary"],
        "mcqs": state["mcqs"]
    }
