import logging
from models.meeting_state import MeetIQState, MCQSet
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# Initialize the Gemini model
model = ChatGoogleGenerativeAI(model="gemini-2.0-flash")

def generate_mcq(state: MeetIQState):
    """
    Generate multiple-choice questions based on meeting summary.
    
    Args:
        state (MeetIQState): Current state containing meeting summary
        
    Returns:
        MeetIQState: Updated state with generated MCQs
    """
    logger.info("Starting MCQ generation process")
    
    # Initialize Pydantic parser for MCQ output validation
    parser = PydanticOutputParser(pydantic_object=MCQSet)
    logger.debug("Initialized Pydantic parser")

    # Define prompt template for MCQ generation
    prompt = PromptTemplate(
        template=(
            "You are a professional quiz generator. Based on the following meeting summary, "
            "create exactly 5 multiple-choice questions (MCQs) following this schema:\n"
            "{format_instructions}\n\n"
            "Guidelines:\n"
            "1. Focus on key points from the meeting (agenda, discussion, decisions, or action items).\n"
            "2. Each question must have 4 answer options.\n"
            "3. Provide the correct answer as one of 'A', 'B', 'C', or 'D'.\n"
            "4. Avoid duplicates or vague questions.\n"
            "5. Keep questions concise and clear.\n\n"
            "Meeting Summary:\n{summary}"
        ),
        input_variables=["summary"],
        partial_variables={"format_instructions": parser.get_format_instructions()},
    )
    logger.debug("Created prompt template")

    # Create and execute the chain
    chain = prompt | model | parser
    logger.info("Generating MCQs from meeting summary")
    
    try:
        parsed_output = chain.invoke({"summary": state["summary"]})
        logger.info("Successfully generated MCQs")
        state["mcqs"] = parsed_output.mcqs
    except Exception as e:
        logger.error(f"Error generating MCQs: {str(e)}")
        raise

    return state
