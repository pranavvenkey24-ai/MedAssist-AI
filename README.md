# 🏥 MedAssist AI

An AI-powered Healthcare Assistant built using **Retrieval-Augmented Generation (RAG)**, **LangChain**, **FAISS Vector Database**, **HuggingFace Embeddings**, **Groq Llama 3.3**, and **Gradio**.

---

# 📌 Features

## 💬 AI Healthcare Assistant

- Ask healthcare-related questions.
- Uses WHO medical documents.
- Retrieves relevant information using RAG.
- Generates accurate AI responses.

---

## 📄 Medical Report Analyzer

- Upload PDF medical reports.
- AI summarizes the report.
- Explains difficult medical terms.
- Provides general health recommendations.

---

## 🩺 AI Symptom Checker

- Enter symptoms.
- AI suggests possible health conditions.
- Provides basic recommendations.
- Advises when to consult a doctor.

---

## 🚨 Emergency First Aid

Supports common emergencies like:

- ❤️ CPR
- 🔥 Burns
- 🩸 Severe Bleeding
- 🐍 Snake Bite
- ⚡ Electric Shock
- 🦴 Fractures
- 😵 Choking
- 💔 Heart Attack

---

# 🧠 AI Workflow

User Question

↓

Embedding

↓

FAISS Similarity Search

↓

Relevant WHO Documents

↓

Groq Llama 3.3

↓

AI Response

---

# 🛠 Tech Stack

- Python
- Gradio
- LangChain
- FAISS
- HuggingFace Embeddings
- Groq API
- Llama 3.3
- WHO Medical PDFs

---

# 📂 Project Structure

```
MedAssist-AI
│
├── app.py
├── create_vector_db.py
├── requirements.txt
├── README.md
│
├── vector_db/
│
├── uploads/
│
├── data/
│   └── healthcare_pdfs/
│
└── utils/
    ├── rag.py
    ├── prompts.py
    ├── report_analyzer.py
    ├── health_services.py
    └── helpers.py
```

---

# 🚀 Installation

```bash
git clone <repository-url>

cd MedAssist-AI

pip install -r requirements.txt
```

Create the FAISS database

```bash
python create_vector_db.py
```

Run the application

```bash
python app.py
```

---

# 📷 Screenshots

Add screenshots of:

- Home
- Chatbot
- Report Analyzer
- Symptom Checker
- Emergency First Aid

---

# ⚠ Disclaimer

This application is intended for educational purposes only.

Always consult qualified healthcare professionals for diagnosis and treatment.

---

# 👨‍💻 Developer

Developed as an AI-powered Healthcare Assistant using Retrieval-Augmented Generation (RAG).
