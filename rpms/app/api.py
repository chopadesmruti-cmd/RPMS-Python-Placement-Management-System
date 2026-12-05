
from flask import Flask, jsonify, request
from flask_cors import CORS
from uuid import uuid4
from datetime import date

from rpms.util.db_connection import get_connection

# Candidate imports
from rpms.model.candidate import Candidate
from rpms.dao.candidate_dao import CandidateDAO
from rpms.service.candidate_service import CandidateService

# Company imports
from rpms.model.company import Company
from rpms.dao.company_dao import CompanyDAO
from rpms.service.company_service import CompanyService

# Job imports
from rpms.model.job import Job
from rpms.dao.job_dao import JobDAO
from rpms.service.job_service import JobService

# Application imports
from rpms.dao.application_dao import ApplicationDAO
from rpms.service.application_service import ApplicationService
from rpms.service.eligibility_service import EligibilityService

# Interview imports
from rpms.model.interview import Interview
from rpms.dao.interview_dao import InterviewDAO
from rpms.service.interview_service import InterviewService
# Offer imports
from rpms.model.offer import Offer
from rpms.dao.offer_dao import OfferDAO
from rpms.service.offer_service import OfferService
# Placement imports
from rpms.model.placement import Placement
from rpms.dao.placement_dao import PlacementDAO
from rpms.service.placement_service import PlacementService
from rpms.exception.exceptions import (
    CandidateNotFoundError,
    JobNotFoundError,
    DuplicateApplicationError,
    CandidateNotEligibleError
)


app = Flask(__name__)
CORS(app)


# =====================================================
# INITIALIZE DAO AND SERVICE
# =====================================================

candidate_dao = CandidateDAO()
candidate_service = CandidateService(candidate_dao)

company_dao = CompanyDAO()
company_service = CompanyService(company_dao)

job_dao = JobDAO()
job_service = JobService(job_dao)

# Application DAO and Service
application_dao = ApplicationDAO()
eligibility_service = EligibilityService()

application_service = ApplicationService(
    candidate_dao,
    job_dao,
    application_dao,
    eligibility_service
)

# Interview DAO and Service
interview_dao = InterviewDAO()

interview_service = InterviewService(
    interview_dao,
    application_dao
)
# Offer DAO and Service
offer_dao = OfferDAO()
offer_service = OfferService()
# Placement DAO and Service
placement_dao = PlacementDAO()
placement_service = PlacementService()
# =====================================================
# CANDIDATE FUNCTIONS
# =====================================================

def candidate_to_dict(candidate):
    return {
        "candidate_id": candidate.candidate_id,
        "candidate_code": candidate.candidate_code,
        "full_name": candidate.full_name,
        "email": candidate.email,
        "mobile": candidate.mobile,
        "qualification": candidate.qualification,
        "passing_year": candidate.passing_year,
        "percentage": candidate.percentage,
        "backlog_count": candidate.backlog_count,
        "primary_technology": candidate.primary_technology,
        "profile_status": candidate.profile_status,
        "placement_status": candidate.placement_status
    }


def candidate_from_request(data):
    if not data:
        raise ValueError("Please provide candidate details")

    full_name = str(data.get("full_name", "")).strip()
    email = str(data.get("email", "")).strip()
    mobile = str(data.get("mobile", "")).strip()
    qualification = str(data.get("qualification", "")).strip()
    technology = str(data.get("primary_technology", "")).strip()

    if not all([full_name, email, mobile, qualification, technology]):
        raise ValueError("All fields are required")

    try:
        passing_year = int(data.get("passing_year"))
        percentage = float(data.get("percentage"))
        backlog_count = int(data.get("backlog_count"))
    except (TypeError, ValueError):
        raise ValueError(
            "Enter valid year, percentage and backlog values"
        )

    return {
        "full_name": full_name,
        "email": email,
        "mobile": mobile,
        "qualification": qualification,
        "passing_year": passing_year,
        "percentage": percentage,
        "backlog_count": backlog_count,
        "primary_technology": technology
    }


