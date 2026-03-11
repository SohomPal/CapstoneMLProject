import pickle
import sys
from sentence_transformers import SentenceTransformer
import warnings

warnings.filterwarnings("ignore")

# Load saved model + encoder
clf = pickle.load(open("intent_model.pkl", "rb"))
le = pickle.load(open("label_encoder.pkl", "rb"))

# Load embedding model
embedder = SentenceTransformer("all-MiniLM-L6-v2")

# Get input text from command line
if len(sys.argv) < 2:
    print("Usage: python3 predict_intent.py \"your text here\"")
    sys.exit()

text = sys.argv[1]

# Convert text to embedding
embedding = embedder.encode([text])

# Predict intent
pred = clf.predict(embedding)

# Convert numeric label → text label
intent = le.inverse_transform(pred)[0]

print("\nInput:", text)
print("Predicted intent:", intent)