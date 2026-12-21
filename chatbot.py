"""
Streamlit Chatbot powered by Google Gemini (Free)
Run with: streamlit run chatbot.py
"""

import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
import google.generativeai as genai

# Load .env from the same directory as this script
env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=env_path)

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(page_title="AI Chatbot", page_icon="🤖", layout="centered")
st.title("🤖 AI Chatbot")
st.caption("Powered by Google Gemini (Free) — ask me anything!")
api_key = os.getenv("GOOGLE_API_KEY")
# Session state — chat history
# ---------------------------------------------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []

# ---------------------------------------------------------------------------
# Render existing messages
# ---------------------------------------------------------------------------
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ---------------------------------------------------------------------------
# Handle new user input
# ---------------------------------------------------------------------------
if prompt := st.chat_input("Type your message…"):
    if not api_key:
        st.error(
            "Please provide a Google Gemini API key in the sidebar or `.env` file. "
            "Get a free key at https://aistudio.google.com/apikey"
        )
        st.stop()

    # Show user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Build chat history for Gemini
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(
        model_name=model_name,
        system_instruction=system_prompt,
        generation_config=genai.types.GenerationConfig(temperature=temperature),
    )

    # Convert history to Gemini format
    gemini_history = []
    for msg in st.session_state.messages[:-1]:  # exclude the latest user msg
        role = "user" if msg["role"] == "user" else "model"
        gemini_history.append({"role": role, "parts": [msg["content"]]})

    chat = model.start_chat(history=gemini_history)

    # Get the assistant response
    with st.chat_message("assistant"):
        try:
            with st.spinner("Thinking..."):
                response = chat.send_message(prompt)
            full_response = response.text
            st.markdown(full_response)
        except Exception as e:
            full_response = f"⚠️ Error: {e}"
            st.error(full_response)

    # Persist assistant reply
    st.session_state.messages.append({"role": "assistant", "content": full_response})
