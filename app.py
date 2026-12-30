
import streamlit as st
import pandas as pd
import joblib
import numpy as np
from pathlib import Path

st.set_page_config(
    page_title="Student Placement Dashboard",
    page_icon="🎓",
    layout="wide",
)

# Load the trained ML model
MODEL_PATH = Path(__file__).parent / "models" / "placement_model.joblib"


@st.cache_resource
def load_model():
    return joblib.load(MODEL_PATH)


if not MODEL_PATH.exists():
    st.error("Trained model not found. Run: python train_model.py")
    st.stop()

model = load_model()

# HEADER
st.title("🎓 Student Placement Prediction System")
st.write(
    "Analyze student performance and predict placement status "
    "using a trained Machine Learning model."
)

st.info(
    "Educational project: predictions are based on the supplied "
    "dataset and do not guarantee real-world placement outcomes."
)

# STUDENT INPUTS
st.sidebar.header("📝 Student Details")

name = st.sidebar.text_input(
    "Student Name",
    value="Student",
    key="student_name_input",
)

cgpa = st.sidebar.slider(
    "CGPA (out of 10)",
    min_value=0.0,
    max_value=10.0,
    value=7.0,
    step=0.1,
    key="student_cgpa_input",
)

internships = st.sidebar.number_input(
    "Number of Internships",
    min_value=0,
    max_value=10,
    value=1,
    key="internships_input",
)

projects = st.sidebar.number_input(
    "Number of Projects",
    min_value=0,
    max_value=20,
    value=2,
    key="projects_input",
)

workshops = st.sidebar.number_input(
    "Workshops / Certifications",
    min_value=0,
    max_value=20,
    value=1,
    key="workshops_input",
)

aptitude = st.sidebar.slider(
    "Aptitude Test Score",
    min_value=0,
    max_value=100,
    value=65,
    key="aptitude_input",
)

soft_skills = st.sidebar.slider(
    "Soft Skills Rating",
    min_value=0.0,
    max_value=5.0,
    value=3.5,
    step=0.1,
    key="soft_skills_input",
)

extracurricular = st.sidebar.selectbox(
    "Extracurricular Activities",
    options=["No", "Yes"],
    key="extracurricular_input",
)

placement_training = st.sidebar.selectbox(
    "Placement Training",
    options=["No", "Yes"],
    key="placement_training_input",
)

ssc_marks = st.sidebar.slider(
    "SSC Marks (%)",
    min_value=0,
    max_value=100,
    value=75,
    key="ssc_marks_input",
)

hsc_marks = st.sidebar.slider(
    "HSC Marks (%)",
    min_value=0,
    max_value=100,
    value=75,
    key="hsc_marks_input",
)

# INPUT DATA: column names must match training data exactly
student = pd.DataFrame([{
    "CGPA": cgpa,
    "Internships": internships,
    "Projects": projects,
    "Workshops/Certifications": workshops,
    "AptitudeTestScore": aptitude,
    "SoftSkillsRating": soft_skills,
    "ExtracurricularActivities": extracurricular,
    "PlacementTraining": placement_training,
    "SSC_Marks": ssc_marks,
    "HSC_Marks": hsc_marks,
}])

# ML PREDICTION
prediction = model.predict(student)[0]

# DASHBOARD
st.divider()
st.header(
    f"📊 Performance Dashboard — {name.strip() or 'Student'}"
)

c1, c2, c3, c4 = st.columns(4)

c1.metric("🎓 CGPA", f"{cgpa:.1f}/10")
c2.metric("🧠 Aptitude", f"{aptitude}/100")
c3.metric("💻 Projects", str(projects))
c4.metric("🧑‍💼 Internships", str(internships))

# A separate combined score, not placement probability
overall_score = float(np.mean([
    cgpa * 10,
    aptitude,
    soft_skills * 20,
    ssc_marks,
    hsc_marks,
]))

left, right = st.columns([1, 2])

with left:
    st.subheader("Overall Performance")
    st.metric("Combined Score", f"{overall_score:.1f}/100")
    st.progress(int(round(overall_score)))
    st.caption(
        "Average of selected scores. This is not a placement probability."
    )

with right:
    st.subheader("📈 Academic & Skill Profile")

    chart_data = pd.DataFrame({
        "Score": [
            cgpa * 10,
            aptitude,
            soft_skills * 20,
            ssc_marks,
            hsc_marks,
        ]
    }, index=[
        "CGPA (scaled)",
        "Aptitude",
        "Soft Skills",
        "SSC Marks",
        "HSC Marks",
    ])

    st.bar_chart(
        chart_data,
        y="Score",
        y_label="Score out of 100",
    )

# PLACEMENT PREDICTION
st.divider()
st.header("🔍 ML Placement Prediction")

if prediction == "Placed":
    st.success("Model Prediction: Placed")
elif prediction == "NotPlaced":
    st.warning("Model Prediction: Not Placed")
else:
    st.write(f"Model Prediction: {prediction}")

st.caption(
    "This classification reflects patterns in the supplied dataset. "
    "It does not guarantee whether a student will get a job."
)

# IMPROVEMENT SUGGESTIONS
st.divider()
st.header("💡 Personalized Improvement Plan")

suggestions = []

if cgpa < 7:
    suggestions.append(
        "Academic performance: revise core subjects and maintain "
        "a regular study schedule."
    )

if aptitude < 70:
    suggestions.append(
        "Aptitude: practise percentages, ratios, profit and loss, "
        "and reasoning daily."
    )

if soft_skills < 3.5:
    suggestions.append(
        "Soft skills: practise communication and mock interviews."
    )

if internships == 0:
    suggestions.append(
        "Experience: build practical projects and apply for internships."
    )

if projects < 2:
    suggestions.append(
        "Projects: complete practical projects and document them on GitHub."
    )

if workshops == 0:
    suggestions.append(
        "Learning: consider relevant workshops or certifications."
    )

if placement_training == "No":
    suggestions.append(
        "Placement preparation: practise aptitude, coding, and mock interviews."
    )

if suggestions:
    for suggestion in suggestions:
        st.write(f"- {suggestion}")
else:
    st.success(
        "Keep practising DSA, mock interviews, and project explanations."
    )

# STUDENT PROFILE REPORT
st.divider()
st.header("📋 Student Profile Report")

profile = pd.DataFrame({
    "Parameter": [
        "Student Name",
        "CGPA",
        "Internships",
        "Projects",
        "Workshops/Certifications",
        "AptitudeTestScore",
        "SoftSkillsRating",
        "ExtracurricularActivities",
        "PlacementTraining",
        "SSC_Marks",
        "HSC_Marks",
        "Combined Score",
        "ML Prediction",
    ],
    "Value": [
        name.strip() or "Not provided",
        cgpa,
        internships,
        projects,
        workshops,
        aptitude,
        soft_skills,
        extracurricular,
        placement_training,
        ssc_marks,
        hsc_marks,
        round(overall_score, 1),
        str(prediction),
    ],
})

st.dataframe(
    profile,
    width="stretch",
    hide_index=True,
)

st.download_button(
    label="⬇️ Download Student Report (CSV)",
    data=profile.to_csv(index=False).encode("utf-8"),
    file_name="student_placement_report.csv",
    mime="text/csv",
    key="download_student_report",
)

st.caption(
    "Built with Python, Streamlit, Pandas and Scikit-learn."
)
