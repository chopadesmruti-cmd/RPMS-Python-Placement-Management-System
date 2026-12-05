
const API_URL = "http://127.0.0.1:5000/api";

// Load applications into dropdown
async function loadApplications() {
    const dropdown = document.getElementById("application_id");

    try {
        const response = await fetch(`${API_URL}/applications`);
        const applications = await response.json();

        dropdown.innerHTML = '<option value="">Select Application</option>';

        applications.forEach(app => {
            const option = document.createElement("option");
            option.value = app.application_id;

            const candidate = app.full_name || app.candidate_name || "Candidate";
            option.textContent =
                `${app.application_code} - ${candidate} - ${app.job_title}`;

            dropdown.appendChild(option);
        });

    } catch (error) {
        console.error("Error loading applications:", error);
    }
}

// Load and display all offers
async function loadOffers() {
    const tableBody = document.getElementById("offersTableBody");

    try {
        const response = await fetch(`${API_URL}/offers`);

        if (!response.ok) {
            throw new Error("Unable to load offers");
        }

        const offers = await response.json();

        tableBody.innerHTML = "";

        let accepted = 0;
        let rejected = 0;

        if (offers.length === 0) {
            tableBody.innerHTML =
                '<tr><td colspan="9">No offers found</td></tr>';
        }

        offers.forEach(offer => {
            if (offer.offer_status === "ACCEPTED") accepted++;
            if (offer.offer_status === "REJECTED") rejected++;

            const row = document.createElement("tr");

            const values = [
                offer.offer_id,
                offer.offer_code,
                offer.candidate_name || "N/A",
                offer.company_name || "N/A",
                offer.designation,
                offer.offered_package_lpa,
                formatDate(offer.offer_date),
                formatDate(offer.expected_joining_date),
                offer.offer_status
            ];

            values.forEach(value => {
                const cell = document.createElement("td");
                cell.textContent = value ?? "-";
                row.appendChild(cell);
            });

            tableBody.appendChild(row);
        });

        document.getElementById("totalOffers").textContent = offers.length;
        document.getElementById("acceptedOffers").textContent = accepted;
        document.getElementById("rejectedOffers").textContent = rejected;

    } catch (error) {
        console.error("Error loading offers:", error);
        tableBody.innerHTML =
            '<tr><td colspan="9">Error loading offers</td></tr>';
    }
}

// Format date
function formatDate(dateValue) {
    if (!dateValue) return "-";

    return new Date(dateValue).toLocaleDateString("en-IN");
}

// Create new offer
document.getElementById("offerForm").addEventListener("submit", async function(event) {
    event.preventDefault();

    const message = document.getElementById("offerMessage");

    const offerData = {
        application_id: Number(document.getElementById("application_id").value),
        designation: document.getElementById("designation").value.trim(),
        offered_package_lpa: Number(document.getElementById("offered_package_lpa").value),
        offer_date: document.getElementById("offer_date").value,
        expected_joining_date: document.getElementById("expected_joining_date").value || null,
        offer_status: document.getElementById("offer_status").value,
        remarks: document.getElementById("remarks").value.trim()
    };

    try {
        const response = await fetch(`${API_URL}/offers`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(offerData)
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Failed to create offer");
        }

        message.textContent =
            `Offer created successfully! Offer Code: ${result.offer_code}`;

        message.style.color = "green";

        document.getElementById("offerForm").reset();

        await loadOffers();
        await loadApplications();

    } catch (error) {
        message.textContent = error.message;
        message.style.color = "red";
    }
});

// Initial page loading
loadApplications();
loadOffers();
