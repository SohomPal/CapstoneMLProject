import json
import pickle

from sentence_transformers import SentenceTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix


# ==============================
# LOAD DATASET
# ==============================

with open("dataset.json", "r") as f:
    dataset = json.load(f)

texts = []
labels = []

for intent, phrases in dataset.items():
    texts.extend(phrases)
    labels.extend([intent] * len(phrases))


print(f"Loaded {len(texts)} training samples")


# ==============================
# EMBEDDINGS
# ==============================

embedder = SentenceTransformer("all-MiniLM-L6-v2")
X = embedder.encode(texts)


# ==============================
# LABEL ENCODING
# ==============================

le = LabelEncoder()
y = le.fit_transform(labels)


# ==============================
# TRAIN / TEST SPLIT
# ==============================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)


# ==============================
# TRAIN MODEL
# ==============================

clf = LogisticRegression(max_iter=2000)
clf.fit(X_train, y_train)


# ==============================
# EVALUATION
# ==============================

y_pred = clf.predict(X_test)

print("\nAccuracy:", accuracy_score(y_test, y_pred))

print("\nClassification Report:\n")
print(classification_report(y_test, y_pred, target_names=le.classes_))

print("\nConfusion Matrix:\n")
print(confusion_matrix(y_test, y_pred))


# ==============================
# SAVE MODEL
# ==============================

pickle.dump(clf, open("intent_model.pkl", "wb"))
pickle.dump(le, open("label_encoder.pkl", "wb"))

print("\nModel trained and saved")