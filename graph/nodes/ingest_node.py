from models.meeting_state import MeetIQState
from vectorstore.vectorstore_utils import create_faiss_index

def ingest_node(state: MeetIQState) -> MeetIQState:
    """
    Node to embed the transcript and create a vectorstore for similarity search.
    """
    if not state["vectorstore"]:
        state["vectorstore"] = create_faiss_index(state["transcript"])
    return state
