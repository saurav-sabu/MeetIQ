from models.meeting_state import MeetIQState
from services.mcq_service import generate_mcq
from services.summarizer_service import generate_summary

def mcq_node(state: MeetIQState) -> MeetIQState:
    """
    Node to generate MCQs. Ensures summary exists before generating MCQs.
    """
    if not state["summary"]:
        state = generate_summary(state)
    state = generate_mcq(state)
    return state