# =====================================================
# COMPANY FUNCTIONS
# =====================================================

def company_to_dict(company):
    return {
        "company_id": company["company_id"],
        "company_code": company["company_code"],
        "company_name": company["company_name"],
        "industry": company["industry"],
        "website": company["website"],
        "location": company["location"],
        "company_type": company["company_type"],
        "hr_name": company["hr_name"],
        "hr_email": company["hr_email"],
        "hr_mobile": company["hr_mobile"],
        "status": company["status"],
        "created_at": (
            str(company["created_at"])
            if company["created_at"] else None
        )
    }


def company_from_request(data):
    if not data:
        raise ValueError("Please provide company details")

    company_name = str(data.get("company_name", "")).strip()

    if not company_name:
        raise ValueError("Company name is required")

    return Company(
        company_code="COM" + uuid4().hex[:8].upper(),
        company_name=company_name,
        industry=str(data.get("industry") or "").strip(),
        website=str(data.get("website") or "").strip(),
        location=str(data.get("location") or "").strip(),
        company_type=str(data.get("company_type") or "").strip(),
        hr_name=str(data.get("hr_name") or "").strip(),
        hr_email=str(data.get("hr_email") or "").strip(),
        hr_mobile=str(data.get("hr_mobile") or "").strip(),
        status="ACTIVE"
    )


# =====================================================
# JOB FUNCTIONS
# =====================================================

def job_to_dict(job):
    return {
        "job_id": job.job_id,
        "job_code": job.job_code,
        "company_id": job.company_id,
        "job_title": job.job_title,
        "employment_type": job.employment_type,
        "location": job.location,
        "openings": job.openings,
        "min_package_lpa": job.min_package_lpa,
        "max_package_lpa": job.max_package_lpa,
        "min_percentage": job.min_percentage,
        "min_passing_year": job.min_passing_year,
        "max_passing_year": job.max_passing_year,
        "max_backlogs": job.max_backlogs,
        "experience_min_years": job.experience_min_years,
        "qualification_rule": job.qualification_rule,
        "posted_date": (
            job.posted_date.isoformat()
            if job.posted_date else None
        ),
        "application_deadline": (
            job.application_deadline.isoformat()
            if job.application_deadline else None
        ),
        "status": job.status
    }


def parse_job_date(value, field_name):
    if value is None or value == "":
        return None

    try:
        return date.fromisoformat(str(value))
    except (TypeError, ValueError):
        raise ValueError(
            f"Invalid {field_name}. Use YYYY-MM-DD format"
        )


def job_from_request(data, existing=None):
    if not data:
        raise ValueError("Please provide job details")

    def get_value(field, default=None):
        if field in data:
            return data[field]

        if existing is not None:
            return getattr(existing, field, default)

        return default

    try:
        company_id = int(get_value("company_id", 0))
        openings = int(get_value("openings", 1))
        min_package = float(get_value("min_package_lpa", 0) or 0)
        max_package = float(get_value("max_package_lpa", 0) or 0)
        min_percentage = float(
            get_value("min_percentage", 0) or 0
        )
        max_backlogs = int(get_value("max_backlogs", 0) or 0)
        experience = float(
            get_value("experience_min_years", 0) or 0
        )

        min_passing_year_value = get_value("min_passing_year")
        max_passing_year_value = get_value("max_passing_year")

        min_passing_year = (
            int(min_passing_year_value)
            if min_passing_year_value not in (None, "")
            else None
        )

        max_passing_year = (
            int(max_passing_year_value)
            if max_passing_year_value not in (None, "")
            else None
        )

    except (TypeError, ValueError):
        raise ValueError("Enter valid numeric values for job details")

    job_title = str(get_value("job_title", "") or "").strip()
    employment_type = str(
        get_value("employment_type", "FULL_TIME") or "FULL_TIME"
    ).strip().upper()
    location = str(get_value("location", "") or "").strip()
    qualification_rule = str(
        get_value("qualification_rule", "") or ""
    ).strip()
    status = str(get_value("status", "OPEN") or "OPEN").strip().upper()

    if existing is not None:
        job_code = existing.job_code
        posted_date = existing.posted_date
    else:
        job_code = "JOB" + uuid4().hex[:8].upper()
        posted_date = date.today()

    if "posted_date" in data:
        posted_date = parse_job_date(
            data.get("posted_date"), "posted date"
        )

    application_deadline = parse_job_date(
        get_value("application_deadline"),
        "application deadline"
    )

    return Job(
        job_id=existing.job_id if existing else None,
        job_code=job_code,
        company_id=company_id,
        job_title=job_title,
        employment_type=employment_type,
        location=location,
        openings=openings,
        min_package_lpa=min_package,
        max_package_lpa=max_package,
        min_percentage=min_percentage,
        min_passing_year=min_passing_year,
        max_passing_year=max_passing_year,
        max_backlogs=max_backlogs,
        experience_min_years=experience,
        qualification_rule=qualification_rule,
        posted_date=posted_date,
        application_deadline=application_deadline,
        status=status
    )


