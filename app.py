import gradio as gr
import requests

from utils.rag import generate_answer
from utils.report_analyzer import analyze_medical_report
from utils.health_services import (
    check_symptoms,
    emergency_first_aid
)


# ============================================================
# BACKEND CONFIGURATION
# ============================================================

BACKEND_URL = "http://127.0.0.1:8000"


# ============================================================
# USER REGISTRATION
# ============================================================

def register_user(name, email, password):

    if not name.strip() or not email.strip() or not password.strip():
        return "⚠️ Please fill in all fields."

    if len(password) < 6:
        return "⚠️ Password must contain at least 6 characters."

    try:

        response = requests.post(
            f"{BACKEND_URL}/register",
            json={
                "name": name,
                "email": email,
                "password": password
            },
            timeout=10
        )

        if response.status_code == 200:

            return (
                "✅ Registration successful! "
                "You can now login."
            )

        try:
            detail = response.json().get(
                "detail",
                "Registration failed."
            )
        except Exception:
            detail = "Registration failed."

        return f"❌ {detail}"

    except requests.exceptions.ConnectionError:

        return (
            "🌐 Unable to connect to MedAssist backend. "
            "Please make sure FastAPI is running."
        )

    except Exception as e:

        return f"⚠️ Registration error: {str(e)}"


# ============================================================
# USER LOGIN
# ============================================================

def login_user(email, password):

    if not email.strip() or not password.strip():

        return (
            "⚠️ Please enter your email and password.",
            None,
            gr.Column(visible=True),
            gr.Column(visible=False)
        )

    try:

        response = requests.post(
            f"{BACKEND_URL}/login",
            json={
                "email": email,
                "password": password
            },
            timeout=10
        )

        if response.status_code == 200:

            data = response.json()

            token = data.get("access_token")

            user = data.get("user", {})

            name = user.get(
                "name",
                "User"
            )

            return (
                f"✅ Login successful! Welcome, {name}!",
                token,
                gr.Column(visible=False),
                gr.Column(visible=True)
            )

        try:

            detail = response.json().get(
                "detail",
                "Invalid email or password."
            )

        except Exception:

            detail = "Invalid email or password."

        return (
            f"❌ {detail}",
            None,
            gr.Column(visible=True),
            gr.Column(visible=False)
        )

    except requests.exceptions.ConnectionError:

        return (
            "🌐 Unable to connect to MedAssist backend. "
            "Please start FastAPI first.",
            None,
            gr.Column(visible=True),
            gr.Column(visible=False)
        )

    except Exception as e:

        return (
            f"⚠️ Login error: {str(e)}",
            None,
            gr.Column(visible=True),
            gr.Column(visible=False)
        )


# ============================================================
# LOGOUT
# ============================================================

def logout_user():

    return (
        "👋 You have been logged out.",
        None,
        gr.Column(visible=True),
        gr.Column(visible=False)
    )


# ============================================================
# AI HEALTH ASSISTANT + CHAT STORAGE
# ============================================================

def chat_with_medassist(question, token):

    if not token:

        return "🔐 Please login to use MedAssist AI."

    if not question.strip():

        return (
            "⚠️ Please enter a healthcare-related question."
        )

    try:

        # ----------------------------------------------------
        # STEP 1: Generate AI answer using RAG
        # ----------------------------------------------------

        answer = generate_answer(question)

        # ----------------------------------------------------
        # STEP 2: Save conversation in database
        # ----------------------------------------------------

        try:

            save_response = requests.post(
                f"{BACKEND_URL}/chat/save",

                params={
                    "question": question,
                    "answer": answer
                },

                headers={
                    "Authorization": f"Bearer {token}"
                },

                timeout=10
            )

            if save_response.status_code != 200:

                print(
                    "⚠️ Chat save failed:",
                    save_response.text
                )

        except Exception as save_error:

            # Don't prevent the user from receiving
            # the AI answer if database saving fails.

            print(
                f"⚠️ Chat could not be saved: {save_error}"
            )

        # ----------------------------------------------------
        # STEP 3: Return AI response to user
        # ----------------------------------------------------

        return answer

    except FileNotFoundError:

        return (
            "❌ Vector database not found. "
            "Please generate the FAISS database first."
        )

    except ConnectionError:

        return (
            "🌐 Unable to connect to the AI service. "
            "Please check your internet connection."
        )

    except Exception as e:

        print(
            f"Chat generation error: {e}"
        )

        return (
            "⚠️ Something went wrong while generating "
            "the answer. Please try again."
        )


