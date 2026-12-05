
from datetime import date

from rpms.util.db_connection import get_connection


class OfferDAO:

    # Add a new offer
    def save(self, offer):
        con = None
        cursor = None

        try:
            con = get_connection()
            cursor = con.cursor()

            offer_date = getattr(offer, "offer_date", None) or date.today()
            expected_joining_date = getattr(
                offer, "expected_joining_date", None
            )
            remarks = getattr(offer, "remarks", None)

            query = """
                INSERT INTO offers (
                    offer_code,
                    application_id,
                    designation,
                    offered_package_lpa,
                    offer_date,
                    expected_joining_date,
                    offer_status,
                    remarks
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """

            values = (
                offer.offer_code,
                offer.application_id,
                offer.designation,
                offer.offered_package_lpa,
                offer_date,
                expected_joining_date,
                offer.offer_status,
                remarks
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

    # Get all offers
    def find_all(self):
        con = None
        cursor = None

        try:
            con = get_connection()
            cursor = con.cursor(dictionary=True)

            query = """
                SELECT *
                FROM offers
                ORDER BY offer_id DESC
            """

            cursor.execute(query)
            return cursor.fetchall()

        finally:
            if cursor:
                cursor.close()
            if con:
                con.close()

    # Get offer by ID
    def find_by_id(self, offer_id):
        con = None
        cursor = None

        try:
            con = get_connection()
            cursor = con.cursor(dictionary=True)

            query = """
                SELECT *
                FROM offers
                WHERE offer_id = %s
            """

            cursor.execute(query, (offer_id,))
            return cursor.fetchone()

        finally:
            if cursor:
                cursor.close()
            if con:
                con.close()

    # Get offer by application ID
    def find_by_application(self, application_id):
        con = None
        cursor = None

        try:
            con = get_connection()
            cursor = con.cursor(dictionary=True)

            query = """
                SELECT *
                FROM offers
                WHERE application_id = %s
            """

            cursor.execute(query, (application_id,))
            return cursor.fetchone()

        finally:
            if cursor:
                cursor.close()
            if con:
                con.close()

    # Update offer status
    def update_status(self, offer_id, offer_status):
        con = None
        cursor = None

        try:
            con = get_connection()
            cursor = con.cursor()

            query = """
                UPDATE offers
                SET offer_status = %s
                WHERE offer_id = %s
            """

            cursor.execute(query, (offer_status, offer_id))
            con.commit()

            return cursor.rowcount > 0

        except Exception as e:
            if con:
                con.rollback()
            raise e

        finally:
            if cursor:
                cursor.close()
            if con:
                con.close()
