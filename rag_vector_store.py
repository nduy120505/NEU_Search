import pandas as pd
import chromadb
from openai import OpenAI
from dotenv import load_dotenv
import time
import json
import os
import tiktoken

# ===============================
# 🔧 Setup
# ===============================
load_dotenv()
client = OpenAI()
chroma_client = chromadb.PersistentClient(path="rag_db")
collection = chroma_client.get_or_create_collection("website_knowledge")

MEMORY_FILE = "conversation_memory.json"

# ===============================
# 🧠 Conversation Memory System
# ===============================
def load_memory():
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"history": []}

def save_memory(memory):
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(memory, f, ensure_ascii=False, indent=2)

def remember_conversation(query, answer):
    memory = load_memory()
    memory["history"].append({"query": query, "answer": answer})
    save_memory(memory)
    print(f"🧠 Saved conversation: {query[:60]}...")

def build_memory_context(max_turns=3):
    memory = load_memory()
    if not memory["history"]:
        return ""
    recent = memory["history"][-max_turns:]
    return "\n\n".join([f"User: {h['query']}\nAssistant: {h['answer']}" for h in recent])

# ===============================
# ✂️ Safe Chunking Function
# ===============================
# Use token-based chunking to ensure we never exceed model limits
enc = tiktoken.get_encoding("cl100k_base")

def chunk_text(text, max_tokens=7000):
    """
    Split text into chunks with max 7000 tokens (~7k/8k limit for embedding models).
    """
    tokens = enc.encode(text)
    chunks = [tokens[i:i + max_tokens] for i in range(0, len(tokens), max_tokens)]
    return [enc.decode(c) for c in chunks]

# ===============================
# 📦 Build Vector Store
# ===============================
def build_vector_store(csv_path="data/output.csv"):
    """
    Read CSV and embed text content with 'Origin_Link' metadata safely.
    """
    df = pd.read_csv(csv_path)

    if "Text" not in df.columns or "Origin_Link" not in df.columns:
        raise ValueError("❌ CSV must include both 'Text' and 'Origin_Link' columns.")

    total_chunks = 0
    skipped = 0

    for i, row in df.iterrows():
        text = str(row["Text"])
        origin_link = str(row["Origin_Link"]) if pd.notna(row["Origin_Link"]) else "Unknown"

        for j, chunk in enumerate(chunk_text(text)):
            chunk_id = f"{i}_{j}"
            try:
                # Generate embedding safely
                embedding = client.embeddings.create(
                    model="text-embedding-3-small",
                    input=chunk
                ).data[0].embedding

                collection.add(
                    ids=[chunk_id],
                    documents=[chunk],
                    embeddings=[embedding],
                    metadatas=[{"origin_link": origin_link}]
                )
                total_chunks += 1

            except Exception as e:
                skipped += 1
                print(f"⚠️ Skipping chunk {chunk_id} due to error: {e}")

    print(f"✅ Stored {total_chunks} chunks in vector store ({skipped} skipped).")

# ===============================
# 🧩 Learn from Conversation
# ===============================
def learn_from_conversation():
    """
    Embed previous user-assistant conversations to improve retrieval.
    """
    memory = load_memory()
    if not memory["history"]:
        print("💤 No past conversations to embed.")
        return

    for i, pair in enumerate(memory["history"]):
        text = f"User: {pair['query']}\nAssistant: {pair['answer']}"
        try:
            embedding = client.embeddings.create(
                model="text-embedding-3-small",
                input=text
            ).data[0].embedding

            collection.add(
                ids=[f"conv_{i}"],
                documents=[text],
                embeddings=[embedding],
                metadatas=[{"type": "conversation"}]
            )
        except Exception as e:
            print(f"⚠️ Skipping conversation {i} due to error: {e}")

    print(f"📚 Embedded {len(memory['history'])} conversation pairs into vector store.")

# ===============================
# 🧩 Context Helper for Query File
# ===============================
def get_conversation_context(max_turns=3):
    return build_memory_context(max_turns=max_turns)

# ===============================
# 🔁 Continuous Loop
# ===============================
if __name__ == "__main__":
    print("🚀 RAG Vector Store running (token-safe, with memory + Origin_Link support)...")
    while True:
        try:
            build_vector_store("data/output.csv")
            learn_from_conversation()
            print("🔁 Updated vector store. Sleeping for 1 hour...")
        except Exception as e:
            print(f"❌ Error during vector store update: {e}")
        time.sleep(3600)