# ============================================================
# CHAT HISTORY
# ============================================================

def get_chat_history(token):

    if not token:

        return (
            "🔐 Please login to view your chat history."
        )

    try:

        response = requests.get(
            f"{BACKEND_URL}/chat/history",

            headers={
                "Authorization": f"Bearer {token}"
            },

            timeout=10
        )

        if response.status_code != 200:

            return (
                "❌ Unable to retrieve chat history."
            )

        data = response.json()

        history = data.get(
            "history",
            []
        )

        if not history:

            return (
                "📭 No chat history found.\n\n"
                "Start chatting with MedAssist AI "
                "to create your history."
            )

        output = "## 📜 Your Chat History\n\n"

        for chat in history:

            created_at = chat.get(
                "created_at",
                "Unknown time"
            )

            question = chat.get(
                "question",
                ""
            )

            answer = chat.get(
                "answer",
                ""
            )

            output += f"""
### 🕐 {created_at}

**👤 You:**

{question}

**🤖 MedAssist AI:**

{answer}

---

"""

        return output

    except requests.exceptions.ConnectionError:

        return (
            "🌐 Unable to connect to the backend. "
            "Please make sure FastAPI is running."
        )

    except Exception as e:

        return (
            f"⚠️ Error loading history: {str(e)}"
        )


# ============================================================
# MEDICAL REPORT ANALYZER
# ============================================================

def analyze_report_authenticated(file, token):

    if not token:

        return (
            "🔐 Please login to analyze a medical report."
        )

    if file is None:

        return (
            "⚠️ Please upload a PDF medical report."
        )

    try:

        return analyze_medical_report(file)

    except Exception as e:

        return (
            f"⚠️ Unable to analyze the report: {str(e)}"
        )


# ============================================================
# SYMPTOM CHECKER
# ============================================================

def check_symptoms_authenticated(symptoms, token):

    if not token:

        return (
            "🔐 Please login to use the symptom checker."
        )

    if not symptoms.strip():

        return (
            "⚠️ Please enter your symptoms."
        )

    try:

        return check_symptoms(symptoms)

    except Exception as e:

        return (
            f"⚠️ Unable to analyze symptoms: {str(e)}"
        )


# ============================================================
# EMERGENCY FIRST AID
# ============================================================

def emergency_first_aid_authenticated(
    emergency,
    token
):

    if not token:

        return (
            "🔐 Please login to access "
            "emergency first-aid guidance."
        )

    if not emergency:

        return (
            "⚠️ Please select an emergency."
        )

    try:

        return emergency_first_aid(
            emergency
        )

    except Exception as e:

        return (
            f"⚠️ Unable to provide first-aid "
            f"guidance: {str(e)}"
        )


# ============================================================
# GRADIO APPLICATION
# ============================================================

