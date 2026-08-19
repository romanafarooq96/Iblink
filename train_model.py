import os
import joblib
import pandas as pd

from sklearn.ensemble import RandomForestClassifier


CSV_FILE = "blink_data.csv"
MODEL_FILE = "blink_model.joblib"


print()
print("======================================")
print("          iBLINK ML TRAINING")
print("======================================")
print()


# Check data file
if not os.path.exists(CSV_FILE):

    print("ERROR: blink_data.csv not found.")
    print()
    print("First run:")
    print("python3 collect_data.py")
    exit()


# Load data
data = pd.read_csv(CSV_FILE)


FEATURES = [
    "blink_count",
    "duration1",
    "duration2",
    "duration3",
    "average_duration",
    "interval1",
    "interval2",
    "average_interval"
]


X = data[FEATURES]
y = data["label"]


print("Training examples:", len(data))
print()

print("Classes:")
print(y.value_counts())
print()


# Need at least 2 different classes
if y.nunique() < 2:

    print("ERROR: You need at least 2 different classes.")
    print("Collect LIGHT and FAN examples first.")
    exit()


# Create ML model
model = RandomForestClassifier(
    n_estimators=150,
    max_depth=8,
    random_state=42,
    class_weight="balanced"
)


# Train
print("Training model...")

model.fit(X, y)


# Save model
joblib.dump(model, MODEL_FILE)


print()
print("======================================")
print("          ✓ MODEL TRAINED")
print("======================================")
print()

print("Model saved as:")
print(MODEL_FILE)

print()

print("Classes:")
print(list(model.classes_))

print()
print("iBLINK ML is ready.")
