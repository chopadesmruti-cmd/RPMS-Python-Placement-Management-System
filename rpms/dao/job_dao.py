
from rpms.model.job import Job
from rpms.util.db_connection import get_connection


class JobDAO:

    def save(self, job):
        con = get_connection()
        try:
            cur = con.cursor()

            query = """
                INSERT INTO jobs (
                    job_code, company_id, job_title, employment_type,
                    location, openings, min_package_lpa, max_package_lpa,
                    min_percentage, min_passing_year, max_passing_year,
                    max_backlogs, experience_min_years, qualification_rule,
                    posted_date, application_deadline, status, created_by
                )
                VALUES (
                    %s, %s, %s, %s, %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s, %s, %s, %s, %s
                )
            """

            # Default admin user ID (1) is assigned as the job creator.
            created_by = 1

            values = (
                job.job_code,
                job.company_id,
                job.job_title,
                job.employment_type,
                job.location,
                job.openings,
                job.min_package_lpa,
                job.max_package_lpa,
                job.min_percentage,
                job.min_passing_year,
                job.max_passing_year,
                job.max_backlogs,
                job.experience_min_years,
                job.qualification_rule,
                job.posted_date,
                job.application_deadline,
                job.status,
                created_by
            )

            cur.execute(query, values)
            con.commit()
            return cur.lastrowid

        except Exception:
            con.rollback()
            raise
        finally:
            con.close()

    def find_all(self):
        con = get_connection()
        try:
            cur = con.cursor(dictionary=True)
            cur.execute("SELECT * FROM jobs ORDER BY job_id DESC")
            return [self._map(row) for row in cur.fetchall()]
        finally:
            con.close()

    def find_by_id(self, job_id: int):
        con = get_connection()
        try:
            cur = con.cursor(dictionary=True)
            cur.execute(
                "SELECT * FROM jobs WHERE job_id = %s",
                (job_id,)
            )
            row = cur.fetchone()
            return self._map(row) if row else None
        finally:
            con.close()

    def find_open_jobs(self):
        con = get_connection()
        try:
            cur = con.cursor(dictionary=True)
            cur.execute("""
                SELECT * FROM jobs
                WHERE status = 'OPEN'
                ORDER BY job_id DESC
            """)
            return [self._map(row) for row in cur.fetchall()]
        finally:
            con.close()

    def update(self, job):
        con = get_connection()
        try:
            cur = con.cursor()

            query = """
                UPDATE jobs SET
                    company_id = %s,
                    job_title = %s,
                    employment_type = %s,
                    location = %s,
                    openings = %s,
                    min_package_lpa = %s,
                    max_package_lpa = %s,
                    min_percentage = %s,
                    min_passing_year = %s,
                    max_passing_year = %s,
                    max_backlogs = %s,
                    experience_min_years = %s,
                    qualification_rule = %s,
                    application_deadline = %s,
                    status = %s
                WHERE job_id = %s
            """

            values = (
                job.company_id,
                job.job_title,
                job.employment_type,
                job.location,
                job.openings,
                job.min_package_lpa,
                job.max_package_lpa,
                job.min_percentage,
                job.min_passing_year,
                job.max_passing_year,
                job.max_backlogs,
                job.experience_min_years,
                job.qualification_rule,
                job.application_deadline,
                job.status,
                job.job_id
            )

            cur.execute(query, values)
            con.commit()
            return cur.rowcount > 0

        except Exception:
            con.rollback()
            raise
        finally:
            con.close()

    def close_job(self, job_id):
        con = get_connection()
        try:
            cur = con.cursor()
            cur.execute("""
                UPDATE jobs
                SET status = 'CLOSED'
                WHERE job_id = %s
            """, (job_id,))
            con.commit()
            return cur.rowcount > 0

        except Exception:
            con.rollback()
            raise
        finally:
            con.close()

    @staticmethod
    def _map(row):
        return Job(
            job_id=row["job_id"],
            job_code=row["job_code"],
            company_id=row["company_id"],
            job_title=row["job_title"],
            employment_type=row["employment_type"],
            location=row["location"],
            openings=row["openings"],
            min_package_lpa=float(row["min_package_lpa"] or 0),
            max_package_lpa=float(row["max_package_lpa"] or 0),
            min_percentage=float(row["min_percentage"] or 0),
            min_passing_year=row["min_passing_year"] or 0,
            max_passing_year=row["max_passing_year"] or 0,
            max_backlogs=row["max_backlogs"] or 0,
            experience_min_years=float(row["experience_min_years"] or 0),
            qualification_rule=row["qualification_rule"],
            posted_date=row["posted_date"],
            application_deadline=row["application_deadline"],
            status=row["status"]
        )