# =====================================================
# HOME
# =====================================================

@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "Recruitment & Placement Management API is running!"
    }), 200


# =====================================================
# DATABASE HEALTH CHECK
# =====================================================

@app.route("/api/health", methods=["GET"])
def health():
    try:
        con = get_connection()
        con.close()

        return jsonify({
            "status": "success",
            "message": "Backend and MySQL connected successfully"
        }), 200

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


# =====================================================
# CANDIDATE CRUD
# =====================================================

@app.route("/api/candidates", methods=["GET"])
def get_candidates():
    try:
        candidates = candidate_service.get_all_candidates()

        return jsonify([
            candidate_to_dict(candidate)
            for candidate in candidates
        ]), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/candidates/<int:candidate_id>", methods=["GET"])
def get_candidate(candidate_id):
    try:
        candidate = candidate_service.get_candidate(candidate_id)
        return jsonify(candidate_to_dict(candidate)), 200

    except CandidateNotFoundError as e:
        return jsonify({"error": str(e)}), 404

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/candidates", methods=["POST"])
def add_candidate():
    try:
        data = candidate_from_request(request.get_json(silent=True))

        candidate = Candidate(
            candidate_code="CAN" + uuid4().hex[:8].upper(),
            **data
        )

        candidate_id = candidate_service.add_candidate(candidate)

        return jsonify({
            "message": "Candidate added successfully",
            "candidate_id": candidate_id,
            "candidate_code": candidate.candidate_code
        }), 201

    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/candidates/<int:candidate_id>", methods=["PUT"])
def update_candidate(candidate_id):
    try:
        data = candidate_from_request(request.get_json(silent=True))
        candidate = candidate_service.get_candidate(candidate_id)

        candidate.full_name = data["full_name"]
        candidate.email = data["email"]
        candidate.mobile = data["mobile"]
        candidate.qualification = data["qualification"]
        candidate.passing_year = data["passing_year"]
        candidate.percentage = data["percentage"]
        candidate.backlog_count = data["backlog_count"]
        candidate.primary_technology = data["primary_technology"]

        candidate_service.update_candidate(candidate)

        return jsonify({
            "message": "Candidate updated successfully",
            "candidate_id": candidate_id
        }), 200

    except CandidateNotFoundError as e:
        return jsonify({"error": str(e)}), 404

    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/candidates/<int:candidate_id>", methods=["DELETE"])
def delete_candidate(candidate_id):
    try:
        candidate_service.delete_candidate(candidate_id)

        return jsonify({
            "message": "Candidate deleted successfully",
            "candidate_id": candidate_id
        }), 200

    except CandidateNotFoundError as e:
        return jsonify({"error": str(e)}), 404

    except Exception as e:
        return jsonify({
            "error": (
                "Could not delete candidate. They may have related "
                "applications, interviews or placement records."
            ),
            "details": str(e)
        }), 409


