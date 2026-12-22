"""
Streamlit Chatbot powered by Google Gemini (Free) — REST API version
Run with: streamlit run chatbot.py
"""

import os
from pathlib import Path

import requests
import streamlit as st
from dotenv import load_dotenv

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

    api_key = os.getenv("GOOGLE_API_KEY", "")
    api_key_input = st.text_input(
        "Google Gemini API Key",
        value=api_key,
        type="password",
        placeholder="Your API key...",
        help="Get a free key at https://aistudio.google.com/apikey",
    )
    if api_key_input:
        api_key = api_key_input

    model_name = st.selectbox(
        "Model",
        options=["gemini-3.5-flash-lite", "gemini-3.8-flash"],
        index=0,
    )

    temperature = st.slider(
        "Temperature",
        min_value=0.0,
        max_value=2.0,
        value=0.7,
        step=0.1,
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
# Gemini REST API call
# ---------------------------------------------------------------------------
def call_gemini(api_key, model, messages, system_prompt, temperature):
    """Call Gemini API via REST endpoint."""
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}"
        f":generateContent?key={api_key}"
    )

    # Build contents in Gemini format
    contents = []
    for msg in messages:
        role = "user" if msg["role"] == "user" else "model"
        contents.append({"role": role, "parts": [{"text": msg["content"]}]})

    payload = {
        "contents": contents,
        "systemInstruction": {"parts": [{"text": system_prompt}]},
        "generationConfig": {"temperature": temperature},
    }

    resp = requests.post(url, json=payload, timeout=60)

    if resp.status_code != 200:
        error_msg = resp.json().get("error", {}).get("message", resp.text)
        raise Exception(f"{resp.status_code} — {error_msg}")

    data = resp.json()
    return data["candidates"][0]["content"]["parts"][0]["text"]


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

    # Get assistant response
    with st.chat_message("assistant"):
        try:
            with st.spinner("Thinking..."):
                full_response = call_gemini(
                    api_key,
                    model_name,
                    st.session_state.messages,
                    system_prompt,
                    temperature,
                )
            st.markdown(full_response)
        except Exception as e:
            full_response = f"⚠️ Error: {e}"
            st.error(full_response)

    # Persist assistant reply
    st.session_state.messages.append({"role": "assistant", "content": full_response})
