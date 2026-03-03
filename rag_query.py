import chromadb
from openai import OpenAI
from dotenv import load_dotenv
from rag_vector_store import remember_conversation, get_conversation_context

load_dotenv()
client = OpenAI()
chroma_client = chromadb.PersistentClient(path="rag_db")
collection = chroma_client.get_or_create_collection("website_knowledge")

def retrieve_context(query, n_results=3):
    """Retrieve relevant chunks and their Origin_Link metadata."""
    q_embedding = client.embeddings.create(
        model="text-embedding-3-small",
        input=query
    ).data[0].embedding

    results = collection.query(query_embeddings=[q_embedding], n_results=n_results)
    documents = results["documents"][0]
    metadatas = results["metadatas"][0]

    context = "\n\n".join(
        [f"Origin_Link: {m.get('origin_link', 'Unknown')}\nContent: {d}" for d, m in zip(documents, metadatas)]
    )
    sources = [m.get("origin_link", "Unknown") for m in metadatas]
    return context, list(set(sources))

def ask_rag(question):
    conv_context = get_conversation_context(max_turns=3)
    context, sources = retrieve_context(question)

    full_context = (
        f"Recent conversation:\n{conv_context}\n\n"
        f"Knowledge from CSV:\n{context}\n\n"
        f"Now answer the user's question below using only these contexts."
    )

    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[
            {"role": "system", "content": "You are an expert assistant. Only use the provided context and cite Origin_Link sources."},
            {"role": "user", "content": f"{full_context}\n\nQuestion: {question}"}
        ]
    )

    answer = response.choices[0].message.content
    remember_conversation(question, answer)

    # source_text = "\n🔗 Nguồn tham khảo (Origin_Link):\n" + "\n".join(f"- {s}" for s in sources)
    return f"{answer}\n"

if __name__ == "__main__":
    print("🤖 RAG Query Mode — with conversational memory and Origin_Link sources.")
    while True:
        question = input("\n💬 Nhập câu hỏi của bạn: ")
        answer = ask_rag(question)
        print("\n🧠 Trả lời:\n", answer, "\n")

