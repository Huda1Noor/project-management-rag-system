
from sentence_transformers import SentenceTransformer

MODEL_NAME = "BAAI/bge-m3"

model = None


def load_embedding_model():
    global model

    if model is None:
        print("Loading BGE-M3 embedding model...")
        model = SentenceTransformer(MODEL_NAME)

    return model


def generate_embedding(text):
    embedding_model = load_embedding_model()

    embedding = embedding_model.encode(
        text,
        normalize_embeddings=True
    )

    return embedding.tolist()
