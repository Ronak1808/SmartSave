import os
from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.utils import embedding_functions

# Model "all-MiniLM-L6-v2" is the industry standard for fast, local semantic search.
MODEL_NAME = "all-MiniLM-L6-v2"

# ChromaDB wrapper for SentenceTransformers
sentence_transformer_ef = embedding_functions.SentenceTransformerEmbeddingFunction(model_name=MODEL_NAME)

def get_chroma_client():
    """Initializes the local vector database."""
    # Storing the database in a local .chroma folder so it persists across runs
    persist_directory = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".chroma")
    return chromadb.PersistentClient(path=persist_directory)

def get_or_create_collection():
    client = get_chroma_client()
    return client.get_or_create_collection(
        name="contextfs_files", 
        embedding_function=sentence_transformer_ef
    )

def chunk_text(text: str, chunk_size: int = 300, overlap: int = 50) -> list[str]:
    """
    Splits long text into smaller chunks. 
    Overlap ensures we don't cut off context exactly in the middle of an important sentence.
    """
    words = text.split()
    chunks = []
    
    for i in range(0, len(words), chunk_size - overlap):
        chunk = " ".join(words[i:i + chunk_size])
        if chunk.strip():
            chunks.append(chunk)
        if i + chunk_size >= len(words):
            break
            
    return chunks

def embed_and_store(filepath: str, text: str):
    """Chunks the text, converts to Vectors, and saves to ChromaDB."""
    if not text.strip():
        return
        
    collection = get_or_create_collection()
    
    # 1. Split the document into manageable chunks
    chunks = chunk_text(text)
    
    # 2. Prepare data for insertion
    ids = [f"{filepath}_chunk_{i}" for i in range(len(chunks))]
    metadatas = [{"source": filepath} for _ in range(len(chunks))]
    
    # 3. Insert cleanly (ChromaDB will automatically generate the vectors using our embedding_function)
    try:
        collection.upsert(
            documents=chunks,
            metadatas=metadatas,
            ids=ids
        )
        print(f"Stored {len(chunks)} contextual chunks for {filepath}!")
    except Exception as e:
        print(f"Failed to store {filepath} vector data: {e}")
