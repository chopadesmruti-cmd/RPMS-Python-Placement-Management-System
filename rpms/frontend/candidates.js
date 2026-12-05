
const API_URL = "http://127.0.0.1:5000/api/candidates";

let allCandidates = [];
let editingCandidateId = null;

document.addEventListener("DOMContentLoaded", () => {

    const candidateForm = document.getElementById("candidateForm");
    const formSection = document.getElementById("candidateFormSection");

    loadCandidates();

    // OPEN ADD FORM
    document.getElementById("addCandidateBtn").addEventListener("click", () => {
        resetForm();
        formSection.style.display = "block";
        document.getElementById("formTitle").textContent = "Add New Candidate";
        document.getElementById("saveBtn").textContent = "Save Candidate";
        formSection.scrollIntoView({ behavior: "smooth" });
    });

    // CANCEL FORM
    document.getElementById("cancelCandidateBtn").addEventListener("click", () => {
        resetForm();
        formSection.style.display = "none";
    });

    // REFRESH
    document.getElementById("refreshBtn").addEventListener("click", () => {
        loadCandidates();
    });

    // SEARCH
    document.getElementById("searchInput").addEventListener("input", (event) => {
        searchCandidates(event.target.value);
    });

    // ADD OR UPDATE
    candidateForm.addEventListener("submit", async (event) => {
        event.preventDefault();
        await saveCandidate();
    });

    // EDIT OR DELETE BUTTONS
    document.getElementById("candidateTableBody").addEventListener("click", (event) => {

        const editButton = event.target.closest(".edit-btn");
        const deleteButton = event.target.closest(".delete-btn");

        if (editButton) {
            const id = Number(editButton.dataset.id);
            editCandidate(id);
        }

        if (deleteButton) {
            const id = Number(deleteButton.dataset.id);
            deleteCandidate(id);
        }
    });
});


// -----------------------------------------
// LOAD ALL CANDIDATES
// -----------------------------------------
async function loadCandidates() {

    const tableBody = document.getElementById("candidateTableBody");

    tableBody.innerHTML = `
        <tr><td colspan="9">Loading candidates...</td></tr>
    `;

    try {
        const response = await fetch(API_URL);

        if (!response.ok) {
            throw new Error("Unable to load candidates");
        }

        allCandidates = await response.json();

        displayCandidates(allCandidates);

    } catch (error) {
        console.error(error);

        tableBody.innerHTML = `
            <tr>
                <td colspan="9">Unable to connect to backend.</td>
            </tr>
        `;

        document.getElementById("candidateCount").textContent =
            "Could not load candidates";
    }
}


// -----------------------------------------
// DISPLAY CANDIDATES
// -----------------------------------------
function displayCandidates(candidates) {

    const tableBody = document.getElementById("candidateTableBody");

    document.getElementById("candidateCount").textContent =
        `Total Candidates: ${candidates.length}`;

    if (candidates.length === 0) {
        tableBody.innerHTML = `
            <tr>
                <td colspan="9">No candidates found.</td>
            </tr>
        `;
        return;
    }

    tableBody.innerHTML = candidates.map(candidate => `
        <tr>
            <td>${escapeHTML(candidate.candidate_id)}</td>
            <td>${escapeHTML(candidate.candidate_code)}</td>
            <td>${escapeHTML(candidate.full_name)}</td>
            <td>${escapeHTML(candidate.email)}</td>
            <td>${escapeHTML(candidate.mobile)}</td>
            <td>${escapeHTML(candidate.qualification)}</td>
            <td>${escapeHTML(candidate.primary_technology)}</td>
            <td>${escapeHTML(candidate.profile_status)}</td>
            <td>
                <button
                    type="button"
                    class="edit edit-btn"
                    data-id="${Number(candidate.candidate_id)}">
                    Edit
                </button>

                <button
                    type="button"
                    class="delete delete-btn"
                    data-id="${Number(candidate.candidate_id)}">
                    Delete
                </button>
            </td>
        </tr>
    `).join("");
}


// -----------------------------------------
// SEARCH CANDIDATES
// -----------------------------------------
function searchCandidates(searchText) {

    const search = searchText.toLowerCase().trim();

    const filteredCandidates = allCandidates.filter(candidate => {

        return [
            candidate.candidate_code,
            candidate.full_name,
            candidate.email,
            candidate.mobile,
            candidate.qualification,
            candidate.primary_technology
        ].some(value =>
            String(value ?? "").toLowerCase().includes(search)
        );
    });

    displayCandidates(filteredCandidates);
}


