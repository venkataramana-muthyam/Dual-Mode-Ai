import chromadb
from sentence_transformers import SentenceTransformer
import uuid
import os
from dotenv import load_dotenv
from google import genai

# Load environment variables
load_dotenv()

# Initialize Gemini Client
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

_embedder = None
_chroma_client = None

def _get_embedder():
    """Lazy initialization of the embedding model."""
    global _embedder
    if _embedder is None:
        _embedder = SentenceTransformer("all-MiniLM-L6-v2")
    return _embedder

def _get_chroma_client():
    """Lazy initialization of the ChromaDB persistent client."""
    global _chroma_client
    if _chroma_client is None:
        _chroma_client = chromadb.PersistentClient(path="chroma_db")
    return _chroma_client

def _chunk_text(text: str, size: int = 800, overlap: int = 100) -> list:
    """Split text into chunks with overlapping context."""
    chunks, i = [], 0
    while i < len(text):
        chunks.append(text[i:i + size])
        i += size - overlap
    return chunks

def create_knowledge_base(session_id: str, transcript: str):
    """Embed and store transcript chunks in a per-session collection."""
    chroma = _get_chroma_client()
    try:
        chroma.delete_collection(session_id)
    except Exception:
        pass
    
    col = chroma.create_collection(session_id)
    chunks = _chunk_text(transcript)
    
    if not chunks:
        return
        
    embeddings = _get_embedder().encode(chunks).tolist()
    col.add(
        documents=chunks,
        embeddings=embeddings,
        ids=[str(uuid.uuid4()) for _ in chunks],
    )

def query_knowledge_base(session_id: str, question: str, top_k: int = 4) -> str:
    """
    Retrieve top-k relevant chunks from ChromaDB, 
    then answer via Gemini using a hybrid approach (Context + General Knowledge).
    """
    chroma = _get_chroma_client()
    col = chroma.get_collection(session_id)
    
    # 1. Search ChromaDB for relevant context
    q_emb = _get_embedder().encode([question]).tolist()
    results = col.query(query_embeddings=q_emb, n_results=top_k)
    context = "\n\n".join(results["documents"][0]) if results["documents"] else ""

    # 2. Hybrid Multilingual Prompt
    prompt = f"""You are an expert AI assistant with global multilingual capabilities.

CONTEXT FROM DOCUMENT:
{context}

USER QUESTION: {question}

INSTRUCTIONS:
1. LANGUAGE: Detect the language of the USER QUESTION and respond in the EXACT SAME LANGUAGE (Telugu, Hindi, English, Spanish, etc.).
2. DOCUMENT QUESTIONS: If the question is about the meeting, document, tasks, or transcript, answer STRICTLY based on the provided CONTEXT. If the answer is truly missing from the context, state that it's not in the document.
3. GENERAL QUESTIONS: If the question is general (e.g., "how do you know?", "what is AI?", "who are you?"), use your own general knowledge to answer naturally. Do not say "I cannot find this in the context."
4. TRANSLATION: If asked to translate or summarize in a specific language, do so accurately.
5. CONCISENESS: Keep the answer helpful and direct.
"""
    
    # 3. Generate the response using Gemini
    try:
        resp = client.models.generate_content(
            model="gemini-3.5-flash-lite", 
            contents=prompt,
            config={"temperature": 0.3} # Slightly increased for more natural general conversation
        )
        return resp.text
    except Exception as e:
        return f"⚠️ Error: {str(e)}"