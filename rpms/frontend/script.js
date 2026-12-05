
// Flask Backend URL
const API_URL = "http://127.0.0.1:5000";

// Load dashboard data when page opens
document.addEventListener("DOMContentLoaded", () => {
    loadCandidates();
    loadDashboardCounts();
});


// 1. Check Backend Connection
async function checkBackend() {
    try {
        const response = await fetch(`${API_URL}/api/health`);

        if (!response.ok) {
            throw new Error("Backend connection failed");
        }

        const data = await response.json();

        document.getElementById("apiStatus").textContent =
            "Backend Connected Successfully";

        return true;

    } catch (error) {
        document.getElementById("apiStatus").textContent =
            "Backend Not Connected. Please start Flask server.";

        console.error("Backend Error:", error);
        return false;
    }
}


// 2. Load Candidates from MySQL
async function loadCandidates() {

    const connected = await checkBackend();

    if (!connected) return;

    const table = document.getElementById("candidateTable");

    try {
        const response = await fetch(`${API_URL}/api/candidates`);

        if (!response.ok) {
            throw new Error("Unable to load candidates");
        }

        const candidates = await response.json();

        document.getElementById("candidateCount").textContent =
            candidates.length;

        if (candidates.length === 0) {
            table.innerHTML = `
                <tr>
                    <td colspan="5">No candidate records found.</td>
                </tr>
            `;
            return;
        }

        table.innerHTML = "";

        candidates.forEach(candidate => {

            const row = document.createElement("tr");

            const values = [
                candidate.candidate_id,
                candidate.full_name,
                candidate.email,
                candidate.primary_technology,
                candidate.profile_status
            ];

            values.forEach(value => {
                const cell = document.createElement("td");
                cell.textContent = value ?? "-";
                row.appendChild(cell);
            });

            table.appendChild(row);
        });

    } catch (error) {
        console.error("Candidate Error:", error);

        table.innerHTML = `
            <tr>
                <td colspan="5">Error loading candidate records.</td>
            </tr>
        `;
    }
}


// 3. Load Dashboard Counts
async function loadDashboardCounts() {

    try {
        const response = await fetch(`${API_URL}/api/dashboard`);

        if (!response.ok) {
            throw new Error("Dashboard API not available");
        }

        const data = await response.json();

        document.getElementById("candidateCount").textContent =
            data.total_candidates ?? 0;

        document.getElementById("companyCount").textContent =
            data.total_companies ?? 0;

        document.getElementById("jobCount").textContent =
            data.active_jobs ?? 0;

        document.getElementById("placedCount").textContent =
            data.placed_students ?? 0;

    } catch (error) {
        console.log("Dashboard count API is not ready yet.");
    }
}
