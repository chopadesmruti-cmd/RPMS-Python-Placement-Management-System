
class CompanyService:

    def __init__(self, company_dao):
        self.company_dao = company_dao

    # ADD COMPANY
    def add_company(self, company):

        if not company.company_name.strip():
            raise ValueError("Company name is required")

        if not company.company_code.strip():
            raise ValueError("Company code is required")

        if company.status not in ["ACTIVE", "INACTIVE"]:
            raise ValueError("Invalid company status")

        return self.company_dao.save(company)

    # GET ALL COMPANIES
    def get_all_companies(self):
        return self.company_dao.find_all()

    # GET ONE COMPANY
    def get_company(self, company_id):

        company = self.company_dao.find_by_id(company_id)

        if not company:
            raise ValueError("Company not found")

        return company

    # UPDATE COMPANY
    def update_company(self, company):

        if not company.company_name.strip():
            raise ValueError("Company name is required")

        if not company.company_code.strip():
            raise ValueError("Company code is required")

        if company.status not in ["ACTIVE", "INACTIVE"]:
            raise ValueError("Invalid company status")

        existing_company = self.company_dao.find_by_id(
            company.company_id
        )

        if not existing_company:
            raise ValueError("Company not found")

        return self.company_dao.update(company)

    # DEACTIVATE COMPANY
    def deactivate_company(self, company_id):

        existing_company = self.company_dao.find_by_id(company_id)

        if not existing_company:
            raise ValueError("Company not found")

        if existing_company["status"] == "INACTIVE":
            raise ValueError("Company is already inactive")

        return self.company_dao.deactivate(company_id)

    # SEARCH COMPANY
    def search_companies(self, keyword):
        return self.company_dao.search(keyword.strip())
