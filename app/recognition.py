import os
import numpy as np
import pickle
from deepface import DeepFace
from numpy.linalg import norm
from dotenv import load_dotenv

# Explicitly point to .env in project root
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(BASE_DIR, '.env'))

EMBED_PATH = os.getenv("EMBED_PATH")
THRESHOLD  = float(os.getenv("THRESHOLD", 0.68))

# Fallback if .env still not loaded
if EMBED_PATH is None:
    EMBED_PATH = os.path.join(BASE_DIR, 'embeddings', 'embeddings.pkl')

print(f"EMBED_PATH: {EMBED_PATH}")
print(f"THRESHOLD: {THRESHOLD}")
embedding_store = {}


def save_store():
    with open(EMBED_PATH, 'wb') as f:
        pickle.dump(embedding_store, f)
    print(f"Saved {len(embedding_store)} users ✓")


def load_store():
    global embedding_store
    if os.path.exists(EMBED_PATH):
        with open(EMBED_PATH, 'rb') as f:
            embedding_store.clear()
            embedding_store.update(pickle.load(f))
        print(f"Loaded {len(embedding_store)} users ✓")
    else:
        embedding_store.clear()
        print("No existing store found — starting fresh ✓")


def preprocess_face(img_path):
    try:
        obj = DeepFace.represent(
            img_path=img_path,
            model_name="ArcFace",
            detector_backend="retinaface",
            enforce_detection=True
        )
        return np.array(obj[0]["embedding"])
    except Exception as e:
        print(f"Face processing error: {e}")
        return None


def cosine_similarity(a, b):
    return np.dot(a, b) / (norm(a) * norm(b))


def register_user(user_id, img_path):
    emb = preprocess_face(img_path)
    if emb is not None:
        embedding_store[user_id] = emb
        save_store()
        print(f"Registered '{user_id}' — shape: {emb.shape} ✓")
    else:
        print(f"Registration failed for '{user_id}'")


def verify_user(user_id, img_path):
    if user_id not in embedding_store:
        return {"matched": False, "score": 0.0, "reason": "user not found"}

    live_emb = preprocess_face(img_path)
    if live_emb is None:
        return {"matched": False, "score": 0.0, "reason": "face not detected"}

    score = cosine_similarity(live_emb, embedding_store[user_id])
    return {
        "matched": bool(score >= THRESHOLD),
        "score":   round(float(score), 4),
        "user_id": user_id
    }