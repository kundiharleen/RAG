
import numpy as np
from google import genai
from google.genai import types
import time

from app.config import (
    GEMINI_API_KEY,
    GEMINI_EMBEDDING_MODEL,
    GEMINI_EMBEDDING_DIMENSIONS
)

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY is missing from .env")

client = genai.Client(api_key=GEMINI_API_KEY)


def generate_embeddings(texts, task_type="RETRIEVAL_DOCUMENT"):
    embeddings = []

    batch_size = 10

    for start in range(0, len(texts), batch_size):
        batch = texts[start:start + batch_size]

        print(
            f"Processing embeddings: "
            f"{start + 1} to {start + len(batch)} "
            f"of {len(texts)}"
        )

        response = client.models.embed_content(
            model=GEMINI_EMBEDDING_MODEL,
            contents=batch,
            config=types.EmbedContentConfig(
                task_type=task_type,
                output_dimensionality=GEMINI_EMBEDDING_DIMENSIONS
            )
        )

        embeddings.extend([
            np.array(item.values, dtype=np.float32)
            for item in response.embeddings
        ])

        if start + batch_size < len(texts):
            time.sleep(15)

    return embeddings


def embed_chunks(chunks):
    texts = [chunk["text"] for chunk in chunks]

    embeddings = generate_embeddings(
        texts,
        task_type="RETRIEVAL_DOCUMENT"
    )

    embedded_chunks = []

    for chunk, embedding in zip(chunks, embeddings):
        embedded_chunks.append({
            **chunk,
            "embedding": embedding
        })

    return embedded_chunks
