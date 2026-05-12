import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
import pickle

print("Starting to train the AI Model...")

# 1. Load the dataset
# This reads your Excel/CSV file into Python
data = pd.read_csv('heart.csv')

# 2. Separate the 'Features' (Vitals) from the 'Target' (Prediction)
# We assume the very last column is the prediction (0 = healthy, 1 = risk)
X = data.iloc[:, :-1]  # All columns EXCEPT the last one
y = data.iloc[:, -1]   # ONLY the last column

# 3. Split the data
# 80% of data to TRAIN the AI, 20% to TEST if it's smart
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 4. Create the Machine Learning Model
# We are using Random Forest, which works great for medical data
model = RandomForestClassifier(n_estimators=100, random_state=42)

# 5. Train the Model (This is where the AI learns!)
model.fit(X_train, y_train)

# 6. Test the Model's accuracy
predictions = model.predict(X_test)
accuracy = accuracy_score(y_test, predictions)
print(f"Model trained successfully! Accuracy: {accuracy * 100:.2f}%")

# 7. Save the trained model to a file
# We will use this file later in our Flask Backend to predict new users' health
with open('health_model.pkl', 'wb') as file:
    pickle.dump(model, file)

print("AI Model saved as 'health_model.pkl'. Ready for the backend!")