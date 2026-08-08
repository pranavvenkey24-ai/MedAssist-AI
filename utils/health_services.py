from groq import Groq
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Get Groq API Key
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Initialize Groq Client
client = Groq(
    api_key=GROQ_API_KEY
)


def check_symptoms(symptoms):
    """
    Analyze user symptoms using Groq AI.
    """

    if not symptoms.strip():
        return "⚠️ Please enter your symptoms."

    prompt = f"""
You are MedAssist AI, an experienced healthcare assistant.

The user has reported these symptoms:

{symptoms}

Your task is to provide GENERAL HEALTH INFORMATION ONLY.

DO NOT diagnose diseases.
DO NOT claim certainty.
DO NOT prescribe medicines.
Always encourage consulting a qualified healthcare professional.

Respond EXACTLY in the following format.

## 🩺 Possible Health Conditions
- Mention 3 to 5 possible conditions.
- Clearly state these are only possibilities.

## 💊 Self-Care Recommendations
- Give practical home-care advice.
- Mention hydration, rest, nutrition, etc. whenever appropriate.

## 🚨 Warning Signs
- Mention symptoms that require immediate emergency medical attention.

## 👨‍⚕️ When to Visit a Doctor
- Explain when professional medical consultation is recommended.

## ⚠️ Medical Disclaimer
- Clearly state that this is NOT a medical diagnosis.
- Advise the user to consult a licensed healthcare professional.
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2
    )

    return response.choices[0].message.content

def emergency_first_aid(emergency):
    """
    Generate emergency first aid instructions using Groq AI.
    """

    prompt = f"""
You are MedAssist AI, an emergency first-aid assistant.

The emergency situation is:

{emergency}

Provide the response EXACTLY in the following format.

## 🚑 Immediate First Aid
Explain step-by-step what should be done immediately.

## ❌ What NOT To Do
List common mistakes people should avoid.

## 📞 When to Call Emergency Services
Explain when immediate medical help is required.

## 🏥 Hospital Advice
Mention whether the patient should visit a hospital after first aid.

## ⚠️ Medical Disclaimer
State that these are only first-aid guidelines and professional medical care should always be sought.
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2
    )

    return response.choices[0].message.content