from pydantic import BaseModel, Field
from typing import List, Optional

class ActionItem(BaseModel):
    task: str = Field(description="The task to be done")
    assignee: str = Field(description="Person responsible, or 'Unassigned'")
    deadline: str = Field(description="Deadline date, or 'Not specified'")

class MeetingSummary(BaseModel):
    objective: str = Field(description="The main objective or aim of the meeting")
    summary: str = Field(description="A comprehensive and detailed summary of the discussion")
    decisions: List[str] = Field(description="Final decisions made during the meeting")
    pending_items: List[str] = Field(description="Topics that were not resolved or need follow-up")
    action_items: List[ActionItem] = Field(description="List of actionable tasks")
    next_steps: str = Field(description="What happens next after this meeting")