
const API_URL = "http://127.0.0.1:5000/api/companies";

const companyForm = document.getElementById("companyForm");
const companyTableBody = document.getElementById("companyTableBody");
const searchInput = document.getElementById("searchInput");
const apiStatus = document.getElementById("apiStatus");

let allCompanies = [];


// ======================================
// LOAD ALL COMPANIES
// ======================================

async function loadCompanies() {
    try {
        apiStatus.textContent = "Loading companies...";

        const response = await fetch(API_URL);

        if (!response.ok) {
            throw new Error("Unable to load companies");
        }

        allCompanies = await response.json();

        displayCompanies(allCompanies);

        apiStatus.textContent =
            `Total Companies: ${allCompanies.length}`;

    } catch (error) {
        apiStatus.textContent = "Error: " + error.message;

        companyTableBody.innerHTML = `
            <tr>
                <td colspan="9">Unable to load companies.</td>
            </tr>
        `;
    }
}


// ======================================
// DISPLAY COMPANIES
// ======================================

function displayCompanies(companies) {

    companyTableBody.innerHTML = "";

    if (companies.length === 0) {
        companyTableBody.innerHTML = `
            <tr>
                <td colspan="9">No companies found.</td>
            </tr>
        `;
        return;
    }

    companies.forEach(company => {

        const row = document.createElement("tr");

        const values = [
            company.company_id,
            company.company_code,
            company.company_name,
            company.industry || "-",
            company.location || "-",
            company.hr_name || "-",
            company.hr_email || "-"
        ];

        values.forEach(value => {
            const cell = document.createElement("td");
            cell.textContent = value;
            row.appendChild(cell);
        });

        const statusCell = document.createElement("td");
        statusCell.textContent = company.status;

        statusCell.className =
            company.status === "ACTIVE"
                ? "status-active"
                : "status-inactive";

        row.appendChild(statusCell);

        const actionCell = document.createElement("td");

        const editButton = document.createElement("button");
        editButton.textContent = "Edit";
        editButton.className = "company-edit-btn";
        editButton.addEventListener("click", () => {
            editCompany(company.company_id);
        });

        actionCell.appendChild(editButton);

        if (company.status === "ACTIVE") {
            const deactivateButton = document.createElement("button");

            deactivateButton.textContent = "Deactivate";
            deactivateButton.className = "company-delete-btn";

            deactivateButton.addEventListener("click", () => {
                deactivateCompany(company.company_id);
            });

            actionCell.appendChild(deactivateButton);
        }

        row.appendChild(actionCell);

        companyTableBody.appendChild(row);
    });
}


// ======================================
// GET FORM DATA
// ======================================

function getCompanyFormData() {

    return {
        company_name:
            document.getElementById("company_name").value.trim(),

        industry:
            document.getElementById("industry").value.trim(),

        website:
            document.getElementById("website").value.trim(),

        location:
            document.getElementById("location").value.trim(),

        company_type:
            document.getElementById("company_type").value,

        hr_name:
            document.getElementById("hr_name").value.trim(),

        hr_email:
            document.getElementById("hr_email").value.trim(),

        hr_mobile:
            document.getElementById("hr_mobile").value.trim()
    };
}


// ======================================
// ADD OR UPDATE COMPANY
// ======================================

companyForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    const companyId =
        document.getElementById("company_id").value;

    const companyData = getCompanyFormData();

    if (!companyData.company_name) {
        alert("Please enter company name");
        return;
    }

    const url = companyId
        ? `${API_URL}/${companyId}`
        : API_URL;

    const method = companyId ? "PUT" : "POST";

    try {

        const response = await fetch(url, {
            method: method,

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(companyData)
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Operation failed");
        }

        alert(result.message);

        resetCompanyForm();

        await loadCompanies();

    } catch (error) {
        alert("Error: " + error.message);
    }
});


// ======================================
// EDIT COMPANY
// ======================================

function editCompany(companyId) {

    const company = allCompanies.find(
        item => item.company_id === companyId
    );

    if (!company) {
        alert("Company not found");
        return;
    }

    document.getElementById("company_id").value =
        company.company_id;

    document.getElementById("company_name").value =
        company.company_name || "";

    document.getElementById("industry").value =
        company.industry || "";

    document.getElementById("website").value =
        company.website || "";

    document.getElementById("location").value =
        company.location || "";

    document.getElementById("company_type").value =
        company.company_type || "";

    document.getElementById("hr_name").value =
        company.hr_name || "";

    document.getElementById("hr_email").value =
        company.hr_email || "";

    document.getElementById("hr_mobile").value =
        company.hr_mobile || "";

    document.getElementById("formTitle").textContent =
        "Update Company";

    document.getElementById("submitBtn").textContent =
        "Update Company";

    document.getElementById("companyForm").scrollIntoView({
        behavior: "smooth"
    });
}


// ======================================
// DEACTIVATE COMPANY
// ======================================

async function deactivateCompany(companyId) {

    const confirmed = confirm(
        "Are you sure you want to deactivate this company?"
    );

    if (!confirmed) {
        return;
    }

    try {

        const response = await fetch(
            `${API_URL}/${companyId}`,
            {
                method: "DELETE"
            }
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Deactivation failed");
        }

        alert(result.message);

        await loadCompanies();

    } catch (error) {
        alert("Error: " + error.message);
    }
}


// ======================================
// SEARCH COMPANIES
// ======================================

searchInput.addEventListener("input", function() {

    const keyword = this.value.toLowerCase().trim();

    const filteredCompanies = allCompanies.filter(company => {

        return (
            (company.company_name || "").toLowerCase().includes(keyword) ||
            (company.company_code || "").toLowerCase().includes(keyword) ||
            (company.industry || "").toLowerCase().includes(keyword) ||
            (company.location || "").toLowerCase().includes(keyword) ||
            (company.hr_name || "").toLowerCase().includes(keyword)
        );

    });

    displayCompanies(filteredCompanies);
});


// ======================================
// RESET FORM
// ======================================

function resetCompanyForm() {

    companyForm.reset();

    document.getElementById("company_id").value = "";

    document.getElementById("formTitle").textContent =
        "Add New Company";

    document.getElementById("submitBtn").textContent =
        "Add Company";
}


document.getElementById("resetBtn").addEventListener(
    "click",
    resetCompanyForm
);


// ======================================
// INITIAL LOAD
// ======================================

loadCompanies();
