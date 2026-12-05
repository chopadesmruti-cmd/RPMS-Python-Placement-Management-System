
const API_BASE = "http://127.0.0.1:5000/api";

// Load dashboard statistics
async function loadReportStatistics() {
    try {
        const response = await fetch(`${API_BASE}/dashboard`);

        if (!response.ok) {
            throw new Error("Unable to load statistics");
        }

        const data = await response.json();

        document.getElementById("totalCandidates").textContent =
            data.total_candidates ?? 0;

        document.getElementById("totalCompanies").textContent =
            data.total_companies ?? 0;

        document.getElementById("activeJobs").textContent =
            data.active_jobs ?? 0;

        document.getElementById("placedStudents").textContent =
            data.placed_students ?? 0;

    } catch (error) {
        console.error("Statistics error:", error);
    }
}

// Load placement report
async function loadPlacementReport() {
    const tbody = document.getElementById("reportTableBody");

    try {
        const response = await fetch(`${API_BASE}/placements`);

        if (!response.ok) {
            throw new Error("Unable to load placements");
        }

        const placements = await response.json();

        tbody.innerHTML = "";

        if (!placements.length) {
            tbody.innerHTML = `
                <tr>
                    <td colspan="7">No placement records found.</td>
                </tr>
            `;
            return;
        }

        placements.forEach(p => {
            const row = document.createElement("tr");

            row.innerHTML = `
                <td>${p.placement_id}</td>
                <td>${escapeHTML(p.candidate_name)}</td>
                <td>${escapeHTML(p.company_name)}</td>
                <td>${escapeHTML(p.job_title)}</td>
                <td>${Number(p.final_package_lpa).toFixed(2)}</td>
                <td>${formatDate(p.expected_joining_date)}</td>
                <td>${escapeHTML(p.joining_status)}</td>
            `;

            tbody.appendChild(row);
        });

        loadCompanyReport(placements);

    } catch (error) {
        console.error("Placement report error:", error);

        tbody.innerHTML = `
            <tr>
                <td colspan="7">Failed to load placement report.</td>
            </tr>
        `;
    }
}

// Company-wise placement report
function loadCompanyReport(placements) {
    const tbody = document.getElementById("companyReportBody");

    const companies = {};

    placements.forEach(p => {
        const name = p.company_name || "Unknown";

        if (!companies[name]) {
            companies[name] = {
                count: 0,
                totalPackage: 0
            };
        }

        companies[name].count++;
        companies[name].totalPackage +=
            Number(p.final_package_lpa) || 0;
    });

    tbody.innerHTML = "";

    Object.entries(companies).forEach(([name, data]) => {
        const average = data.totalPackage / data.count;

        const row = document.createElement("tr");

        row.innerHTML = `
            <td>${escapeHTML(name)}</td>
            <td>${data.count}</td>
            <td>${average.toFixed(2)}</td>
        `;

        tbody.appendChild(row);
    });

    if (Object.keys(companies).length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="3">No company placement data available.</td>
            </tr>
        `;
    }
}

// Date formatting
function formatDate(value) {
    if (!value) return "N/A";

    const d = new Date(value);

    if (isNaN(d.getTime())) return "N/A";

    return d.toLocaleDateString("en-IN", {
        day: "2-digit",
        month: "short",
        year: "numeric",
        timeZone: "UTC"
    });
}

// Escape HTML
function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[char]);
}

// Load all reports
document.addEventListener("DOMContentLoaded", () => {
    loadReportStatistics();
    loadPlacementReport();
});
