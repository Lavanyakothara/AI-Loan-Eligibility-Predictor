import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
import pickle

# Load dataset
df = pd.read_csv("loan_approval_dataset.csv")

# Clean column names
df.columns = df.columns.str.strip()

# Convert categorical → numeric
df = pd.get_dummies(df, drop_first=True)

# Split
X = df.iloc[:, :-1]
y = df.iloc[:, -1]

# Save columns BEFORE scaling
pickle.dump(X.columns, open("columns.pkl", "wb"))

# Scale
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# Train model
model = SVC()
model.fit(X_scaled, y)

# Save model + scaler
pickle.dump(model, open("model.pkl", "wb"))
pickle.dump(scaler, open("scaler.pkl", "wb"))

print("✅ Model, scaler, columns saved successfully!")