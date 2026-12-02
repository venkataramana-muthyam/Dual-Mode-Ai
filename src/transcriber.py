import os
from dotenv import load_dotenv
from google import genai

# Load environment variables
load_dotenv()

# Initialize the Gemini client
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def transcribe_audio(file_path: str) -> str:
    """Transcribes the audio/video file using Gemini."""
    try:
        # Upload the audio file to Gemini
        audio_file = client.files.upload(file=file_path)
        
        # Prompt for accurate transcription
        prompt = "Please transcribe this audio file accurately. Provide only the transcription text."
        
        # Generate the transcription
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=[prompt, audio_file]
        )
        
        # Clean up: delete the uploaded file
        client.files.delete(name=audio_file.name)
        
        return response.text
    except Exception as e:
        return f"Error transcribing audio: {str(e)}"


def extract_text_from_document(file_path: str) -> str:
    """
    Extracts text AND visual descriptions from Images and PDFs using Gemini Vision.
    This allows the RAG system to search inside documents and images.
    """
    try:
        # Upload the image or PDF to Gemini
        doc_file = client.files.upload(file=file_path)
        
        # Prompt to extract both text and visual context
        prompt = """Analyze this document/image and provide a detailed description:
1. Extract ALL text exactly as it appears.
2. Describe the visual elements (objects, people, colors, charts, diagrams).
3. Explain the context or meaning of the image.
"""
        
        # Generate the extraction using Gemini Vision
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=[prompt, doc_file]
        )
        
        # Clean up: delete the uploaded file
        client.files.delete(name=doc_file.name)
        
        return response.text
    except Exception as e:
        return f"Error extracting text from document: {str(e)}"