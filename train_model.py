
import pandas as pd
import joblib
from pathlib import Path

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

# Project folders
DATA_DIR = Path("data")
MODEL_DIR = Path("models")
MODEL_DIR.mkdir(exist_ok=True)

# Load the three provided dataset splits
train_df = pd.read_csv(DATA_DIR / "train.csv")
val_df = pd.read_csv(DATA_DIR / "validation.csv")
test_df = pd.read_csv(DATA_DIR / "test.csv")

target = "PlacementStatus"

# Separate input features (X) and target (y)
X_train = train_df.drop(columns=[target])
y_train = train_df[target]

X_val = val_df.drop(columns=[target])
y_val = val_df[target]

X_test = test_df.drop(columns=[target])
y_test = test_df[target]

# Detect numerical and categorical columns
numeric_features = X_train.select_dtypes(
    include=["number"]
).columns.tolist()

categorical_features = X_train.select_dtypes(
    exclude=["number"]
).columns.tolist()

# Prepare the data
preprocessor = ColumnTransformer(
    transformers=[
        ("numeric", StandardScaler(), numeric_features),
        (
            "categorical",
            OneHotEncoder(handle_unknown="ignore"),
            categorical_features
        )
    ]
)

# Build the ML pipeline
model = Pipeline([
    ("preprocessor", preprocessor),
    (
        "classifier",
        RandomForestClassifier(
            n_estimators=200,
            random_state=42,
            class_weight="balanced"
        )
    )
])

# Train using training data only
model.fit(X_train, y_train)

# Evaluate on validation data
val_predictions = model.predict(X_val)

print("\n===== VALIDATION RESULTS =====")
print("Validation accuracy:",
      round(accuracy_score(y_val, val_predictions) * 100, 2), "%")
print(classification_report(y_val, val_predictions, zero_division=0))

# Final evaluation on held-out test data
test_predictions = model.predict(X_test)

print("\n===== TEST RESULTS =====")
print("Test accuracy:",
      round(accuracy_score(y_test, test_predictions) * 100, 2), "%")
print("\nConfusion matrix:")
print(confusion_matrix(y_test, test_predictions, labels=["NotPlaced", "Placed"]))
print("\nClassification report:")
print(classification_report(y_test, test_predictions, zero_division=0))

# Save the trained pipeline
model_path = MODEL_DIR / "placement_model.joblib"
joblib.dump(model, model_path)

print("\nModel saved successfully at:", model_path)
