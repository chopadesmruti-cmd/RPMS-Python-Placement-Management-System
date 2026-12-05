
from rpms.model.application import Application
from rpms.util.db_connection import get_connection


class ApplicationDAO:

    # Save a new application
    def save(self, app: Application) -> int:
        sql = '''
            INSERT INTO applications
            (
                application_code,
                candidate_id,
                job_id,
                eligibility_status,
                eligibility_reason,
                application_status
            )
            VALUES (%s, %s, %s, %s, %s, %s)
        '''

        con = get_connection()

        try:
            cur = con.cursor()

            cur.execute(sql, (
                app.application_code,
                app.candidate_id,
                app.job_id,
                app.eligibility_status,
                app.eligibility_reason,
                app.application_status
            ))

            con.commit()
            return cur.lastrowid

        finally:
            con.close()

    # Check whether candidate already applied for this job
    def exists(self, candidate_id: int, job_id: int) -> bool:
        con = get_connection()

        try:
            cur = con.cursor()

            cur.execute(
                """
                SELECT 1
                FROM applications
                WHERE candidate_id = %s AND job_id = %s
                """,
                (candidate_id, job_id)
            )

            return cur.fetchone() is not None

        finally:
            con.close()

    # Find applications by candidate ID
    def find_by_candidate(self, candidate_id: int):
        con = get_connection()

        try:
            cur = con.cursor(dictionary=True)

            cur.execute(
                """
                SELECT *
                FROM applications
                WHERE candidate_id = %s
                ORDER BY application_id DESC
                """,
                (candidate_id,)
            )

            return cur.fetchall()

        finally:
            con.close()

    # Find application by application ID
    def find_by_id(self, application_id: int):
        con = get_connection()

        try:
            cur = con.cursor(dictionary=True)

            cur.execute(
                """
                SELECT *
                FROM applications
                WHERE application_id = %s
                """,
                (application_id,)
            )

            return cur.fetchone()

        finally:
            con.close()

    # Find all applications with candidate, job and company details
    def find_all(self):
        con = get_connection()

        try:
            cur = con.cursor(dictionary=True)

            cur.execute(
                """
                SELECT
                    a.*,
                    c.full_name,
                    j.job_title,
                    co.company_name
                FROM applications a
                JOIN candidates c
                    ON a.candidate_id = c.candidate_id
                JOIN jobs j
                    ON a.job_id = j.job_id
                LEFT JOIN companies co
                    ON j.company_id = co.company_id
                ORDER BY a.application_id DESC
                """
            )

            return cur.fetchall()

        finally:
            con.close()
