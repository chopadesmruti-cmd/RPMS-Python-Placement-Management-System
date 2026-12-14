
from uuid import uuid4

from rpms.exception.exceptions import CandidateNotFoundError

from rpms.util.validation import (
    is_valid_email,
    is_valid_mobile,
    is_valid_percentage,
    is_valid_backlog_count
)


class CandidateService:

    def __init__(self, candidate_dao):
        self.candidate_dao = candidate_dao

    def _validate_candidate(self, candidate):
        if not candidate.full_name.strip():
            raise ValueError("Candidate name is required")

        if not candidate.qualification.strip():
            raise ValueError("Qualification is required")

        if not candidate.primary_technology.strip():
            raise ValueError("Primary technology is required")

        if not is_valid_email(candidate.email):
            raise ValueError("Invalid email")

        if not is_valid_mobile(candidate.mobile):
            raise ValueError("Mobile must contain 10 digits")

        if not is_valid_percentage(candidate.percentage):
            raise ValueError("Percentage must be 0-100")

        if not is_valid_backlog_count(candidate.backlog_count):
            raise ValueError("Backlog count cannot be negative")

        if candidate.passing_year <= 0:
            raise ValueError("Enter a valid passing year")

    # CREATE
    def add_candidate(self, candidate):
        self._validate_candidate(candidate)

        if self.candidate_dao.find_by_email(candidate.email):
            raise ValueError("Duplicate email")

        if self.candidate_dao.find_by_mobile(candidate.mobile):
            raise ValueError("Duplicate mobile")

        # Automatically generate Candidate Code
        if not candidate.candidate_code:
            candidate.candidate_code = "CAN" + uuid4().hex[:8].upper()

        return self.candidate_dao.save(candidate)

    # READ ONE
    def get_candidate(self, candidate_id):
        candidate = self.candidate_dao.find_by_id(candidate_id)

        if not candidate:
            raise CandidateNotFoundError(
                f"Candidate ID {candidate_id} not found"
            )

        return candidate

    # READ ALL
    def get_all_candidates(self):
        return self.candidate_dao.find_all()

    # UPDATE
    def update_candidate(self, candidate):
        existing = self.get_candidate(candidate.candidate_id)

        self._validate_candidate(candidate)

        email_candidate = self.candidate_dao.find_by_email(candidate.email)

        if (
            email_candidate
            and email_candidate.candidate_id != candidate.candidate_id
        ):
            raise ValueError("Email already belongs to another candidate")

        mobile_candidate = self.candidate_dao.find_by_mobile(candidate.mobile)

        if (
            mobile_candidate
            and mobile_candidate.candidate_id != candidate.candidate_id
        ):
            raise ValueError("Mobile already belongs to another candidate")

        return self.candidate_dao.update(candidate)

    # DELETE
    def delete_candidate(self, candidate_id):
        self.get_candidate(candidate_id)
        return self.candidate_dao.delete(candidate_id)