# =====================================================
# COMPANY CRUD
# =====================================================

@app.route("/api/companies", methods=["POST"])
def add_company():
    try:
        company = company_from_request(request.get_json(silent=True))
        company_id = company_service.add_company(company)

        return jsonify({
            "message": "Company added successfully",
            "company_id": company_id,
            "company_code": company.company_code
        }), 201

    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/companies", methods=["GET"])
def get_companies():
    try:
        companies = company_service.get_all_companies()

        return jsonify([
            company_to_dict(company)
            for company in companies
        ]), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/companies/<int:company_id>", methods=["GET"])
def get_company(company_id):
    try:
        company = company_service.get_company(company_id)
        return jsonify(company_to_dict(company)), 200

    except ValueError as e:
        return jsonify({"error": str(e)}), 404

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/companies/<int:company_id>", methods=["PUT"])
def update_company(company_id):
    try:
        data = request.get_json(silent=True)

        if not data:
            raise ValueError("Please provide company details")

        existing = company_service.get_company(company_id)

        company_name = str(data.get("company_name", "")).strip()

        if not company_name:
            raise ValueError("Company name is required")

        existing["company_name"] = company_name
        existing["industry"] = str(data.get("industry") or "").strip()
        existing["website"] = str(data.get("website") or "").strip()
        existing["location"] = str(data.get("location") or "").strip()
        existing["company_type"] = str(
            data.get("company_type") or ""
        ).strip()
        existing["hr_name"] = str(data.get("hr_name") or "").strip()
        existing["hr_email"] = str(data.get("hr_email") or "").strip()
        existing["hr_mobile"] = str(
            data.get("hr_mobile") or ""
        ).strip()
        existing["status"] = str(
            data.get("status") or "ACTIVE"
        ).strip().upper()

        company = Company(
            company_id=company_id,
            company_code=existing["company_code"],
            company_name=existing["company_name"],
            industry=existing["industry"],
            website=existing["website"],
            location=existing["location"],
            company_type=existing["company_type"],
            hr_name=existing["hr_name"],
            hr_email=existing["hr_email"],
            hr_mobile=existing["hr_mobile"],
            status=existing["status"]
        )

        company_service.update_company(company)

        return jsonify({
            "message": "Company updated successfully",
            "company_id": company_id
        }), 200

    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/companies/<int:company_id>", methods=["DELETE"])
def deactivate_company(company_id):
    try:
        company_service.deactivate_company(company_id)

        return jsonify({
            "message": "Company deactivated successfully",
            "company_id": company_id
        }), 200

    except ValueError as e:
        return jsonify({"error": str(e)}), 404

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/companies/search", methods=["GET"])
def search_companies():
    try:
        keyword = request.args.get("keyword", "").strip()

        if not keyword:
            return jsonify({
                "error": "Please enter a search keyword"
            }), 400

        companies = company_service.search_companies(keyword)

        return jsonify([
            company_to_dict(company)
            for company in companies
        ]), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# =====================================================
# JOB CRUD
# =====================================================

# ADD JOB
@app.route("/api/jobs", methods=["POST"])
def add_job():
    try:
        data = request.get_json(silent=True)
        job = job_from_request(data)

        job_id = job_service.add_job(job)

        return jsonify({
            "message": "Job added successfully",
            "job_id": job_id,
            "job_code": job.job_code
        }), 201

    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# GET ALL JOBS
@app.route("/api/jobs", methods=["GET"])
def get_jobs():
    try:
        jobs = job_service.get_all_jobs()

        return jsonify([
            job_to_dict(job)
            for job in jobs
        ]), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# GET OPEN JOBS
@app.route("/api/jobs/open", methods=["GET"])
def get_open_jobs():
    try:
        jobs = job_service.get_open_jobs()

        return jsonify([
            job_to_dict(job)
            for job in jobs
        ]), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# GET ONE JOB
