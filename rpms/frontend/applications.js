
const API_URL = "http://127.0.0.1:5000/api/applications";

document.addEventListener("DOMContentLoaded", loadApplications);

async function loadApplications() {
    const tableBody = document.getElementById("applicationsTableBody");

    try {
        const response = await fetch(API_URL);

        if (!response.ok) {
            throw new Error("Failed to fetch applications");
        }

        const applications = await response.json();

        tableBody.innerHTML = "";

        if (applications.length === 0) {
            tableBody.innerHTML = `
                <tr>
                    <td colspan="8">No applications found.</td>
                </tr>
            `;
            return;
        }

        applications.forEach(app => {
            const row = document.createElement("tr");

            const values = [
                app.application_id,
                app.application_code,
                app.full_name,
                app.company_name || "N/A",
                app.job_title,
                app.eligibility_status,
                app.application_status,
                new Date(app.applied_at).toLocaleString()
            ];

            values.forEach(value => {
                const cell = document.createElement("td");
                cell.textContent = value ?? "N/A";
                row.appendChild(cell);
            });

            tableBody.appendChild(row);
        });

    } catch (error) {
        console.error("Applications Error:", error);

        tableBody.innerHTML = `
            <tr>
                <td colspan="8">Unable to load applications. Please check the backend.</td>
            </tr>
        `;
    }
}
