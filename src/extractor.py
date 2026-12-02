import os, json
from dotenv import load_dotenv
from google import genai
from src.schemas import MeetingSummary

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def extract_summary_and_tasks(transcript: str) -> MeetingSummary:
    """Extracts a highly structured summary, decisions, and action items."""
    
    
    prompt = f"""You are an expert AI Meeting Assistant. Analyze the following meeting transcript and extract key information.
    
STRICT RULES:
1. ONLY use information explicitly stated in the transcript. Do NOT invent names, tasks, or deadlines.
2. If a deadline or assignee is not mentioned, write "Not specified".
3. Be concise but comprehensive in the summary.

Transcript:
{transcript[:15000]}

Respond ONLY with a valid JSON object matching this exact schema:
{{
  "objective": "Main aim of the meeting",
  "summary": "Detailed paragraph summarizing the discussion",
  "decisions": ["Decision 1", "Decision 2"],
  "pending_items": ["Unresolved topic 1", "Unresolved topic 2"],
  "action_items": [
    {{"task": "Task description", "assignee": "Name or Unassigned", "deadline": "Date or Not specified"}}
  ],
  "next_steps": "What happens next"
}}
"""
    
    try:
        resp = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
            config={
                "temperature": 0.1, 
                "response_mime_type": "application/json" 
            }
        )
        
        raw_text = resp.text.strip()
        
        
        if raw_text.startswith("```json"):
            raw_text = raw_text[7:]
        if raw_text.startswith("```"):
            raw_text = raw_text[3:]
        if raw_text.endswith("```"):
            raw_text = raw_text[:-3]
            
        data = json.loads(raw_text.strip())
        return MeetingSummary(**data)
        
    except Exception as e:
        print(f"Error parsing JSON: {e}")
       
        return MeetingSummary(
            objective="Failed to extract", 
            summary="An error occurred while analyzing the transcript.",
            decisions=[], pending_items=[], action_items=[], next_steps="N/A"
        )