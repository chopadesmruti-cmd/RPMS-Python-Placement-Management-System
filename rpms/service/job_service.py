
class JobService:

    def __init__(self, job_dao):
        self.job_dao = job_dao

    def validate_job(self, job):

        if not job.company_id or job.company_id <= 0:
            raise ValueError("Please select a valid company")

        if not job.job_title.strip():
            raise ValueError("Job title is required")

        if not job.location.strip():
            raise ValueError("Job location is required")

        if job.openings <= 0:
            raise ValueError("Number of openings must be greater than zero")

        if job.min_package_lpa < 0 or job.max_package_lpa < 0:
            raise ValueError("Package cannot be negative")

        if job.max_package_lpa < job.min_package_lpa:
            raise ValueError("Maximum package cannot be less than minimum package")

        if not 0 <= job.min_percentage <= 100:
            raise ValueError("Minimum percentage must be between 0 and 100")

        if job.max_backlogs < 0:
            raise ValueError("Backlogs cannot be negative")

        if job.experience_min_years < 0:
            raise ValueError("Experience cannot be negative")

        if job.status not in ["OPEN", "CLOSED"]:
            raise ValueError("Invalid job status")

    def add_job(self, job):
        self.validate_job(job)
        return self.job_dao.save(job)

    def get_all_jobs(self):
        return self.job_dao.find_all()

    def get_open_jobs(self):
        return self.job_dao.find_open_jobs()

    def get_job(self, job_id):
        job = self.job_dao.find_by_id(job_id)

        if not job:
            raise ValueError("Job not found")

        return job

    def update_job(self, job):
        self.validate_job(job)

        existing_job = self.job_dao.find_by_id(job.job_id)

        if not existing_job:
            raise ValueError("Job not found")

        return self.job_dao.update(job)

    def close_job(self, job_id):
        existing_job = self.job_dao.find_by_id(job_id)

        if not existing_job:
            raise ValueError("Job not found")

        if existing_job.status == "CLOSED":
            raise ValueError("Job is already closed")

        return self.job_dao.close_job(job_id)
