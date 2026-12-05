
const JOB_API = "http://127.0.0.1:5000/api/jobs";
const COMPANY_API = "http://127.0.0.1:5000/api/companies";

const jobForm = document.getElementById("jobForm");
const jobTableBody = document.getElementById("jobTableBody");
const jobApiStatus = document.getElementById("jobApiStatus");
const jobSearchInput = document.getElementById("jobSearchInput");

let allJobs = [];
let allCompanies = [];


// ======================================
// LOAD COMPANIES INTO DROPDOWN
// ======================================

async function loadCompanyOptions() {
    const response = await fetch(COMPANY_API);

    if (!response.ok) {
        throw new Error("Unable to load companies");
    }

    allCompanies = await response.json();

    const companySelect = document.getElementById("company_id");
    companySelect.innerHTML = '<option value="">Select Company</option>';

    const activeCompanies = allCompanies.filter(
        company => company.status === "ACTIVE"
    );

    activeCompanies.forEach(company => {
        const option = document.createElement("option");
        option.value = company.company_id;
        option.textContent = company.company_name;
        companySelect.appendChild(option);
    });
}


// ======================================
// LOAD ALL JOBS
// ======================================

async function loadJobs() {
    try {
        jobApiStatus.textContent = "Loading jobs...";

        const response = await fetch(JOB_API);

        if (!response.ok) {
            const result = await response.json();
            throw new Error(result.error || "Unable to load jobs");
        }

        allJobs = await response.json();

        displayJobs(allJobs);

        jobApiStatus.textContent = `Total Jobs: ${allJobs.length}`;

    } catch (error) {
        jobApiStatus.textContent = "Error: " + error.message;

        jobTableBody.innerHTML = `
            <tr>
                <td colspan="11">Unable to load jobs.</td>
            </tr>
        `;
    }
}


// ======================================
// DISPLAY JOBS
// ======================================

function displayJobs(jobs) {
    jobTableBody.innerHTML = "";

    if (jobs.length === 0) {
        jobTableBody.innerHTML = `
            <tr>
                <td colspan="11">No jobs found.</td>
            </tr>
        `;
        return;
    }

    jobs.forEach(job => {
        const row = document.createElement("tr");

        const company = allCompanies.find(
            item => Number(item.company_id) === Number(job.company_id)
        );

        const values = [
            job.job_id,
            job.job_code,
            company ? company.company_name : `Company ID: ${job.company_id}`,
            job.job_title,
            job.location,
            job.openings,
            `${job.min_package_lpa ?? 0} - ${job.max_package_lpa ?? 0}`,
            `${job.min_percentage ?? 0}%`,
            job.application_deadline || "-"
        ];

        values.forEach(value => {
            const cell = document.createElement("td");
            cell.textContent = value ?? "-";
            row.appendChild(cell);
        });

        const statusCell = document.createElement("td");
        statusCell.textContent = job.status;
        statusCell.className =
            job.status === "OPEN" ? "status-active" : "status-inactive";

        row.appendChild(statusCell);

        const actionCell = document.createElement("td");

        const editButton = document.createElement("button");
        editButton.textContent = "Edit";
        editButton.className = "company-edit-btn";
        editButton.addEventListener("click", () => {
            editJob(job.job_id);
        });

        actionCell.appendChild(editButton);

        if (job.status === "OPEN") {
            const closeButton = document.createElement("button");
            closeButton.textContent = "Close";
            closeButton.className = "company-delete-btn";

            closeButton.addEventListener("click", () => {
                closeJob(job.job_id);
            });

            actionCell.appendChild(closeButton);
        }

        row.appendChild(actionCell);
        jobTableBody.appendChild(row);
    });
}


// ======================================
// GET FORM DATA
// ======================================

function getJobFormData() {
    return {
        company_id: Number(document.getElementById("company_id").value),
        job_title: document.getElementById("job_title").value.trim(),
        employment_type: document.getElementById("employment_type").value,
        location: document.getElementById("location").value.trim(),
        openings: Number(document.getElementById("openings").value),
        min_package_lpa: Number(document.getElementById("min_package_lpa").value || 0),
        max_package_lpa: Number(document.getElementById("max_package_lpa").value || 0),
        min_percentage: Number(document.getElementById("min_percentage").value || 0),
        min_passing_year: document.getElementById("min_passing_year").value || null,
        max_passing_year: document.getElementById("max_passing_year").value || null,
        max_backlogs: Number(document.getElementById("max_backlogs").value || 0),
        experience_min_years: Number(document.getElementById("experience_min_years").value || 0),
        qualification_rule: document.getElementById("qualification_rule").value.trim(),
        application_deadline: document.getElementById("application_deadline").value,
        status: document.getElementById("status").value
    };
}


// ======================================
// ADD OR UPDATE JOB
// ======================================

