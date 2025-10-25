import logging
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings

# Configure logging
logger = logging.getLogger(__name__)

# Initialize HuggingFace embeddings model
embedding = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

def create_faiss_index(transcript: str) -> FAISS:
    """
    Create a FAISS vector store from a text transcript.
    
    Args:
        transcript (str): Input text to be processed and indexed
        
    Returns:
        FAISS: A FAISS vector store containing the embedded text chunks
    """
    logger.info("Starting to create FAISS index")
    
    # Create a Document object from the transcript
    doc = Document(page_content=transcript)
    logger.debug(f"Created document with length: {len(transcript)}")
    
    # Initialize text splitter with specified chunk size and overlap
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)  
    # Split the document into chunks
    chunks = splitter.split_documents([doc])
    logger.debug(f"Split document into {len(chunks)} chunks")
    
    # Create and return the FAISS vector store
    vectorstore = FAISS.from_documents(chunks, embedding)
    logger.info("Successfully created FAISS index")
    
    return vectorstore