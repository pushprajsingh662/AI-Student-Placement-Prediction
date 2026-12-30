
const form = document.getElementById("placement-form");
const predictButton = document.getElementById("predict-btn");
const downloadButton = document.getElementById("download-btn");

let reportRows = null;

// SSC/HSC are kept as default inputs for the existing ML model.
const DEFAULT_SSC_MARKS = 78;
const DEFAULT_HSC_MARKS = 82;

const numericFields = [
    "CGPA",
    "Internships",
    "Projects",
    "Workshops/Certifications",
    "AptitudeTestScore",
    "SoftSkillsRating"
];

function getStudentData() {
    const data = {
        student_name:
            document.getElementById("student_name").value.trim() || "Student"
    };

    numericFields.forEach((field) => {
        data[field] = Number(document.getElementById(field).value);
    });

    // Keep the existing model compatible without showing these fields.
    data.SSC_Marks = DEFAULT_SSC_MARKS;
    data.HSC_Marks = DEFAULT_HSC_MARKS;

    data.ExtracurricularActivities =
        document.getElementById("ExtracurricularActivities").value;

    data.PlacementTraining =
        document.getElementById("PlacementTraining").value;

    return data;
}

function updateDashboard(data) {
    document.getElementById("show-cgpa").textContent =
        `${data.CGPA} / 10`;

    document.getElementById("show-aptitude").textContent =
        `${data.AptitudeTestScore} / 100`;

    document.getElementById("show-projects").textContent =
        data.Projects;

    document.getElementById("show-internships").textContent =
        data.Internships;
}

function showSuggestions(data) {
    const container = document.getElementById("suggestions-list");
    if (!container) return;

    const tips = [];

    // Academic performance
    if (Number(data.CGPA) < 7) {
        tips.push({
            title: "📚 Improve Academic Performance",
            message:
                "Roz 1–2 hours focused study karo. Difficult subjects ko " +
                "priority do, weekly revision karo aur previous-year questions solve karo."
        });
    }

    // Aptitude score
    if (Number(data.AptitudeTestScore) < 60) {
        tips.push({
            title: "🧠 Improve Aptitude",
            message:
                "Roz 30–45 minutes aptitude practice karo. Percentage, ratio, " +
                "profit and loss, time and work aur logical reasoning se shuru karo. " +
                "Har week ek timed mock test do."
        });
    }

    // Internship experience
    if (Number(data.Internships) === 0) {
        tips.push({
            title: "💼 Gain Internship Experience",
            message:
                "LinkedIn, Internshala aur company career pages par relevant " +
                "internships apply karo. Resume update karo aur apne projects " +
                "GitHub par upload karo."
        });
    }

    // Projects
    if (Number(data.Projects) < 2) {
        tips.push({
            title: "🛠️ Build Practical Projects",
            message:
                "Ek useful project complete karo, GitHub par code upload karo, " +
                "README likho aur possible ho to live demo deploy karo. " +
                "Interview mein project ka problem, features aur technology explain karna seekho."
        });
    }

    // Soft skills
    if (Number(data.SoftSkillsRating) < 3) {
        tips.push({
            title: "🗣️ Improve Communication Skills",
            message:
                "Roz 10 minutes English speaking practice karo. Apna introduction " +
                "record karo aur common HR questions ke answers practice karo. " +
                "Apne project ko simple language mein explain karne ki practice bhi karo."
        });
    }

    // Placement training
    if (data.PlacementTraining === "No") {
        tips.push({
            title: "🎯 Start Placement Preparation",
            message:
                "Aptitude, reasoning, basic DSA aur technical interview questions " +
                "ki regular practice karo. Resume review karao aur mock interviews do."
        });
    }

    // Workshops and certifications
    if (Number(data["Workshops/Certifications"]) === 0) {
        tips.push({
            title: "📜 Learn a Relevant Skill",
            message:
                "Apni target job ke according ek useful skill seekho. Course ke " +
                "saath hands-on practice karo aur seekhi hui skill ko project mein use karo."
        });
    }

    if (tips.length === 0) {
        tips.push({
            title: "🌟 Keep Improving",
            message:
            "No basic improvement alerts were triggered for the selected criteria. " +
            "Continue practicing DSA, taking mock tests, strengthening project knowledge, " +
            "and preparing for interviews."
        });
    }

    container.replaceChildren();

    tips.forEach((tip) => {
        const card = document.createElement("div");
        card.className = "tip";

        const heading = document.createElement("h3");
        heading.textContent = tip.title;

        const paragraph = document.createElement("p");
        paragraph.textContent = tip.message;

        card.append(heading, paragraph);
        container.appendChild(card);
    });
}

