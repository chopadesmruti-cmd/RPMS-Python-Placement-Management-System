
from rpms.dao.candidate_dao import CandidateDAO
from rpms.dao.job_dao import JobDAO
from rpms.dao.application_dao import ApplicationDAO

from rpms.model.candidate import Candidate

from rpms.service.candidate_service import CandidateService
from rpms.service.eligibility_service import EligibilityService
from rpms.service.application_service import ApplicationService
from rpms.service.report_service import ReportService
from rpms.service.activity_log_service import ActivityLogService


def print_menu():
    print("\n==================================")
    print("RECRUITMENT & PLACEMENT SYSTEM")
    print("==================================")
    print("1. Show All Candidates")
    print("2. Register a Candidate")
    print("3. Browse Open Job Vacancies")
    print("4. Submit a Job Application")
    print("5. Technology-wise Candidate Report")
    print("6. Close Application")


def main():
    candidate_dao = CandidateDAO()
    job_dao = JobDAO()
    application_dao = ApplicationDAO()

    candidate_service = CandidateService(candidate_dao)
    eligibility_service = EligibilityService()
    application_service = ApplicationService(
        candidate_dao,
        job_dao,
        application_dao,
        eligibility_service
    )

    report_service = ReportService()
    log_service = ActivityLogService()

    while True:
        print_menu()

        try:
            choice = int(input("Enter Menu Option: "))

            if choice == 1:
                for c in candidate_service.get_all_candidates():
                    print(c)

            elif choice == 2:
                candidate = Candidate(
                    full_name=input("Enter Candidate Full Name: "),
                    email=input("Email: "),
                    mobile=input("Mobile: "),
                    qualification=input("Qualification: "),
                    passing_year=int(input("Enter Graduation Year: ")),
                    percentage=float(input("Percentage: ")),
                    backlog_count=int(input("Enter Active Backlogs: ")),
                    primary_technology=input("Primary Technology: ")
                )

                candidate_id = candidate_service.add_candidate(candidate)
                print(f"Candidate created. ID = {candidate_id}")
                log_service.log(
                    f"Candidate created: {candidate.candidate_code}"
                )

            elif choice == 3:
                for job in job_dao.find_open_jobs():
                    print(job)

            elif choice == 4:
                candidate_id = int(input("Candidate ID: "))
                job_id = int(input("Job ID: "))
                application_id = application_service.apply_for_job(
                    candidate_id, job_id
                )
                print(f"Application created. ID = {application_id}")
                log_service.log(
                    f"Application created: candidate={candidate_id}, job={job_id}"
                )

            elif choice == 5:
                for technology, total in report_service.candidate_count_by_technology():
                    print(f"{technology}: {total}")

            elif choice == 6:
                print("Application closed.")
                break

            else:
                print("Invalid choice.")

        except Exception as exc:
            print("ERROR:", exc)


if __name__ == "__main__":
    main()