@app.route("/api/jobs/<int:job_id>", methods=["GET"])
def get_job(job_id):
    try:
        job = job_service.get_job(job_id)
        return jsonify(job_to_dict(job)), 200

    except ValueError as e:
        return jsonify({"error": str(e)}), 404

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# UPDATE JOB
@app.route("/api/jobs/<int:job_id>", methods=["PUT"])
def update_job(job_id):
    try:
        data = request.get_json(silent=True)

        if not data:
            raise ValueError("Please provide job details")

        existing = job_service.get_job(job_id)
        job = job_from_request(data, existing)
        job.job_id = job_id

        job_service.update_job(job)

        return jsonify({
            "message": "Job updated successfully",
            "job_id": job_id
        }), 200

    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# CLOSE JOB
@app.route("/api/jobs/<int:job_id>/close", methods=["PATCH"])
def close_job(job_id):
    try:
        job_service.close_job(job_id)

        return jsonify({
            "message": "Job closed successfully",
            "job_id": job_id
        }), 200

    except ValueError as e:
        return jsonify({"error": str(e)}), 404

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# =====================================================
# APPLICATION MANAGEMENT
# =====================================================

@app.route("/api/applications", methods=["GET"])
def get_applications():
    try:
        applications = application_dao.find_all()

        return jsonify(applications), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/applications", methods=["POST"])
def apply_for_job():
    try:
        data = request.get_json(silent=True)

        if not data:
            raise ValueError("Please provide application details")

        try:
            candidate_id = int(data.get("candidate_id"))
            job_id = int(data.get("job_id"))
        except (TypeError, ValueError):
            raise ValueError("Valid candidate_id and job_id are required")

        application_id = application_service.apply_for_job(
            candidate_id,
            job_id
        )

        return jsonify({
            "message": "Application submitted successfully",
            "application_id": application_id
        }), 201

    except CandidateNotFoundError as e:
        return jsonify({"error": str(e)}), 404

    except JobNotFoundError as e:
        return jsonify({"error": str(e)}), 404

    except DuplicateApplicationError as e:
        return jsonify({"error": str(e)}), 409

    except CandidateNotEligibleError as e:
        return jsonify({"error": str(e)}), 400

    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# =====================================================
# INTERVIEW MANAGEMENT
# =====================================================

# SCHEDULE INTERVIEW
@app.route("/api/interviews", methods=["POST"])
def schedule_interview():
    try:
        data = request.get_json(silent=True)

        if not data:
            raise ValueError("Please provide interview details")

        interview_id = interview_service.schedule_interview(data)

        return jsonify({
            "message": "Interview scheduled successfully",
            "interview_id": interview_id
        }), 201

    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# GET ALL INTERVIEWS
@app.route("/api/interviews", methods=["GET"])
def get_interviews():
    try:
        interviews = interview_service.get_all_interviews()

        return jsonify(interviews), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# GET INTERVIEW BY ID
@app.route("/api/interviews/<int:interview_id>", methods=["GET"])
def get_interview(interview_id):
    try:
        interview = interview_service.get_interview_by_id(interview_id)

        return jsonify(interview), 200

    except ValueError as e:
        return jsonify({"error": str(e)}), 404

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# =====================================================
# OFFER MANAGEMENT
# =====================================================

# =====================================================
# OFFER MANAGEMENT
# =====================================================

