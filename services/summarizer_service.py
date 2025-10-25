from models.meeting_state import MeetIQState
from langchain_core.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.output_parsers import StrOutputParser
from vectorstore.vectorstore_utils import create_faiss_index
from dotenv import load_dotenv
import logging

load_dotenv()

# Module logger; application may configure handlers/level
logger = logging.getLogger(__name__)

model = ChatGoogleGenerativeAI(model="gemini-2.0-flash")


def generate_summary(state: MeetIQState):
    """
    Create a concise, structured summary focused on the main lecture/presentation.
    - Ensures transcript is embedded into a vectorstore (FAISS) if not already present.
    - Retrieves the most relevant transcript chunks for the main content.
    - Summarizes each chunk and then combines the chunk summaries into a final structured summary.

    Note: The state object is expected to hold at least:
      - transcript: the meeting transcript text
      - vectorstore / state["vectorstore"]: optional FAISS index or retriever
      - summary / state["summary"]: output will be stored here
    """

    logger.info("summary_node: starting summarization process")

    try:
        # Ensure transcript is embedded into a vectorstore (create if missing)
        if not state["vectorstore"]:
            logger.info("summary_node: vectorstore not found in state — creating FAISS index from transcript")
            state["vectorstore"] = create_faiss_index(state["transcript"])
            logger.debug("summary_node: FAISS index created and stored in state.vectorstore")
        else:
            logger.debug("summary_node: vectorstore found in state, skipping embedding step")

        # Use the vectorstore as a retriever for similarity search
        retriever = state["vectorstore"]
        logger.info("summary_node: using retriever for similarity search")

        # Query instructing the retriever to prioritize main lecture content
        main_content_query = (
            "Focus only on the main lecture or presentation content. "
            "Ignore side conversations or participant chatter."
        )

        # Retrieve top-k similar chunks relevant to the main presentation
        logger.info("summary_node: performing similarity_search to find top chunks")
        chunks = retriever.similarity_search(main_content_query, k=5)
        logger.info("summary_node: similarity_search returned %d chunks", len(chunks))

        chunk_summaries = []
        for i, chunk in enumerate(chunks, start=1):
            # Prompt template to summarize a single chunk; explicitly ignore chatter
            prompt = PromptTemplate.from_template(
                """
                You are a professional meeting summarizer.
                Focus ONLY on the main lecture or speaker content.
                Ignore side conversations or unrelated discussions.

                Summarize the following meeting transcript chunk clearly and concisely,
                highlighting the key lecture points, context, and any important ideas.

                Transcript Chunk:
                {chunk}
                """
            )

            logger.debug("summary_node: summarizing chunk %d / %d (chunk size=%d chars)",
                         i, len(chunks), len(chunk.page_content) if hasattr(chunk, "page_content") else 0)

            # Build and invoke the chain to produce a chunk summary
            chain = prompt | model | StrOutputParser()
            summary = chain.invoke({"chunk": chunk.page_content})
            logger.debug("summary_node: chunk %d summary length=%d", i, len(summary))

            chunk_summaries.append(summary)

        # Combine the chunk summaries into a single final summary with sections
        final_prompt = PromptTemplate.from_template(
            """
            You are a meeting summarizer AI. Using the following summarized chunks,
            generate a well-organized, detailed meeting summary with clear sections.

            The final summary MUST include the following sections:
            - **Agenda**: The main topics or objectives discussed.
            - **Discussion**: Key points covered by the main speaker(s).
            - **Decisions**: Any conclusions, resolutions, or agreements made.
            - **Action Items**: Follow-up tasks, next steps, or responsibilities assigned.

            Make sure the summary is concise, factual, and focused on the main lecture or presentation.
            Avoid repetition and exclude irrelevant chatter or interruptions.

            Chunk Summaries:
            {chunk_summaries}
            """
        )

        logger.info("summary_node: combining %d chunk summaries into final summary", len(chunk_summaries))
        chain = final_prompt | model | StrOutputParser()
        final_summary = chain.invoke({"chunk_summaries": "\n\n".join(chunk_summaries)})

        # Store final summary back into state
        state["summary"] = final_summary
        logger.info("summary_node: final summary generated (length=%d) and saved to state['summary']",
                    len(final_summary))

        return state

    except Exception as e:
        # Log the error for debugging and re-raise so caller can handle it
        logger.exception("summary_node: error during summarization: %s", str(e))
        raise