function showReport(data, result) {
    // SSC/HSC marks are intentionally excluded from the report.
    reportRows = [
        ["Student Name", data.student_name],
        ["CGPA", data.CGPA],
        ["Internships", data.Internships],
        ["Projects", data.Projects],
        ["Workshops / Certifications", data["Workshops/Certifications"]],
        ["Aptitude Test Score", data.AptitudeTestScore],
        ["Soft Skills Rating", data.SoftSkillsRating],
        ["Extracurricular Activities", data.ExtracurricularActivities],
        ["Placement Training", data.PlacementTraining],
        ["Prediction", result.prediction],
        [
            "Model Confidence",
            result.confidence == null
                ? "Not available"
                : `${result.confidence}%`
        ]
    ];

    const table = document.getElementById("profile-table");
    const tbody = table.querySelector("tbody");

    tbody.replaceChildren();

    reportRows.forEach(([label, value]) => {
        const row = document.createElement("tr");
        const labelCell = document.createElement("td");
        const valueCell = document.createElement("td");

        labelCell.textContent = label;
        valueCell.textContent = value;

        row.append(labelCell, valueCell);
        tbody.appendChild(row);
    });

    table.classList.remove("hidden");
    document.getElementById("report-placeholder").classList.add("hidden");
    downloadButton.disabled = false;
}

form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const data = getStudentData();
    updateDashboard(data);

    predictButton.disabled = true;
    predictButton.textContent = "Predicting...";

    const prediction = document.getElementById("prediction");
    const message = document.getElementById("result-message");
    const confidenceBox = document.getElementById("confidence-box");

    confidenceBox.classList.add("hidden");

    try {
        const response = await fetch("/api/predict", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(data)
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Prediction failed.");
        }

        prediction.textContent = result.prediction;

        message.textContent =
            `${result.student_name}, this is an estimate based on the ` +
            "details entered and the trained ML model. It is not a job guarantee.";

        if (result.confidence !== null && result.confidence !== undefined) {
            confidenceBox.classList.remove("hidden");

            document.getElementById("confidence").textContent =
                `${result.confidence}%`;

            document.getElementById("progress-bar").style.width =
                `${Math.min(100, Math.max(0, result.confidence))}%`;
        }

        showSuggestions(data);
        showReport(data, result);

    } catch (error) {
        prediction.textContent = "Prediction could not be completed";
        message.textContent =
            `${error.message} Check that the Flask backend is running.`;

    } finally {
        predictButton.disabled = false;
        predictButton.textContent = "✨ Predict Placement";
    }
});

downloadButton.addEventListener("click", () => {
    if (!reportRows) return;

    const escapeCSV = (value) =>
        `"${String(value).replaceAll('"', '""')}"`;

    const csv = [
        ["Parameter", "Value"],
        ...reportRows
    ]
        .map(row => row.map(escapeCSV).join(","))
        .join("\r\n");

    const blob = new Blob(["\uFEFF" + csv], {
        type: "text/csv;charset=utf-8;"
    });

    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");

    link.href = url;
    link.download = "student_placement_report.csv";
    link.click();

    setTimeout(() => URL.revokeObjectURL(url), 1000);
});