jobForm.addEventListener("submit", async function(event) {
    event.preventDefault();

    const jobId = document.getElementById("job_id").value;
    const jobData = getJobFormData();

    if (!jobData.company_id || !jobData.job_title || !jobData.location) {
        alert("Please fill all required fields");
        return;
    }

    if (jobData.max_package_lpa < jobData.min_package_lpa) {
        alert("Maximum package cannot be less than minimum package");
        return;
    }

    if (jobData.min_percentage < 0 || jobData.min_percentage > 100) {
        alert("Minimum percentage must be between 0 and 100");
        return;
    }

    if (!jobData.application_deadline) {
        alert("Please select application deadline");
        return;
    }

    const url = jobId ? `${JOB_API}/${jobId}` : JOB_API;
    const method = jobId ? "PUT" : "POST";

    try {
        const response = await fetch(url, {
            method: method,
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(jobData)
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Job operation failed");
        }

        alert(result.message);

        resetJobForm();
        await loadJobs();

    } catch (error) {
        alert("Error: " + error.message);
    }
});


// ======================================
// EDIT JOB
// ======================================

function editJob(jobId) {
    const job = allJobs.find(
        item => Number(item.job_id) === Number(jobId)
    );

    if (!job) {
        alert("Job not found");
        return;
    }

    document.getElementById("job_id").value = job.job_id;
    document.getElementById("company_id").value = job.company_id;
    document.getElementById("job_title").value = job.job_title || "";
    document.getElementById("employment_type").value = job.employment_type || "FULL_TIME";
    document.getElementById("location").value = job.location || "";
    document.getElementById("openings").value = job.openings ?? 1;
    document.getElementById("min_package_lpa").value = job.min_package_lpa ?? 0;
    document.getElementById("max_package_lpa").value = job.max_package_lpa ?? 0;
    document.getElementById("min_percentage").value = job.min_percentage ?? 0;
    document.getElementById("min_passing_year").value = job.min_passing_year ?? "";
    document.getElementById("max_passing_year").value = job.max_passing_year ?? "";
    document.getElementById("max_backlogs").value = job.max_backlogs ?? 0;
    document.getElementById("experience_min_years").value = job.experience_min_years ?? 0;
    document.getElementById("qualification_rule").value = job.qualification_rule || "";
    document.getElementById("application_deadline").value = job.application_deadline || "";
    document.getElementById("status").value = job.status || "OPEN";

    document.getElementById("jobFormTitle").textContent = "Update Job";
    document.getElementById("jobSubmitBtn").textContent = "Update Job";

    jobForm.scrollIntoView({ behavior: "smooth" });
}


// ======================================
// CLOSE JOB
// ======================================

async function closeJob(jobId) {
    const confirmed = confirm("Are you sure you want to close this job?");

    if (!confirmed) {
        return;
    }

    try {
        const response = await fetch(`${JOB_API}/${jobId}/close`, {
            method: "PATCH"
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Unable to close job");
        }

        alert(result.message);
        await loadJobs();

    } catch (error) {
        alert("Error: " + error.message);
    }
}


// ======================================
// SEARCH JOBS
// ======================================

jobSearchInput.addEventListener("input", function() {
    const keyword = this.value.toLowerCase().trim();

    const filteredJobs = allJobs.filter(job => {
        const company = allCompanies.find(
            item => Number(item.company_id) === Number(job.company_id)
        );

        return (
            (job.job_code || "").toLowerCase().includes(keyword) ||
            (job.job_title || "").toLowerCase().includes(keyword) ||
            (job.location || "").toLowerCase().includes(keyword) ||
            (job.employment_type || "").toLowerCase().includes(keyword) ||
            (company?.company_name || "").toLowerCase().includes(keyword)
        );
    });

    displayJobs(filteredJobs);
});


// ======================================
// RESET FORM
// ======================================

function resetJobForm() {
    jobForm.reset();

    document.getElementById("job_id").value = "";
    document.getElementById("openings").value = 1;
    document.getElementById("min_package_lpa").value = 0;
    document.getElementById("max_package_lpa").value = 0;
    document.getElementById("min_percentage").value = 0;
    document.getElementById("max_backlogs").value = 0;
    document.getElementById("experience_min_years").value = 0;
    document.getElementById("status").value = "OPEN";

    document.getElementById("jobFormTitle").textContent = "Add New Job";
    document.getElementById("jobSubmitBtn").textContent = "Add Job";
}

document.getElementById("jobResetBtn").addEventListener(
    "click",
    resetJobForm
);


// ======================================
// INITIAL LOAD
// ======================================

async function initializeJobsPage() {
    try {
        await loadCompanyOptions();
        await loadJobs();
    } catch (error) {
        jobApiStatus.textContent = "Error: " + error.message;
        jobTableBody.innerHTML = `
            <tr>
                <td colspan="11">Unable to initialize Jobs page.</td>
            </tr>
        `;
    }
}

initializeJobsPage();
