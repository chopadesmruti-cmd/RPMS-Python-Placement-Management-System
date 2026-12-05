
from uuid import uuid4
from datetime import date

from rpms.dao.offer_dao import OfferDAO


class OfferService:

    def __init__(self):
        self.offer_dao = OfferDAO()

    # Create a new offer
    def create_offer(self, offer):

        if offer.application_id <= 0:
            raise ValueError("Please select a valid application.")

        if not offer.designation or not offer.designation.strip():
            raise ValueError("Designation is required.")

        if offer.offered_package_lpa <= 0:
            raise ValueError("Offered package must be greater than zero.")

        if offer.offer_status not in ["OFFERED", "ACCEPTED", "REJECTED", "WITHDRAWN"]:
            raise ValueError("Invalid offer status.")

        # Check whether an offer already exists
        existing_offer = self.offer_dao.find_by_application(
            offer.application_id
        )

        if existing_offer:
            raise ValueError("An offer already exists for this application.")

        # Generate unique offer code
        offer.offer_code = "OFF-" + uuid4().hex[:8].upper()

        # Set offer date
        if not getattr(offer, "offer_date", None):
            offer.offer_date = date.today()

        # Save offer
        offer_id = self.offer_dao.save(offer)

        return {
            "offer_id": offer_id,
            "offer_code": offer.offer_code,
            "message": "Offer created successfully."
        }

    # Get all offers
    def get_all_offers(self):
        return self.offer_dao.find_all()

    # Get offer by ID
    def get_offer_by_id(self, offer_id):

        if offer_id <= 0:
            raise ValueError("Invalid offer ID.")

        offer = self.offer_dao.find_by_id(offer_id)

        if not offer:
            raise ValueError("Offer not found.")

        return offer

    # Update offer status
    def update_offer_status(self, offer_id, offer_status):

        allowed_statuses = [
            "OFFERED", "ACCEPTED", "REJECTED", "WITHDRAWN"
        ]

        if offer_status not in allowed_statuses:
            raise ValueError("Invalid offer status.")

        offer = self.offer_dao.find_by_id(offer_id)

        if not offer:
            raise ValueError("Offer not found.")

        self.offer_dao.update_status(offer_id, offer_status)

        return {
            "message": "Offer status updated successfully.",
            "offer_id": offer_id,
            "offer_status": offer_status
        }
