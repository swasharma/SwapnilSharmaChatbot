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

# ---------------------------------------------------------------------------
# Sidebar — settings
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("⚙️ Settings")

    # API key: prefer env-var, fall back to sidebar input
    api_key = os.getenv("GOOGLE_API_KEY", "")
    api_key_input = st.text_input(
        "Google Gemini API Key",
        value=api_key,
        type="password",
        placeholder="AIza...",
        help="Get a free key at https://aistudio.google.com/apikey",
    )
    if api_key_input:
        api_key = api_key_input

    model_name = st.selectbox(
        "Model",
        options=["gemini-3.8-flash", "gemini-2.5-flash", "gemini-2.5-pro"],
        index=0,
    )

    temperature = st.slider(
        "Temperature",
        min_value=0.0,
        max_value=2.0,
        value=0.7,
        step=0.1,
        help="Higher values make output more random; lower values more deterministic.",
    )

    system_prompt = st.text_area(
        "System prompt",
        value="You are a helpful, friendly AI assistant.",
        height=100,
    )

    if st.button("🗑️ Clear chat"):
        st.session_state.messages = []
        st.rerun()

# ---------------------------------------------------------------------------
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
