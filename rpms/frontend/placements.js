
const API_URL = "http://127.0.0.1:5000/api/placements";

// Load all placements
async function loadPlacements() {
    const tableBody = document.getElementById("placementsTableBody");

    try {
        const response = await fetch(API_URL);

        if (!response.ok) {
            throw new Error("Unable to fetch placements");
        }

        const placements = await response.json();

        tableBody.innerHTML = "";

        if (!Array.isArray(placements) || placements.length === 0) {
            tableBody.innerHTML = `
                <tr>
                    <td colspan="8" style="text-align:center;">
                        No placement records found.
                    </td>
                </tr>
            `;
            return;
        }

        placements.forEach(placement => {
            const row = document.createElement("tr");

            row.innerHTML = `
                <td>${placement.placement_id ?? "N/A"}</td>
                <td>${escapeHTML(placement.candidate_name ?? "N/A")}</td>
                <td>${escapeHTML(placement.company_name ?? "N/A")}</td>
                <td>${escapeHTML(placement.job_title ?? placement.designation ?? "N/A")}</td>
                <td>${Number(placement.final_package_lpa).toFixed(2)} LPA</td>
                <td>${formatDate(placement.offer_date)}</td>
                <td>${formatDate(placement.expected_joining_date)}</td>
                <td>
                    <span class="status-badge">
                        ${escapeHTML(placement.joining_status ?? "PENDING")}
                    </span>
                </td>
            `;

            tableBody.appendChild(row);
        });

    } catch (error) {
        console.error("Placement loading error:", error);

        tableBody.innerHTML = `
            <tr>
                <td colspan="8" style="text-align:center; color:red;">
                    Failed to load placements. Please check backend connection.
                </td>
            </tr>
        `;
    }
}

// Format date
function formatDate(dateValue) {
    if (!dateValue) {
        return "N/A";
    }

    const date = new Date(dateValue);

    if (isNaN(date.getTime())) {
        return "N/A";
    }

    return date.toLocaleDateString("en-IN", {
        day: "2-digit",
        month: "short",
        year: "numeric",
        timeZone: "UTC"
    });
}

// Escape HTML to prevent unsafe content in table
function escapeHTML(value) {
    return String(value).replace(/[&<>"']/g, character => {
        const entities = {
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#39;"
        };

        return entities[character];
    });
}

// Load placements when page opens
document.addEventListener("DOMContentLoaded", loadPlacements);