// -----------------------------------------
// GET FORM DATA
// -----------------------------------------
function getFormData() {

    return {
        full_name: document.getElementById("full_name").value.trim(),
        email: document.getElementById("email").value.trim(),
        mobile: document.getElementById("mobile").value.trim(),
        qualification: document.getElementById("qualification").value.trim(),
        passing_year: Number(document.getElementById("passing_year").value),
        percentage: Number(document.getElementById("percentage").value),
        backlog_count: Number(document.getElementById("backlog_count").value),
        primary_technology: document.getElementById("primary_technology").value.trim()
    };
}


// -----------------------------------------
// ADD OR UPDATE CANDIDATE
// -----------------------------------------
async function saveCandidate() {

    const message = document.getElementById("formMessage");
    const saveButton = document.getElementById("saveBtn");

    const candidateData = getFormData();

    const isEditing = editingCandidateId !== null;

    const url = isEditing
        ? `${API_URL}/${editingCandidateId}`
        : API_URL;

    const method = isEditing ? "PUT" : "POST";

    saveButton.disabled = true;
    message.textContent = "Please wait...";
    message.style.color = "#2459c4";

    try {

        const response = await fetch(url, {
            method: method,
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(candidateData)
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Operation failed");
        }

        alert(result.message);

        resetForm();

        document.getElementById("candidateFormSection").style.display = "none";

        await loadCandidates();

    } catch (error) {

        console.error(error);

        message.textContent = error.message;
        message.style.color = "red";

    } finally {
        saveButton.disabled = false;
    }
}


// -----------------------------------------
// EDIT CANDIDATE
// -----------------------------------------
function editCandidate(candidateId) {

    const candidate = allCandidates.find(
        item => Number(item.candidate_id) === candidateId
    );

    if (!candidate) {
        alert("Candidate not found");
        return;
    }

    editingCandidateId = candidateId;

    document.getElementById("full_name").value = candidate.full_name;
    document.getElementById("email").value = candidate.email;
    document.getElementById("mobile").value = candidate.mobile;
    document.getElementById("qualification").value = candidate.qualification;
    document.getElementById("passing_year").value = candidate.passing_year;
    document.getElementById("percentage").value = candidate.percentage;
    document.getElementById("backlog_count").value = candidate.backlog_count;
    document.getElementById("primary_technology").value =
        candidate.primary_technology;

    document.getElementById("formTitle").textContent =
        "Edit Candidate Details";

    document.getElementById("saveBtn").textContent =
        "Update Candidate";

    document.getElementById("formMessage").textContent = "";

    const formSection = document.getElementById("candidateFormSection");

    formSection.style.display = "block";
    formSection.scrollIntoView({ behavior: "smooth" });
}


// -----------------------------------------
// DELETE CANDIDATE
// -----------------------------------------
async function deleteCandidate(candidateId) {

    const candidate = allCandidates.find(
        item => Number(item.candidate_id) === candidateId
    );

    if (!candidate) {
        alert("Candidate not found");
        return;
    }

    const confirmed = confirm(
        `Are you sure you want to permanently delete ${candidate.full_name}?`
    );

    if (!confirmed) {
        return;
    }

    try {

        const response = await fetch(`${API_URL}/${candidateId}`, {
            method: "DELETE"
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(
                result.details || result.error || "Unable to delete candidate"
            );
        }

        alert(result.message);

        await loadCandidates();

    } catch (error) {

        console.error(error);
        alert(error.message);
    }
}


// -----------------------------------------
// RESET FORM
// -----------------------------------------
function resetForm() {

    document.getElementById("candidateForm").reset();

    editingCandidateId = null;

    document.getElementById("formTitle").textContent =
        "Add New Candidate";

    document.getElementById("saveBtn").textContent =
        "Save Candidate";

    document.getElementById("formMessage").textContent = "";
}


// -----------------------------------------
// ESCAPE HTML CONTENT
// -----------------------------------------
function escapeHTML(value) {

    return String(value ?? "").replace(/[&<>"']/g, character => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    })[character]);
}
