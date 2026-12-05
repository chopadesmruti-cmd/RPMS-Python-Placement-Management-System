
from rpms.util.db_connection import get_connection


class CompanyDAO:

    def save(self, company):
        con = None
        cursor = None

        try:
            con = get_connection()
            cursor = con.cursor()

            query = """
                INSERT INTO companies (
                    company_code,
                    company_name,
                    industry,
                    website,
                    location,
                    company_type,
                    hr_name,
                    hr_email,
                    hr_mobile,
                    status
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """

            values = (
                company.company_code,
                company.company_name,
                company.industry,
                company.website,
                company.location,
                company.company_type,
                company.hr_name,
                company.hr_email,
                company.hr_mobile,
                company.status
            )

            cursor.execute(query, values)
            con.commit()

            return cursor.lastrowid

        except Exception:
            if con:
                con.rollback()
            raise

        finally:
            if cursor:
                cursor.close()
            if con:
                con.close()

    def find_all(self):
        con = None
        cursor = None

        try:
            con = get_connection()
            cursor = con.cursor(dictionary=True)

            cursor.execute("""
                SELECT *
                FROM companies
                ORDER BY company_id DESC
            """)

            return cursor.fetchall()

        finally:
            if cursor:
                cursor.close()
            if con:
                con.close()

    def find_by_id(self, company_id):
        con = None
        cursor = None

        try:
            con = get_connection()
            cursor = con.cursor(dictionary=True)

            cursor.execute(
                "SELECT * FROM companies WHERE company_id = %s",
                (company_id,)
            )

            return cursor.fetchone()

        finally:
            if cursor:
                cursor.close()
            if con:
                con.close()

    def update(self, company):
        con = None
        cursor = None

        try:
            con = get_connection()
            cursor = con.cursor()

            query = """
                UPDATE companies
                SET company_name = %s,
                    industry = %s,
                    website = %s,
                    location = %s,
                    company_type = %s,
                    hr_name = %s,
                    hr_email = %s,
                    hr_mobile = %s,
                    status = %s
                WHERE company_id = %s
            """

            values = (
                company.company_name,
                company.industry,
                company.website,
                company.location,
                company.company_type,
                company.hr_name,
                company.hr_email,
                company.hr_mobile,
                company.status,
                company.company_id
            )

            cursor.execute(query, values)
            con.commit()

            return cursor.rowcount > 0

        except Exception:
            if con:
                con.rollback()
            raise

        finally:
            if cursor:
                cursor.close()
            if con:
                con.close()

    def deactivate(self, company_id):
        con = None
        cursor = None

        try:
            con = get_connection()
            cursor = con.cursor()

            cursor.execute("""
                UPDATE companies
                SET status = 'INACTIVE'
                WHERE company_id = %s
            """, (company_id,))

            con.commit()
            return cursor.rowcount > 0

        except Exception:
            if con:
                con.rollback()
            raise

        finally:
            if cursor:
                cursor.close()
            if con:
                con.close()

    def search(self, keyword):
        con = None
        cursor = None

        try:
            con = get_connection()
            cursor = con.cursor(dictionary=True)

            search_value = f"%{keyword}%"

            cursor.execute("""
                SELECT *
                FROM companies
                WHERE company_name LIKE %s
                   OR company_code LIKE %s
                   OR industry LIKE %s
                   OR location LIKE %s
                   OR hr_name LIKE %s
                ORDER BY company_id DESC
            """, (
                search_value,
                search_value,
                search_value,
                search_value,
                search_value
            ))

            return cursor.fetchall()

        finally:
            if cursor:
                cursor.close()
            if con:
                con.close()
