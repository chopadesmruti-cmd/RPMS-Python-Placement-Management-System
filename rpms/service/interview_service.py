
from datetime import date

from rpms.model.interview import Interview


class InterviewService:

    def __init__(self, interview_dao, application_dao):
        self.interview_dao = interview_dao
        self.application_dao = application_dao

    # Schedule a new interview
    def schedule_interview(self, data: dict) -> int:

        application_id = int(data.get("application_id", 0))
        round_number = int(data.get("round_number", 1))
        round_type = data.get("round_type", "").strip()
        scheduled_date = data.get("scheduled_date")
        scheduled_time = data.get("scheduled_time")
        mode = data.get("mode", "").strip().upper()

        interviewer_name = data.get("interviewer_name")
        meeting_or_location = data.get("meeting_or_location")

        if application_id <= 0:
            raise ValueError("Valid application ID is required")

        if not self.application_dao.find_by_id(application_id):
            raise ValueError("Application not found")

        if round_number <= 0:
            raise ValueError("Round number must be greater than zero")

        if not round_type:
            raise ValueError("Interview round type is required")

        if not scheduled_date:
            raise ValueError("Interview date is required")

        try:
            scheduled_date = date.fromisoformat(scheduled_date)
        except ValueError:
            raise ValueError("Date must be in YYYY-MM-DD format")

        if scheduled_date < date.today():
            raise ValueError("Interview date cannot be in the past")

        if not scheduled_time:
            raise ValueError("Interview time is required")

        if mode not in ("ONLINE", "OFFLINE"):
            raise ValueError("Mode must be ONLINE or OFFLINE")

        if not interviewer_name:
            interviewer_name = None

        if not meeting_or_location:
            meeting_or_location = None

        interview = Interview(
            application_id=application_id,
            round_number=round_number,
            round_type=round_type,
            scheduled_date=scheduled_date,
            scheduled_time=scheduled_time,
            mode=mode,
            interviewer_name=interviewer_name,
            meeting_or_location=meeting_or_location,
            status="SCHEDULED"
        )

        return self.interview_dao.save(interview)

    # Get all interviews
    def get_all_interviews(self):
        return self.interview_dao.find_all()

    # Get interview by ID
    def get_interview_by_id(self, interview_id: int):
        interview = self.interview_dao.find_by_id(interview_id)

        if not interview:
            raise ValueError("Interview not found")

        return interview
