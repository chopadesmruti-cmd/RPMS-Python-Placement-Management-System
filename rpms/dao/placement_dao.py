
from rpms.util.db_connection import get_connection


class PlacementDAO:

    # Save a new placement
    def save(self, placement):
        con = None
        cursor = None

        try:
            con = get_connection()
            cursor = con.cursor()

            query = """
                INSERT INTO placements (
                    candidate_id,
                    company_id,
                    job_id,
                    offer_id,
                    designation,
                    final_package_lpa,
                    expected_joining_date,
                    actual_joining_date,
                    joining_status,
                    placement_status
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """

            values = (
                placement.candidate_id,
                placement.company_id,
                placement.job_id,
                placement.offer_id,
                placement.designation,
                placement.final_package_lpa,
                placement.expected_joining_date,
                placement.actual_joining_date,
                placement.joining_status,
                placement.placement_status
            )

            cursor.execute(query, values)
            con.commit()

            return cursor.lastrowid

        except Exception as e:
            if con:
                con.rollback()
            raise e

        finally:
            if cursor:
                cursor.close()
            if con:
                con.close()

    # Get all placements with candidate, company and job details
    def find_all(self):
        con = None
        cursor = None

        try:
            con = get_connection()
            cursor = con.cursor(dictionary=True)

            query = """
                SELECT
                    p.placement_id,
                    p.candidate_id,
                    p.company_id,
                    p.job_id,
                    p.offer_id,
                    p.designation,
                    p.final_package_lpa,
                    p.expected_joining_date,
                    p.actual_joining_date,
                    p.joining_status,
                    p.placement_status,
                    o.offer_date,
                    c.full_name AS candidate_name,
                    co.company_name AS company_name,
                    j.job_title AS job_title

                FROM placements p

                JOIN candidates c
                    ON p.candidate_id = c.candidate_id

                JOIN companies co
                    ON p.company_id = co.company_id

                JOIN jobs j
                    ON p.job_id = j.job_id

                JOIN offers o
                    ON p.offer_id = o.offer_id

                ORDER BY p.placement_id DESC
            """

            cursor.execute(query)
            return cursor.fetchall()

        finally:
            if cursor:
                cursor.close()
            if con:
                con.close()

    # Get placement by ID
    def find_by_id(self, placement_id):
        con = None
        cursor = None

        try:
            con = get_connection()
            cursor = con.cursor(dictionary=True)

            query = """
                SELECT *
                FROM placements
                WHERE placement_id = %s
            """

            cursor.execute(query, (placement_id,))
            return cursor.fetchone()

        finally:
            if cursor:
                cursor.close()
            if con:
                con.close()
