import chromadb
from openai import OpenAI

# --- Setup ---
client = OpenAI(api_key='OPENAI_API_KEY')
chroma_client = chromadb.PersistentClient(path="rag_db")
collection = chroma_client.get_or_create_collection("website_knowledge")

def retrieve_context(query, n_results=3):
    q_embedding = client.embeddings.create(
        model="text-embedding-3-small",
        input=query
    ).data[0].embedding

    results = collection.query(query_embeddings=[q_embedding], n_results=n_results)
    documents = results["documents"][0]
    return "\n".join(documents)

def ask_rag(question):
    context = retrieve_context(question)
    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[
            {"role": "system", "content": "You are an expert assistant. Only use the provided CSV knowledge for your answers."},
            {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}\nAnswer only using the context."}
        ]
    )
    return response.choices[0].message.content

if __name__ == "__main__":
    while True:
        question = input("💬 Nhập câu hỏi của bạn: ")
        answer = ask_rag(question)
        print("\n🧠 Trả lời:\n", answer, "\n")
