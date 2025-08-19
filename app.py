import os
import streamlit as st
from typing import List, Dict
from openai import OpenAI

# ---------------------------
# Helpers
# ---------------------------

def get_system_prompt(style: str, clean_only: bool, brevity: str) -> str:
    style_line = ""
    if style and style != "Surprise me":
        style_line = f" Style: {style}."
    cleanliness = " Keep it clean, friendly, and inclusive." if clean_only else ""
    brevity_map = {
        "Short": " Keep it brief (1-2 sentences).",
        "Medium": " Keep it concise (up to 4 sentences).",
        "Long": " You may elaborate a bit (up to 8 sentences)."
    }
    brevity_line = brevity_map.get(brevity, "")
    return (
        "You are a helpful assistant that specializes in telling funny, audience-friendly jokes."
        f"{style_line}{cleanliness}{brevity_line} Avoid hate, harassment, or explicit content."
        " If asked for multiple jokes, separate them on new lines."
    )

def ensure_session_state():
    if "messages" not in st.session_state:
        st.session_state.messages: List[Dict[str, str]] = []
    if "model" not in st.session_state:
        st.session_state.model = "gpt-4"
    if "temperature" not in st.session_state:
        st.session_state.temperature = 0.8
    if "style" not in st.session_state:
        st.session_state.style = "Surprise me"
    if "clean_only" not in st.session_state:
        st.session_state.clean_only = True
    if "brevity" not in st.session_state:
        st.session_state.brevity = "Short"

def generate_reply(system_prompt: str, conversation: List[Dict[str, str]], model: str, temperature: float) -> str:
    client = OpenAI()
    # Optionally trim history to keep it lightweight
    max_messages = 12
    recent_conv = conversation[-max_messages:] if len(conversation) > max_messages else conversation
    response = client.chat.completions.create(
        model=model,
        temperature=temperature,
        messages=[{"role": "system", "content": system_prompt}] + recent_conv
    )
    return response.choices[0].message.content

def set_api_key_from_sidebar():
    key_input = st.sidebar.text_input("OpenAI API Key", type="password", help="Your key is used only in this session.")
    if key_input:
        os.environ["OPENAI_API_KEY"] = key_input

# ---------------------------
# UI
# ---------------------------

st.set_page_config(page_title="Jokester Bot", page_icon="🎭")
st.title("🎭 Jokester Bot")
st.caption("A friendly chatbot that tells jokes on demand.")

ensure_session_state()
set_api_key_from_sidebar()

with st.sidebar:
    st.subheader("Settings")
    model = st.selectbox("Model", options=["gpt-4", "gpt-3.5-turbo"], index=0, help="gpt-4 gives higher quality jokes.")
    st.session_state.model = model

    temp = st.slider("Creativity (temperature)", min_value=0.0, max_value=1.0, value=st.session_state.temperature, step=0.1)
    st.session_state.temperature = temp

    style = st.selectbox(
        "Joke style",
        ["Surprise me", "Dad joke", "One-liner", "Pun", "Knock-knock", "Geeky/Programmer", "Animal", "Observational"],
        index=0
    )
    st.session_state.style = style

    brevity = st.radio("Length", ["Short", "Medium", "Long"], index=["Short", "Medium", "Long"].index(st.session_state.brevity))
    st.session_state.brevity = brevity

    clean_only = st.checkbox("Keep it clean", value=st.session_state.clean_only)
    st.session_state.clean_only = clean_only

    st.markdown("---")
    if st.button("Clear chat"):
        st.session_state.messages = []
        st.experimental_rerun()

# Warn if API key is missing
if not os.environ.get("OPENAI_API_KEY"):
    st.warning("Add your OpenAI API key in the sidebar to start chatting.")

# Chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# Chat input
user_input = st.chat_input("Ask for a joke or a topic...")
if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.write(user_input)

    try:
        system_prompt = get_system_prompt(
            style=st.session_state.style,
            clean_only=st.session_state.clean_only,
            brevity=st.session_state.brevity
        )
        reply = generate_reply(
            system_prompt=system_prompt,
            conversation=st.session_state.messages,
            model=st.session_state.model,
            temperature=st.session_state.temperature
        )
        st.session_state.messages.append({"role": "assistant", "content": reply})
        with st.chat_message("assistant"):
            st.write(reply)
    except Exception as e:
        st.error(f"Error generating joke: {e}")