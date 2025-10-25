from models.meeting_state import MeetIQState
from services.summarizer_service import generate_summary

def summary_node(state: MeetIQState) -> MeetIQState:
    """
    Node to generate the meeting summary using the summarizer service.
    """
    if not state["summary"]:
        state = generate_summary(state)
    return state