# CREATE OFFER
@app.route("/api/offers", methods=["POST"])
def create_offer():
    try:
        data = request.get_json(silent=True)

        if not data:
            raise ValueError("Please provide offer details")

        try:
            application_id = int(data.get("application_id"))
            offered_package = float(data.get("offered_package_lpa"))
        except (TypeError, ValueError):
            raise ValueError(
                "Valid application ID and package are required"
            )

        offer = Offer(
            application_id=application_id,
            designation=str(data.get("designation") or "").strip(),
            offered_package_lpa=offered_package,
            offer_status=str(
                data.get("offer_status") or "OFFERED"
            ).strip().upper()
        )

        # Validate and parse dates
        offer_date = data.get("offer_date")
        joining_date = data.get("expected_joining_date")

        try:
            offer.offer_date = (
                date.fromisoformat(offer_date)
                if offer_date else date.today()
            )

            offer.expected_joining_date = (
                date.fromisoformat(joining_date)
                if joining_date else None
            )

        except (TypeError, ValueError):
            raise ValueError("Dates must use YYYY-MM-DD format")

        # Additional optional database fields
        offer.remarks = data.get("remarks")

        result = offer_service.create_offer(offer)

        return jsonify(result), 201

    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# GET ALL OFFERS
@app.route("/api/offers", methods=["GET"])
def get_offers():
    try:
        offers = offer_service.get_all_offers()
        return jsonify(offers), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# GET OFFER BY ID
@app.route("/api/offers/<int:offer_id>", methods=["GET"])
def get_offer(offer_id):
    try:
        offer = offer_service.get_offer_by_id(offer_id)
        return jsonify(offer), 200

    except ValueError as e:
        return jsonify({"error": str(e)}), 404

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# UPDATE OFFER STATUS
@app.route("/api/offers/<int:offer_id>/status", methods=["PATCH"])
def update_offer_status(offer_id):
    try:
        data = request.get_json(silent=True)

        if not data or not data.get("offer_status"):
            raise ValueError("Offer status is required.")

        result = offer_service.update_offer_status(
            offer_id,
            str(data.get("offer_status")).strip().upper()
        )

        return jsonify(result), 200

    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# =====================================================
# PLACEMENT MANAGEMENT
# =====================================================

# CREATE PLACEMENT FROM ACCEPTED OFFER
@app.route("/api/placements", methods=["POST"])
def create_placement():
    try:
        data = request.get_json(silent=True)

        if not data:
            raise ValueError("Please provide placement details")

        try:
            offer_id = int(data.get("offer_id"))
        except (TypeError, ValueError):
            raise ValueError("Valid offer ID is required")

        result = placement_service.create_placement(offer_id)

        return jsonify(result), 201

    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# GET ALL PLACEMENTS
@app.route("/api/placements", methods=["GET"])
def get_placements():
    try:
        placements = placement_service.get_all_placements()
        return jsonify(placements), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# GET PLACEMENT BY ID
@app.route("/api/placements/<int:placement_id>", methods=["GET"])
def get_placement(placement_id):
    try:
        placement = placement_service.get_placement_by_id(
            placement_id
        )

        return jsonify(placement), 200

    except ValueError as e:
        return jsonify({"error": str(e)}), 404

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# =====================================================
# DASHBOARD STATISTICS
# =====================================================

@app.route("/api/dashboard", methods=["GET"])
def dashboard():
    con = None
    cursor = None

    try:
        con = get_connection()
        cursor = con.cursor(dictionary=True)

        cursor.execute(
            "SELECT COUNT(*) AS total FROM candidates"
        )
        total_candidates = cursor.fetchone()["total"]

        cursor.execute(
            "SELECT COUNT(*) AS total FROM companies"
        )
        total_companies = cursor.fetchone()["total"]

        cursor.execute("""
            SELECT COUNT(*) AS total
            FROM jobs
            WHERE status = 'OPEN'
        """)
        active_jobs = cursor.fetchone()["total"]

        cursor.execute("""
            SELECT COUNT(DISTINCT candidate_id) AS total
            FROM placements
        """)
        placed_students = cursor.fetchone()["total"]

        return jsonify({
            "total_candidates": total_candidates,
            "total_companies": total_companies,
            "active_jobs": active_jobs,
            "placed_students": placed_students
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if cursor:
            cursor.close()

        if con:
            con.close()


# =====================================================
# RUN APPLICATION
# =====================================================

if __name__ == "__main__":
    app.run(debug=True, port=5000)
