
from pathlib import Path

import joblib
import pandas as pd
from flask import Flask, jsonify, render_template, request

BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR / "frontend"
MODEL_PATH = BASE_DIR / "models" / "placement_model.joblib"

app = Flask(
    __name__,
    template_folder=str(FRONTEND_DIR),
    static_folder=str(FRONTEND_DIR),
    static_url_path="/static"
)

# Load the existing trained model
if not MODEL_PATH.exists():
    raise FileNotFoundError(
        f"Model not found at: {MODEL_PATH}"
    )

model = joblib.load(MODEL_PATH)

FEATURE_COLUMNS = [
    "CGPA",
    "Internships",
    "Projects",
    "Workshops/Certifications",
    "AptitudeTestScore",
    "SoftSkillsRating",
    "ExtracurricularActivities",
    "PlacementTraining",
    "SSC_Marks",
    "HSC_Marks"
]


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/predict", methods=["POST"])
def predict():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Student data was not received."
        }), 400

    try:
        student_name = str(
            data.get("student_name", "Student")
        ).strip()[:100] or "Student"

        student_data = {
            "CGPA": float(data["CGPA"]),
            "Internships": int(data["Internships"]),
            "Projects": int(data["Projects"]),
            "Workshops/Certifications": int(
                data["Workshops/Certifications"]
            ),
            "AptitudeTestScore": float(
                data["AptitudeTestScore"]
            ),
            "SoftSkillsRating": float(
                data["SoftSkillsRating"]
            ),
            "ExtracurricularActivities": str(
                data["ExtracurricularActivities"]
            ),
            "PlacementTraining": str(
                data["PlacementTraining"]
            ),
            "SSC_Marks": float(data["SSC_Marks"]),
            "HSC_Marks": float(data["HSC_Marks"])
        }

    except (KeyError, TypeError, ValueError, OverflowError):
        return jsonify({
            "error": "Please enter valid values in all fields."
        }), 400

    # Validate numeric ranges
    limits = {
        "CGPA": (0, 10),
        "Internships": (0, 50),
        "Projects": (0, 100),
        "Workshops/Certifications": (0, 100),
        "AptitudeTestScore": (0, 100),
        "SoftSkillsRating": (0, 5),
        "SSC_Marks": (0, 100),
        "HSC_Marks": (0, 100)
    }

    for field, (minimum, maximum) in limits.items():
        value = student_data[field]

        if not minimum <= value <= maximum:
            return jsonify({
                "error": (
                    f"{field} must be between "
                    f"{minimum} and {maximum}."
                )
            }), 400

    for field in (
        "Internships",
        "Projects",
        "Workshops/Certifications"
    ):
        if not float(student_data[field]).is_integer():
            return jsonify({
                "error": f"{field} must be a whole number."
            }), 400

    for field in (
        "ExtracurricularActivities",
        "PlacementTraining"
    ):
        if student_data[field] not in ("Yes", "No"):
            return jsonify({
                "error": f"Invalid value for {field}."
            }), 400

    try:
        student = pd.DataFrame(
            [student_data],
            columns=FEATURE_COLUMNS
        )

        prediction = str(model.predict(student)[0])

        confidence = None

        if hasattr(model, "predict_proba"):
            probabilities = model.predict_proba(student)[0]
            classes = [str(label) for label in model.classes_]

            if prediction in classes:
                index = classes.index(prediction)
                confidence = round(
                    float(probabilities[index]) * 100, 1
                )

        return jsonify({
            "student_name": student_name,
            "prediction": prediction,
            "confidence": confidence,
            "profile": student_data
        })

    except Exception:
        app.logger.exception("Prediction failed")
        return jsonify({
            "error": (
                "Prediction failed. Check the server terminal."
            )
        }), 500


if __name__ == "__main__":
    app.run(debug=True)
