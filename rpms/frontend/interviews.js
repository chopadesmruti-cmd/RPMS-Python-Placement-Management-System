
const API_URL = "http://127.0.0.1:5000/api";

const interviewForm = document.getElementById("interviewForm");
const applicationSelect = document.getElementById("application_id");
const interviewsTableBody = document.getElementById("interviewsTableBody");
const interviewMessage = document.getElementById("interviewMessage");
const interviewSearch = document.getElementById("interviewSearch");

// Load applications into dropdown
async function loadApplications() {
    try {
        const response = await fetch(`${API_URL}/applications`);

        if (!response.ok) {
            throw new Error("Unable to load applications");
        }

        const applications = await response.json();

        applicationSelect.innerHTML =
            '<option value="">Select Application</option>';

        applications.forEach(application => {
            const option = document.createElement("option");

            option.value = application.application_id;

            option.textContent =
                `${application.application_code} - ${application.full_name || application.candidate_name || "Candidate"} - ${application.job_title}`;

            applicationSelect.appendChild(option);
        });

    } catch (error) {
        console.error(error);
        applicationSelect.innerHTML =
            '<option value="">Unable to load applications</option>';
    }
}


// Load all interviews
async function loadInterviews() {
    try {
        const response = await fetch(`${API_URL}/interviews`);

        if (!response.ok) {
            throw new Error("Unable to load interviews");
        }

        const interviews = await response.json();

        displayInterviews(interviews);
        updateSummary(interviews);

    } catch (error) {
        console.error(error);

        interviewsTableBody.innerHTML = `
            <tr>
                <td colspan="11">Unable to load interviews. Check backend connection.</td>
            </tr>
        `;
    }
}


// Display interviews in table
function displayInterviews(interviews) {
    if (interviews.length === 0) {
        interviewsTableBody.innerHTML = `
            <tr>
                <td colspan="11">No interviews found.</td>
            </tr>
        `;
        return;
    }

    interviewsTableBody.innerHTML = "";

    interviews.forEach(interview => {
        const row = document.createElement("tr");

        const values = [
            interview.interview_id,
            interview.application_code,
            interview.full_name,
            interview.company_name || "-",
            interview.job_title,
            `${interview.round_number} - ${interview.round_type}`,
            interview.scheduled_date,
            interview.scheduled_time,
            interview.mode,
            interview.interviewer_name || "-",
            interview.status
        ];

        values.forEach(value => {
            const cell = document.createElement("td");
            cell.textContent = value ?? "-";
            row.appendChild(cell);
        });

        interviewsTableBody.appendChild(row);
    });
}


// Update summary cards
function updateSummary(interviews) {
    document.getElementById("totalInterviews").textContent =
        interviews.length;

    document.getElementById("scheduledInterviews").textContent =
        interviews.filter(i => i.status === "SCHEDULED").length;

    document.getElementById("completedInterviews").textContent =
        interviews.filter(i => i.status === "COMPLETED").length;

    document.getElementById("cancelledInterviews").textContent =
        interviews.filter(i => i.status === "CANCELLED").length;
}


// Schedule a new interview
interviewForm.addEventListener("submit", async function (event) {
    event.preventDefault();

    const interviewData = {
        application_id: Number(applicationSelect.value),
        round_number: Number(document.getElementById("round_number").value),
        round_type: document.getElementById("round_type").value,
        scheduled_date: document.getElementById("scheduled_date").value,
        scheduled_time: document.getElementById("scheduled_time").value,
        mode: document.getElementById("mode").value,
        interviewer_name: document.getElementById("interviewer_name").value.trim(),
        meeting_or_location: document.getElementById("meeting_or_location").value.trim()
    };

    try {
        const response = await fetch(`${API_URL}/interviews`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(interviewData)
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.message || "Failed to schedule interview");
        }

        interviewMessage.textContent = result.message;
        interviewMessage.style.color = "green";

        interviewForm.reset();

        await loadInterviews();

    } catch (error) {
        interviewMessage.textContent = error.message;
        interviewMessage.style.color = "red";
    }
});


// Search interviews
interviewSearch.addEventListener("input", async function () {
    try {
        const response = await fetch(`${API_URL}/interviews`);
        const interviews = await response.json();

        const keyword = interviewSearch.value.toLowerCase();

        const filteredInterviews = interviews.filter(interview =>
            (interview.full_name || "").toLowerCase().includes(keyword) ||
            (interview.company_name || "").toLowerCase().includes(keyword) ||
            (interview.job_title || "").toLowerCase().includes(keyword) ||
            (interview.application_code || "").toLowerCase().includes(keyword)
        );

        displayInterviews(filteredInterviews);

    } catch (error) {
        console.error("Search error:", error);
    }
});


// Initial loading
loadApplications();
loadInterviews();
