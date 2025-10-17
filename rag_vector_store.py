import pandas as pd
import chromadb
from openai import OpenAI
import time

# --- Setup ---
client = OpenAI(api_key='OPENAI_API_KEY')
chroma_client = chromadb.PersistentClient(path="rag_db")  # persistent store
collection = chroma_client.get_or_create_collection("website_knowledge")

def chunk_text(text, chunk_size=500):
    words = text.split()
    return [" ".join(words[i:i+chunk_size]) for i in range(0, len(words), chunk_size)]

def build_vector_store(csv_path="data/output.csv"):
    df = pd.read_csv(csv_path)
    chunks = []
    for i, doc in enumerate(df['Text']):
        for j, chunk in enumerate(chunk_text(doc)):
            chunks.append({"id": f"{i}_{j}", "text": chunk})

    for chunk in chunks:
        embedding = client.embeddings.create(
            model="text-embedding-3-small",
            input=chunk["text"]
        ).data[0].embedding

        collection.add(
            ids=[chunk["id"]],
            documents=[chunk["text"]],
            embeddings=[embedding],
            metadatas=[{"source": csv_path}]
        )

    print(f"✅ Stored {len(chunks)} chunks in vector store")

# --- Optional continuous sync ---
if __name__ == "__main__":
    while True:
        build_vector_store("data/output.csv")
        print("🔁 Vector store updated, sleeping for 1 hour...")
        time.sleep(3600)  # re-run every 1 hour