with gr.Blocks(
    title="MedAssist AI"
) as demo:

    # --------------------------------------------------------
    # Stores JWT access token for current session
    # --------------------------------------------------------

    token_state = gr.State(
        value=None
    )


    # ========================================================
    # AUTHENTICATION PANEL
    # ========================================================

    with gr.Column(
        visible=True
    ) as auth_panel:

        gr.Markdown(
            """
# 🏥 MedAssist AI

### AI-Powered Healthcare Assistant

Please login or create an account to continue.
"""
        )

        # ----------------------------------------------------
        # LOGIN
        # ----------------------------------------------------

        with gr.Tab("🔐 Login"):

            login_email = gr.Textbox(
                label="Email",
                placeholder="Enter your email"
            )

            login_password = gr.Textbox(
                label="Password",
                placeholder="Enter your password",
                type="password"
            )

            login_button = gr.Button(
                "🔐 Login",
                variant="primary"
            )

            login_status = gr.Markdown()


        # ----------------------------------------------------
        # REGISTER
        # ----------------------------------------------------

        with gr.Tab("📝 Register"):

            register_name = gr.Textbox(
                label="Name",
                placeholder="Enter your name"
            )

            register_email = gr.Textbox(
                label="Email",
                placeholder="Enter your email"
            )

            register_password = gr.Textbox(
                label="Password",
                placeholder="Create a password",
                type="password"
            )

            register_button = gr.Button(
                "📝 Create Account",
                variant="primary"
            )

            register_status = gr.Markdown()

            register_button.click(
                fn=register_user,

                inputs=[
                    register_name,
                    register_email,
                    register_password
                ],

                outputs=register_status
            )


    # ========================================================
    # MAIN APPLICATION PANEL
    # ========================================================

    with gr.Column(
        visible=False
    ) as app_panel:

        gr.Markdown(
            """
# 🏥 MedAssist AI

### AI-Powered Healthcare Assistant

Welcome to your AI-powered healthcare companion.
"""
        )


        # ====================================================
        # LOGOUT
        # ====================================================

        with gr.Row():

            logout_button = gr.Button(
                "🚪 Logout",
                variant="secondary"
            )

            logout_status = gr.Markdown()


        # ====================================================
        # HOME
        # ====================================================

        with gr.Tab("🏠 Home"):

            gr.Markdown(
                """
# 🏥 Welcome to MedAssist AI

## Your AI-Powered Healthcare Companion

MedAssist AI combines Retrieval-Augmented Generation
(RAG), Large Language Models, and AI-powered
healthcare tools.

---

## 🚀 Quick Overview

- 🤖 **AI Healthcare Chatbot**
- 📄 **Medical Report Analyzer**
- 🩺 **AI Symptom Checker**
- 🚨 **Emergency First Aid**
- 🔍 **FAISS Semantic Search**
- 🧠 **Groq Llama 3.3**
- 🔐 **JWT User Authentication**
- 📜 **Personal Chat History**

---

## 🌟 Available Features

### 💬 AI Healthcare Assistant

Ask healthcare-related questions using the
healthcare knowledge base.

---

### 📄 Medical Report Analyzer

Upload a PDF medical report and receive
an easy-to-understand explanation.

---

### 🩺 AI Symptom Checker

Describe your symptoms and receive
general health guidance.

---

### 🚨 Emergency First Aid

Get first-aid instructions for common
emergency situations.

---

### 📜 Personal Chat History

Your AI conversations are saved to your
account and can be retrieved after login.

---

## ⚠️ Disclaimer

This application is intended for educational
purposes only.

It should NOT replace professional medical advice.
"""
            )


        # ====================================================
        # AI HEALTH ASSISTANT
        # ====================================================

        with gr.Tab("💬 AI Health Assistant"):

            gr.Markdown(
                """
## 💬 Ask Medical Questions

Ask a healthcare-related question and
MedAssist AI will retrieve relevant
information from the knowledge base.
"""
            )

            question = gr.Textbox(
                label="Your Question",

                placeholder=(
                    "Example: What are the symptoms "
                    "of hypertension?"
                ),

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

                inputs=[
                    question,
                    token_state
                ],

                outputs=answer
            )


        # ====================================================
        # CHAT HISTORY
        # ====================================================

        with gr.Tab("📜 Chat History"):

            gr.Markdown(
                """
## 📜 Your Chat History

Your previous conversations with MedAssist AI
are stored and associated with your account.

Only your own conversations are retrieved.
"""
            )

            history_button = gr.Button(
                "🔄 Load Chat History",
                variant="primary"
            )

            history_output = gr.Markdown(
                """
Click **Load Chat History** to view
your previous conversations.
"""
            )

            history_button.click(
                fn=get_chat_history,

                inputs=token_state,

                outputs=history_output
            )


        # ====================================================
        # MEDICAL REPORT ANALYZER
        # ====================================================

        with gr.Tab("📄 Medical Report Analyzer"):

            gr.Markdown(
                """
## 📄 Medical Report Analyzer

Upload a medical report (PDF) and let
MedAssist AI explain it in simple language.

### 📌 Supported File Format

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

                file_types=[
                    ".pdf"
                ]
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
                fn=analyze_report_authenticated,

                inputs=[
                    report_file,
                    token_state
                ],

                outputs=report_output
            )


        # ====================================================
        # SYMPTOM CHECKER
        # ====================================================

        with gr.Tab("🩺 Symptom Checker"):

            gr.Markdown(
                """
## 🩺 AI Symptom Checker

Describe your symptoms and MedAssist AI
will provide possible health conditions
and general recommendations.

⚠️ This is not a medical diagnosis.
"""
            )

            symptoms = gr.Textbox(
                label="Enter your symptoms",

                placeholder=(
                    "Example: Fever, headache, "
                    "sore throat, cough..."
                ),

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
                fn=check_symptoms_authenticated,

                inputs=[
                    symptoms,
                    token_state
                ],

                outputs=symptom_output
            )


        # ====================================================
        # EMERGENCY FIRST AID
        # ====================================================

        with gr.Tab("🚨 Emergency First Aid"):

            gr.Markdown(
                """
## 🚨 Emergency First Aid Guide

Select an emergency situation to receive
immediate first-aid guidance.

⚠️ This information is for educational
purposes only and does not replace
professional medical care.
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
                fn=emergency_first_aid_authenticated,

                inputs=[
                    emergency_type,
                    token_state
                ],

                outputs=emergency_output
            )


        # ====================================================
        # ABOUT
        # ====================================================

        with gr.Tab("ℹ️ About"):

            gr.Markdown(
                """
# ℹ️ About MedAssist AI

## 🏥 Project Overview

MedAssist AI is an AI-powered healthcare
assistant designed to help users access
healthcare information using
Retrieval-Augmented Generation (RAG).

The system combines healthcare documents
with Large Language Models to provide
informative and context-aware responses.

---

# 🚀 Features

✅ AI Healthcare Chatbot

✅ Medical Report Analyzer

✅ AI Symptom Checker

✅ Emergency First Aid Guide

✅ User Authentication

✅ JWT Authentication

✅ Personal Chat History

---

# ⚙️ Technology Stack

- Python
- Gradio
- FastAPI
- SQLAlchemy
- SQLite
- JWT Authentication
- LangChain
- FAISS Vector Database
- HuggingFace Embeddings
- Groq API
- Llama 3.3
- Healthcare Documents

---

# 🧠 AI Workflow

User Question

⬇

Embedding Model

⬇

FAISS Similarity Search

⬇

Relevant Healthcare Documents

⬇

Groq Llama 3.3

⬇

Final AI Response

⬇

Save Conversation

⬇

SQLite Database

---

# 🔐 Authentication Workflow

User Registration

⬇

FastAPI Backend

⬇

Password Hashing

⬇

SQLite Database

⬇

Login

⬇

JWT Access Token

⬇

Authenticated Session

---

# 📜 Chat History Workflow

User Question

⬇

RAG Pipeline

⬇

AI Response

⬇

POST /chat/save

⬇

chat_messages Table

⬇

GET /chat/history

⬇

Personal Chat History

---

# ⚠️ Disclaimer

This application is intended for
educational purposes only.

It should NOT replace professional
medical advice.

---

## 🏥 MedAssist AI

AI-Powered Healthcare Assistant

Built using ❤️ Python • Gradio • FastAPI
• LangChain • FAISS • HuggingFace • Groq

Version **1.2**

© 2026 MedAssist AI
"""
            )


    # ========================================================
    # LOGIN EVENT
    # ========================================================

    login_button.click(
        fn=login_user,

        inputs=[
            login_email,
            login_password
        ],

        outputs=[
            login_status,
            token_state,
            auth_panel,
            app_panel
        ]
    )


    # ========================================================
    # LOGOUT EVENT
    # ========================================================

    logout_button.click(
        fn=logout_user,

        outputs=[
            logout_status,
            token_state,
            auth_panel,
            app_panel
        ]
    )


# ============================================================
# LAUNCH
# ============================================================

if __name__ == "__main__":

    demo.launch(
        theme=gr.themes.Soft()
    )