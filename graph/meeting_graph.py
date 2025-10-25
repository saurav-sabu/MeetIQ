from langgraph.graph import StateGraph, START, END
from models.meeting_state import MeetIQState
from graph.nodes.ingest_node import ingest_node
from graph.nodes.summary_node import summary_node
from graph.nodes.mcq_node import mcq_node

graph = StateGraph(MeetIQState)
graph.add_node("Ingest", ingest_node)
graph.add_node("Summary", summary_node)
graph.add_node("MCQ", mcq_node)

graph.add_edge(START, "Ingest")
graph.add_edge("Ingest", "Summary")
graph.add_edge("Summary", "MCQ")
graph.add_edge("MCQ", END)

workflow = graph.compile()
