
from rpms.dao.placement_dao import PlacementDAO
from rpms.dao.offer_dao import OfferDAO


class PlacementService:

    def __init__(self):
        self.placement_dao = PlacementDAO()
        self.offer_dao = OfferDAO()

    # Create placement from an accepted offer
    def create_placement(self, offer_id):

        if offer_id <= 0:
            raise ValueError("Invalid offer ID.")

        # Check whether offer exists
        offer = self.offer_dao.find_by_id(offer_id)

        if not offer:
            raise ValueError("Offer not found.")

        # Only accepted offers can become placements
        if offer["offer_status"] != "ACCEPTED":
            raise ValueError(
                "Only accepted offers can create placements."
            )

        # Check whether placement already exists
        existing_placements = self.placement_dao.find_all()

        for placement in existing_placements:
            if placement["offer_id"] == offer_id:
                raise ValueError(
                    "A placement already exists for this offer."
                )

        # Get application details
        con = None
        cursor = None

        from rpms.util.db_connection import get_connection

        try:
            con = get_connection()
            cursor = con.cursor(dictionary=True)

            query = """
                SELECT
                    a.candidate_id,
                    a.job_id,
                    j.company_id
                FROM applications a
                JOIN jobs j ON a.job_id = j.job_id
                WHERE a.application_id = %s
            """

            cursor.execute(query, (offer["application_id"],))
            application = cursor.fetchone()

        finally:
            if cursor:
                cursor.close()
            if con:
                con.close()

        if not application:
            raise ValueError("Application details not found.")

        # Create placement
        from rpms.model.placement import Placement

        placement = Placement(
            candidate_id=application["candidate_id"],
            company_id=application["company_id"],
            job_id=application["job_id"],
            offer_id=offer["offer_id"],
            designation=offer["designation"],
            final_package_lpa=float(offer["offered_package_lpa"]),
            expected_joining_date=offer["expected_joining_date"],
            joining_status="PENDING",
            placement_status="ACTIVE"
        )

        placement_id = self.placement_dao.save(placement)

        return {
            "placement_id": placement_id,
            "message": "Placement created successfully."
        }

    # Get all placements
    def get_all_placements(self):
        return self.placement_dao.find_all()

    # Get placement by ID
    def get_placement_by_id(self, placement_id):

        if placement_id <= 0:
            raise ValueError("Invalid placement ID.")

        placement = self.placement_dao.find_by_id(placement_id)

        if not placement:
            raise ValueError("Placement not found.")

        return placement
