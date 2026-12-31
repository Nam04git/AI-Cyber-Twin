import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

genai.configure(api_key=GEMINI_API_KEY)

model = genai.GenerativeModel("gemini-2.5-flash")


# ---------------- AI Cyber Coach ----------------

def ask_ai(question):

    prompt = f"""
You are an expert Cyber Security AI Assistant.

Answer the user's cyber security question clearly.
Give practical and safe advice.
Keep the answer short and easy to understand.

Question:
{question}
"""

    response = model.generate_content(prompt)

    return response.text


# ---------------- AI Phishing Detector ----------------

def detect_phishing(email_text):

    prompt = f"""
You are a Cyber Security Expert.

Analyze the following email.

Tell:
1. Risk Level (Low / Medium / High)
2. Is it phishing?
3. Why?
4. What should the user do?

Email:

{email_text}
"""

    response = model.generate_content(prompt)

    return response.text


# ---------------- AI URL Checker ----------------

def check_url(url):

    prompt = f"""
You are a Cyber Security Expert.

Analyze this website URL.

URL:
{url}

Tell:
1. Is it Safe or Suspicious?
2. Risk Level
3. Why?
4. Should the user visit it?
5. Cyber security advice.
"""

    response = model.generate_content(prompt)

    return response.text