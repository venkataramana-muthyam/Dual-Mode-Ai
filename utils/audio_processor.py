import os
from pydub import AudioSegment

# Gemini API limit is 20MB for inline uploads. We use 18MB to be safe.
MAX_CHUNK_MB = 18  

def split_audio(file_path: str, out_dir: str = "data/chunks") -> list:
    """Split audio into <18MB chunks for Gemini API. Returns list of chunk paths."""
    os.makedirs(out_dir, exist_ok=True)
    size_mb = os.path.getsize(file_path) / (1024 * 1024)
    
    # If the file is already smaller than the limit, return it as is
    if size_mb <= MAX_CHUNK_MB:
        return [file_path]

    # Load audio and calculate chunk size
    audio = AudioSegment.from_file(file_path)
    total_ms = len(audio)
    
    # Calculate how many milliseconds correspond to the max chunk size
    chunk_ms = int(total_ms * (MAX_CHUNK_MB / size_mb))
    
    base = os.path.splitext(os.path.basename(file_path))[0]
    chunks = []
    
    for i, start in enumerate(range(0, total_ms, chunk_ms)):
        chunk = audio[start:start + chunk_ms]
        path = os.path.join(out_dir, f"{base}_part{i}.mp3")
        chunk.export(path, format="mp3")
        chunks.append(path)
        
    return chunks