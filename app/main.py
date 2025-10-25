from fastapi import FastAPI
from api.routes_summary import summary_router
from api.routes_mcq import mcq_router


app = FastAPI(
    title="MeetIQ API",
    description="Meeting Intelligence API for summarization, QA, and MCQ generation",
    version="1.0.0"
)

app.include_router(summary_router, prefix="/api", tags=["Summary"])
app.include_router(mcq_router, prefix="/api", tags=["MCQ"])


@app.get("/")
def root():
    return {"message": "Welcome to MeetIQ API"}