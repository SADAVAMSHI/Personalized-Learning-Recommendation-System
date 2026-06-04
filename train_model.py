import pandas as pd
import pickle

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report


# Load dataset
data = pd.read_csv("student_performance.csv")

# Convert text columns into numbers
skill_encoder = LabelEncoder()
interest_encoder = LabelEncoder()
goal_encoder = LabelEncoder()
level_encoder = LabelEncoder()

data["Skill_Level"] = skill_encoder.fit_transform(data["Skill_Level"])
data["Interest"] = interest_encoder.fit_transform(data["Interest"])
data["Goal"] = goal_encoder.fit_transform(data["Goal"])
data["Learning_Level"] = level_encoder.fit_transform(data["Learning_Level"])

# Input features
X = data[["DSA", "DBMS", "OS", "CN", "ML", "Skill_Level", "Interest", "Goal"]]

# Target output
y = data["Learning_Level"]

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# Train Random Forest model
model = RandomForestClassifier(
    n_estimators=100,
    random_state=42
)

model.fit(X_train, y_train)

# Test model
y_pred = model.predict(X_test)

accuracy = accuracy_score(y_test, y_pred)

print("Model Training Completed")
print("Accuracy:", round(accuracy * 100, 2), "%")
print("\nClassification Report:")
print(classification_report(y_test, y_pred))

# Save model and encoders
with open("model.pkl", "wb") as f:
    pickle.dump(model, f)

with open("encoders.pkl", "wb") as f:
    pickle.dump({
        "skill_encoder": skill_encoder,
        "interest_encoder": interest_encoder,
        "goal_encoder": goal_encoder,
        "level_encoder": level_encoder
    }, f)

print("\nmodel.pkl and encoders.pkl saved successfully")