
from rpms.model.interview import Interview
from rpms.util.db_connection import get_connection


class InterviewDAO:

    # Schedule a new interview
    def save(self, interview: Interview) -> int:
        sql = """
            INSERT INTO interview_rounds
            (
                application_id,
                round_number,
                round_type,
                scheduled_date,
                scheduled_time,
                mode,
                interviewer_name,
                meeting_or_location,
                status
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        con = get_connection()

        try:
            cur = con.cursor()

            cur.execute(sql, (
                interview.application_id,
                interview.round_number,
                interview.round_type,
                interview.scheduled_date,
                interview.scheduled_time,
                interview.mode,
                interview.interviewer_name,
                interview.meeting_or_location,
                interview.status
            ))

            con.commit()
            return cur.lastrowid

        finally:
            con.close()

    # Convert database date and time values into JSON-friendly strings
    def convert_values(self, row):
        if row is None:
            return None

        for key, value in row.items():
            if value is not None:
                if key in ("scheduled_time", "scheduled_date", "created_at"):
                    row[key] = str(value)

        return row

    # Find all interviews
    def find_all(self):
        con = get_connection()

        try:
            cur = con.cursor(dictionary=True)

            cur.execute("""
                SELECT
                    i.*,
                    a.application_code,
                    c.full_name,
                    j.job_title,
                    co.company_name
                FROM interview_rounds i
                JOIN applications a
                    ON i.application_id = a.application_id
                JOIN candidates c
                    ON a.candidate_id = c.candidate_id
                JOIN jobs j
                    ON a.job_id = j.job_id
                LEFT JOIN companies co
                    ON j.company_id = co.company_id
                ORDER BY i.interview_id DESC
            """)

            rows = cur.fetchall()

            return [self.convert_values(row) for row in rows]

        finally:
            con.close()

    # Find interview by ID
    def find_by_id(self, interview_id: int):
        con = get_connection()

        try:
            cur = con.cursor(dictionary=True)

            cur.execute("""
                SELECT *
                FROM interview_rounds
                WHERE interview_id = %s
            """, (interview_id,))

            row = cur.fetchone()

            return self.convert_values(row)

        finally:
            con.close()
