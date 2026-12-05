
from dataclasses import dataclass
from datetime import date, time, datetime


@dataclass
class Interview:
    interview_id: int | None = None
    application_id: int = 0
    round_number: int = 1
    round_type: str = ""
    scheduled_date: date | None = None
    scheduled_time: time | None = None
    mode: str = ""
    interviewer_name: str | None = None
    meeting_or_location: str | None = None
    status: str = "SCHEDULED"
    created_at: datetime | None = None
