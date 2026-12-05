
import streamlit as st
from google import genai
from google.genai import types
import os
import time
import joblib

# ==========================================
# 1. CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Gemini AI Chatbot",
    page_icon="🤖",
    layout="wide"
)

MODEL_NAME = "gemini-3.5-flash-lite"
MODEL_ROLE = "assistant"
AI_AVATAR_ICON = "🤖"

DATABASE_DIR = "database"
os.makedirs(DATABASE_DIR, exist_ok=True)

# ==========================================
# 2. LOAD GOOGLE API KEY
# ==========================================

API_KEY_FILE = r".googleai_api_key.txt"

try:
    with open(API_KEY_FILE, "r") as f:
        key = f.read().strip()

    if not key:
        st.error("Google API key is empty.")
        st.stop()

    client = genai.Client(api_key=key)

except FileNotFoundError:
    st.error("Google API key file not found.")
    st.stop()

# ==========================================
# 3. DATABASE FUNCTIONS
# ==========================================

PAST_CHATS_FILE = os.path.join(
    DATABASE_DIR, "past_chats_list"
)


def load_past_chats():

    try:
        return joblib.load(PAST_CHATS_FILE)

    except (FileNotFoundError, EOFError):
        return {}


def load_chat(chat_id):

    messages_file = os.path.join(
        DATABASE_DIR, f"{chat_id}_st_messages"
    )

    history_file = os.path.join(
        DATABASE_DIR, f"{chat_id}_gemini_messages"
    )

    try:
        messages = joblib.load(messages_file)
    except (FileNotFoundError, EOFError):
        messages = []

    try:
        history = joblib.load(history_file)
    except (FileNotFoundError, EOFError):
        history = []

    return messages, history


def save_chat(chat_id, messages, history):

    joblib.dump(
        messages,
        os.path.join(
            DATABASE_DIR, f"{chat_id}_st_messages"
        )
    )

    joblib.dump(
        history,
        os.path.join(
            DATABASE_DIR, f"{chat_id}_gemini_messages"
        )
    )


# ==========================================
# 4. SESSION STATE INITIALIZATION
# ==========================================

if "chat_id" not in st.session_state:
    st.session_state.chat_id = str(time.time_ns())

if "messages" not in st.session_state:
    st.session_state.messages = []

if "gemini_history" not in st.session_state:
    st.session_state.gemini_history = []


# ==========================================
# 5. LOAD PREVIOUS CHAT LIST
# ==========================================

past_chats = load_past_chats()

NEW_CHAT = "NEW_CHAT"

# Include current unsaved chat in the options
chat_options = [NEW_CHAT] + list(past_chats.keys())

if st.session_state.chat_id not in past_chats:
    chat_options.append(st.session_state.chat_id)


# ==========================================
# 6. SIDEBAR - CHAT SELECTION
# ==========================================

with st.sidebar:

    st.title("💬 Chat History")

    current_index = chat_options.index(
        st.session_state.chat_id
    )

    selected_chat = st.selectbox(
        "Select Previous Chat",
        options=chat_options,
        index=current_index,
        format_func=lambda x: (
            "➕ New Chat"
            if x == NEW_CHAT
            else past_chats.get(x, "Current Chat")
        )
    )

    if selected_chat == NEW_CHAT:

        st.session_state.chat_id = str(time.time_ns())

        st.session_state.messages = []

        st.session_state.gemini_history = []

        st.rerun()

    elif selected_chat != st.session_state.chat_id:

        st.session_state.chat_id = selected_chat

        (
            st.session_state.messages,
            st.session_state.gemini_history
        ) = load_chat(selected_chat)

        st.rerun()

    st.divider()

    st.caption("Powered by Google Gemini")


# ==========================================
# 7. CREATE GEMINI CONVERSATION HISTORY
# ==========================================

# Convert saved dictionaries into Gemini Content objects.
# Gemini roles must be "user" or "model".

gemini_contents = []

for item in st.session_state.gemini_history:

    gemini_contents.append(
        types.Content(
            role=item["role"],
            parts=[
                types.Part(text=item["content"])
            ]
        )
    )


# ==========================================
# 8. CREATE GEMINI CHAT SESSION
# ==========================================

chat = client.chats.create(
    model=MODEL_NAME,
    history=gemini_contents
)


# ==========================================
# 9. MAIN CHAT INTERFACE
# ==========================================

st.title("🤖 Chat with Google AI - Gemini")

st.caption(
    "Ask questions and continue your previous conversations."
)

# Display previous messages

for message in st.session_state.messages:

    with st.chat_message(
        name=message["role"],
        avatar=message.get("avatar")
    ):

        st.markdown(message["content"])


# ==========================================
# 10. USER INPUT
# ==========================================

if prompt := st.chat_input("Write your message here..."):

    chat_id = st.session_state.chat_id

    # Display user message

    with st.chat_message("user"):

        st.markdown(prompt)

    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    try:

        # ==================================
        # 11. SEND MESSAGE TO GEMINI
        # ==================================

        with st.chat_message(
            name=MODEL_ROLE,
            avatar=AI_AVATAR_ICON
        ):

            with st.spinner("Gemini is thinking..."):

                response = chat.send_message(
                    message=prompt
                )

                response_text = response.text

                if not response_text:
                    raise ValueError(
                        "Gemini returned an empty response."
                    )

                st.markdown(response_text)

        # ==================================
        # 12. UPDATE CHAT HISTORY
        # ==================================

        st.session_state.messages.append({
            "role": MODEL_ROLE,
            "content": response_text,
            "avatar": AI_AVATAR_ICON
        })

        # Store plain Python dictionaries
        # for future conversation restoration.

        st.session_state.gemini_history.extend([
            {
                "role": "user",
                "content": prompt
            },
            {
                "role": "model",
                "content": response_text
            }
        ])

        # ==================================
        # 13. SAVE CHAT TITLE
        # ==================================

        if chat_id not in past_chats:

            past_chats[chat_id] = prompt[:40]

            joblib.dump(
                past_chats,
                PAST_CHATS_FILE
            )

        # ==================================
        # 14. SAVE CHAT DATA
        # ==================================

        save_chat(
            chat_id,
            st.session_state.messages,
            st.session_state.gemini_history
        )

    except Exception as e:

        st.error(f"Gemini API Error: {str(e)}")
