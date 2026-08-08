import gradio as gr

from utils.rag import generate_answer
from utils.report_analyzer import analyze_medical_report
from utils.health_services import (
    check_symptoms,
    emergency_first_aid
)


def chat_with_medassist(question):

    if not question.strip():
        return "⚠️ Please enter a healthcare-related question."

    try:
        answer = generate_answer(question)
        return answer

    except FileNotFoundError:
        return "❌ Vector database not found. Please generate the FAISS database first."

    except ConnectionError:
        return "🌐 Unable to connect to the AI service. Please check your internet connection."

    except Exception:
        return "⚠️ Something went wrong while generating the answer. Please try again."


with gr.Blocks(
    title="MedAssist AI",
    theme=gr.themes.Soft()
) as demo:

    gr.Markdown(
        """
# 🏥 MedAssist AI

### AI-Powered Healthcare Assistant

Ask healthcare-related questions based on official WHO medical documents.

---
"""
    )
    with gr.Tab("🏠 Home"):

        gr.Markdown("""
# 🏥 Welcome to MedAssist AI

## Your AI-Powered Healthcare Companion

MedAssist AI combines Retrieval-Augmented Generation (RAG), Large Language Models, and AI-powered healthcare tools.

---

## 🚀 Quick Overview

- 🤖 **AI Healthcare Chatbot** powered by RAG and WHO medical documents
- 📄 **Medical Report Analyzer** for PDF reports
- 🩺 **AI Symptom Checker** with general health guidance
- 🚨 **Emergency First Aid** for common emergency situations
- 🔍 **Semantic Search** using FAISS Vector Database
- 🧠 **Groq Llama 3.3** for fast AI responses


## 🌟 Available Features

### 💬 AI Healthcare Assistant
Ask healthcare questions using WHO medical documents.

---

### 📄 Medical Report Analyzer
Upload a PDF report and receive an easy-to-understand explanation.

---

### 🩺 AI Symptom Checker
Describe symptoms and receive AI-generated health guidance.

---

### 🚨 Emergency First Aid
Get immediate first-aid instructions for common emergencies.

---

---

# 📊 Project Statistics

| 📌 Feature | 🚀 Status |
|------------|-----------|
| 💬 AI Chatbot | ✅ Available |
| 📄 Report Analyzer | ✅ Available |
| 🩺 Symptom Checker | ✅ Available |
| 🚨 Emergency First Aid | ✅ Available |
| 📚 WHO Documents | 2 PDFs |
| 🧠 LLM | Llama 3.3 70B |
| 🔍 Embeddings | all-MiniLM-L6-v2 |
| ⚡ Vector Database | FAISS |

---


## ⚙️ Technologies Used

- 🐍 Python
- 🎨 Gradio
- 🧠 Groq Llama 3.3
- 📚 LangChain
- 🔍 FAISS Vector Database
- 🤗 HuggingFace Embeddings
- 📄 WHO Medical Documents

---

## ⚠️ Disclaimer

This application is intended for educational purposes only.

It should NOT replace professional medical advice.
    """)

    with gr.Tab("💬 AI Health Assistant"):

        gr.Markdown("## 💬 Ask Medical Questions")

        question = gr.Textbox(
            label="Your Question",
            placeholder="Example: What are the symptoms of hypertension?",
            lines=3
        )

        answer = gr.Textbox(
            label="MedAssist AI Response",
            lines=10
        )

        ask_button = gr.Button(
            "🚀 Ask MedAssist AI",
            variant="primary"
        )

        ask_button.click(
            fn=chat_with_medassist,
            inputs=question,
            outputs=answer
        )
    with gr.Tab("📄 Medical Report Analyzer"):

     gr.Markdown(
        """
## 📄 Medical Report Analyzer

Upload a medical report (PDF) and let MedAssist AI explain it in simple language.
"""
     )
     gr.Markdown(
    """
📌 **Supported File Format**

• PDF Medical Reports

Examples:

- CBC Report
- Blood Test
- Thyroid Profile
- Lipid Profile
- Urine Report
"""
     )


     report_file = gr.File(
        
        label="Upload PDF Report",
        file_types=[".pdf"]
     )

     analyze_button = gr.Button(
        "🔍 Analyze Report",
        variant="primary"
     )

     report_output = gr.Textbox(
        label="Medical Report Analysis",
        lines=12
     )
     analyze_button.click(
      fn=analyze_medical_report,
      inputs=report_file,
      outputs=report_output
     )
    with gr.Tab("🩺 Symptom Checker"):

     gr.Markdown(
        """
## 🩺 AI Symptom Checker

Describe your symptoms and MedAssist AI will provide possible health conditions and general recommendations.

⚠️ This is not a medical diagnosis.
"""
    )

     symptoms = gr.Textbox(
        label="Enter your symptoms",
        placeholder="Example: Fever, headache, sore throat, cough...",
        lines=4
     )

     symptom_button = gr.Button(
        "🩺 Check Symptoms",
        variant="primary"
     )

     symptom_output = gr.Textbox(
        label="AI Assessment",
        lines=14
     )
     symptom_button.click(
       fn=check_symptoms,
       inputs=symptoms,
       outputs=symptom_output
  )
    with gr.Tab("🚨 Emergency First Aid"):

     gr.Markdown(
        """
## 🚨 Emergency First Aid Guide

Select an emergency situation to receive immediate first-aid guidance.

⚠️ This information is for educational purposes only and does not replace professional medical care.
"""
     )

     emergency_type = gr.Dropdown(
        choices=[
            "❤️ CPR",
            "🔥 Burns",
            "🩸 Severe Bleeding",
            "🐍 Snake Bite",
            "⚡ Electric Shock",
            "🦴 Fracture",
            "😵 Choking",
            "💔 Heart Attack"
        ],
        label="Choose an Emergency"
     )

     emergency_button = gr.Button(
        "🚑 Get First Aid",
        variant="primary"
     )

     emergency_output = gr.Textbox(
        label="Emergency First Aid Instructions",
        lines=18
     )
     emergency_button.click(
      fn=emergency_first_aid,
      inputs=emergency_type,
      outputs=emergency_output
    )
    with gr.Tab("ℹ️ About"):

     gr.Markdown("""
# ℹ️ About MedAssist AI

## 🏥 Project Overview

MedAssist AI is an AI-powered healthcare assistant designed to help users access reliable healthcare information using Retrieval-Augmented Generation (RAG).

The system combines WHO healthcare documents with Large Language Models to provide informative and context-aware responses.

---

# 🚀 Features

✅ AI Healthcare Chatbot

✅ Medical Report Analyzer

✅ AI Symptom Checker

✅ Emergency First Aid Guide

---

# ⚙️ Technology Stack

- Python
- Gradio
- LangChain
- FAISS Vector Database
- HuggingFace Embeddings
- Groq API
- Llama 3.3 70B
- WHO Healthcare Documents

---

# 🧠 AI Workflow

User Question

⬇

Embedding Model

⬇

FAISS Similarity Search

⬇

Relevant WHO Documents

⬇

Groq Llama 3.3

⬇

Final AI Response

---

# 👨‍💻 Developer

Developed as an AI-powered Healthcare Assistant project using modern Retrieval-Augmented Generation techniques.

---

# 📄 Version

MedAssist AI v1.0

August 2026

---

# ⚠️ Disclaimer

This application is intended for educational purposes only.

Always consult qualified healthcare professionals for diagnosis and treatment.
""")
     gr.Markdown(
"""
---

<div align="center">

## 🏥 MedAssist AI

AI-Powered Healthcare Assistant

Built using ❤️ Python • Gradio • LangChain • FAISS • HuggingFace • Groq

Version **1.0**

© 2026 MedAssist AI

</div>
"""
)


if __name__ == "__main__":
    demo.launch()