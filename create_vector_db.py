import os

from langchain_community.document_loaders import PyPDFDirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

# Folder containing all healthcare PDF files
DATA_PATH = "data/healthcare_pdfs"

# Folder where the FAISS vector database will be saved
VECTOR_DB_PATH = "vector_db"


def load_documents():
    """
    Load all PDF documents from the healthcare_pdfs folder.
    """

    loader = PyPDFDirectoryLoader(DATA_PATH)

    documents = loader.load()

    print(f"✅ Loaded {len(documents)} pages from the PDFs.")

    return documents


def split_documents(documents):
    """
    Split the loaded documents into smaller chunks.
    """

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=100
    )

    chunks = text_splitter.split_documents(documents)

    print(f"✅ Created {len(chunks)} chunks.")

    return chunks

def create_embedding_model():
    """
    Load the HuggingFace embedding model.
    """

    embedding_model = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    print("✅ Embedding model loaded successfully.")

    return embedding_model

def create_vector_database(chunks, embedding_model):
    """
    Create and save the FAISS vector database.
    """

    vector_db = FAISS.from_documents(
        documents=chunks,
        embedding=embedding_model
    )

    vector_db.save_local(VECTOR_DB_PATH)

    print("✅ FAISS Vector Database created successfully!")

if __name__ == "__main__":

    print("📄 Loading documents...")
    documents = load_documents()

    print("✂️ Splitting documents...")
    chunks = split_documents(documents)

    print("🧠 Loading embedding model...")
    embedding_model = create_embedding_model()

    print("💾 Creating vector database...")
    create_vector_database(chunks, embedding_model)

    print("🎉 Vector database created successfully!")