import os

from dotenv import load_dotenv
from groq import Groq

from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings

# Load environment variables from .env
load_dotenv()

# Get the Groq API key
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Create the Groq client
client = Groq(
    api_key=GROQ_API_KEY
)

# Load the same embedding model used during vector database creation
embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

def load_vector_database():
    """
    Load the existing FAISS vector database.
    """

    vector_db = FAISS.load_local(
        "vector_db",
        embedding_model,
        allow_dangerous_deserialization=True
    )

    print("✅ FAISS vector database loaded successfully.")

    return vector_db

def retrieve_context(question):
    """
    Retrieve the most relevant chunks for the user's question.
    """

    vector_db = load_vector_database()

    retrieved_docs = vector_db.similarity_search(
        question,
        k=4
    )

    context = "\n\n".join(
        [doc.page_content for doc in retrieved_docs]
    )

    return context

def generate_answer(question):
    """
    Generate an answer using the retrieved context and Groq LLM.
    """

    context = retrieve_context(question)

    prompt = f"""
You are MedAssist AI, a professional healthcare information assistant.

Answer ONLY using the context provided below.

If the answer is not available in the context, reply:

"I couldn't find this information in the healthcare documents."

Context:
{context}

Question:
{question}
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.3
    )

    return response.choices[0].message.content

if __name__ == "__main__":

    print("=" * 50)
    print("🏥 MedAssist AI - RAG Test")
    print("=" * 50)

    question = input("Enter your question: ")

    answer = generate_answer(question)

    print("\n" + "=" * 50)
    print("Answer:\n")
    print(answer)
    print("=" * 50)