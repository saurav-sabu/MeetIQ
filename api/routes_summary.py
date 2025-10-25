from fastapi import FastAPI, APIRouter, HTTPException
from models.meeting_state import MeetIQState
from services.summarizer_service import generate_summary
from pydantic import BaseModel

summary_router = APIRouter()

# ✅ Minimal request model — only transcript
class TranscriptRequest(BaseModel):
    transcript: str

@summary_router.post("/summary")
def generate_summary_endpoint(request: TranscriptRequest):
    """
    Generate a structured summary from the provided meeting transcript.
    """
    try:
        # Initialize minimal state with transcript only
        state: MeetIQState = {
            "transcript": request.transcript,
            "retrieved_docs": [],
            "summary": "",
            "vectorstore": None,
            "qa_answers": [],
            "mcqs": []
        }

        # ⚡ Generate summary using your service logic
        updated_state = generate_summary(state)

        return {
            "status": "success",
            "summary": updated_state["summary"]
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating summary: {str(e)}")