
import streamlit as st
import uuid
import sqlite3
import json

from pathlib import Path
from datetime import datetime

from langchain_core.messages import (
    HumanMessage,
    AIMessage,
    messages_to_dict,
    messages_from_dict
)

import agent as support_agent


st.set_page_config(
    page_title="CloudSync AI Support",
    layout="wide",
    initial_sidebar_state="expanded"
)


DB_PATH = Path(__file__).resolve().parent / "tickets.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def initialize_chat_database():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS chat_sessions (
                chat_id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                messages_json TEXT NOT NULL,
                agent_messages_json TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)


def save_chat(chat_id, chat):
    now = datetime.now().isoformat(timespec="seconds")

    messages_json = json.dumps(chat["messages"])

    agent_messages_json = json.dumps(
        messages_to_dict(chat["agent_messages"])
    )

    with get_connection() as conn:
        conn.execute("""
            INSERT INTO chat_sessions (
                chat_id,
                title,
                messages_json,
                agent_messages_json,
                created_at,
                updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?)

            ON CONFLICT(chat_id)
            DO UPDATE SET
                title = excluded.title,
                messages_json = excluded.messages_json,
                agent_messages_json = excluded.agent_messages_json,
                updated_at = excluded.updated_at
        """, (
            chat_id,
            chat["title"],
            messages_json,
            agent_messages_json,
            chat.get("created_at", now),
            now
        ))


def load_chats():
    sessions = {}

    with get_connection() as conn:
        rows = conn.execute("""
            SELECT
                chat_id,
                title,
                messages_json,
                agent_messages_json,
                created_at
            FROM chat_sessions
            ORDER BY updated_at DESC
        """).fetchall()

    for row in rows:
        chat_id, title, messages_json, agent_json, created_at = row

        try:
            sessions[chat_id] = {
                "title": title,
                "messages": json.loads(messages_json),
                "agent_messages": messages_from_dict(
                    json.loads(agent_json)
                ),
                "created_at": created_at
            }
        except (ValueError, TypeError, KeyError):
            continue

    return sessions


def chat_matches_search(chat, query):
    if not query:
        return True

    query = query.lower()

    if query in chat["title"].lower():
        return True

    for message in chat["messages"]:
        content = str(message.get("content", ""))

        if query in content.lower():
            return True

    return False


initialize_chat_database()


st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&family=Outfit:wght@400;500;600;700&display=swap');

:root {
    --navy-950: #030C33;
    --navy-900: #041043;
    --navy-800: #0D2048;
    --card-top: #1C3C7C;
    --card-bottom: #0F2554;
    --card-border: rgba(96, 165, 250, 0.22);
    --blue-500: #1E6BFF;
    --blue-700: #0B3FD9;
    --muted: #9FB1CC;
}

@keyframes fadeUp {
    from { opacity: 0; transform: translateY(20px); }
    to   { opacity: 1; transform: translateY(0); }
}

@keyframes popIn {
    from { opacity: 0; transform: translateY(14px) scale(0.98); }
    to   { opacity: 1; transform: translateY(0) scale(1); }
}

@keyframes floatGlow {
    0%, 100% { transform: translate(0, 0) scale(1); }
    50%      { transform: translate(-30px, 20px) scale(1.08); }
}

@keyframes clickPulse {
    0%   { box-shadow: 0 0 0 0 rgba(30, 107, 255, 0.7); }
    100% { box-shadow: 0 0 0 16px rgba(30, 107, 255, 0); }
}

@keyframes dotPulse {
    0%, 100% { box-shadow: 0 0 0 0 rgba(52, 211, 153, 0.6); }
    50%      { box-shadow: 0 0 0 7px rgba(52, 211, 153, 0); }
}

@keyframes ticketGlow {
    0%, 100% { box-shadow: 0 0 0 0 rgba(234, 179, 8, 0.35); }
    50%      { box-shadow: 0 0 0 10px rgba(234, 179, 8, 0); }
}

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: var(--navy-900);
    color: #E5E7EB;
}

[data-testid="stHeader"] {
    background: transparent;
}

[data-testid="stMainBlockContainer"] {
    padding-bottom: 7rem;
}

h1, h2, h3, h4 {
    font-family: 'Outfit', sans-serif !important;
    color: #F8FAFC !important;
    letter-spacing: -0.01em;
}

h4 {
    font-weight: 500 !important;
    animation: fadeUp 0.6s ease both;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, var(--navy-900), var(--navy-950));
    border-right: 1px solid var(--card-border);
}

[data-testid="stSidebar"] * {
    color: #e7edf7;
}

.brand {
    font-family: 'Outfit', sans-serif;
    font-size: 28px;
    font-weight: 700;
    color: white;
    letter-spacing: -0.5px;
    margin-bottom: 4px;
}

.brand span {
    color: #60a5fa;
}

.sidebar-caption {
    color: #98a8bf;
    font-size: 12px;
    letter-spacing: 0.12em;
    margin-bottom: 28px;
}

.sidebar-heading {
    color: #8191a8;
    font-family: 'Outfit', sans-serif;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 1.5px;
    margin: 25px 0 10px 0;
}

[data-testid="stSidebar"] .stButton button {
    background: rgba(255, 255, 255, 0.04);
    color: #dce5f2;
    border: 1px solid var(--card-border);
    border-radius: 14px;
    justify-content: flex-start;
    text-align: left;
    padding: 10px 14px;
    font-size: 13px;
    transition: transform 0.2s ease, background 0.2s ease,
                border-color 0.2s ease, box-shadow 0.2s ease;
}

[data-testid="stSidebar"] .stButton button p {
    text-align: left;
}

[data-testid="stSidebar"] .stButton button:hover {
    background: linear-gradient(160deg, var(--card-top), var(--card-bottom));
    border-color: #3B82F6;
    transform: translateX(5px);
    box-shadow: 0 8px 20px rgba(30, 107, 255, 0.25);
}

[data-testid="stSidebar"] .stButton button:active {
    transform: translateX(2px) scale(0.97);
}

[data-testid="stSidebar"] [data-testid="stBaseButton-primary"] {
    justify-content: center;
    background: linear-gradient(180deg, var(--blue-500), var(--blue-700));
    border: none;
    border-radius: 999px;
    padding: 11px 18px;
    font-family: 'Outfit', sans-serif;
    font-weight: 500;
    letter-spacing: 0.02em;
    box-shadow: 0 8px 22px rgba(30, 107, 255, 0.45);
}

[data-testid="stSidebar"] [data-testid="stBaseButton-primary"] p {
    text-align: center;
    color: #FFFFFF;
}

[data-testid="stSidebar"] [data-testid="stBaseButton-primary"]:hover {
    background: linear-gradient(180deg, var(--blue-500), var(--blue-700));
    transform: translateY(-3px);
    box-shadow: 0 14px 30px rgba(30, 107, 255, 0.6);
    filter: brightness(1.08);
}

[data-testid="stSidebar"] [data-testid="stBaseButton-primary"]:active {
    transform: translateY(1px) scale(0.94);
    box-shadow: none;
}

[data-testid="stSidebar"] [data-testid="stBaseButton-primary"]:focus:not(:active) {
    animation: clickPulse 0.6s ease-out;
}

[data-testid="stSidebar"] hr {
    border-color: rgba(96, 165, 250, 0.18);
}

.info-line {
    display: flex;
    align-items: center;
    gap: 10px;
    font-size: 12px;
    line-height: 2;
    color: #aab8ca;
}

.info-line::before {
    content: "";
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: #60a5fa;
    flex-shrink: 0;
}

.help-box {
    background: linear-gradient(160deg, var(--card-top), var(--card-bottom));
    border: 1px solid var(--card-border);
    padding: 16px;
    border-radius: 16px;
    transition: transform 0.25s ease, box-shadow 0.25s ease;
}

.help-box:hover {
    transform: translateY(-3px);
    box-shadow: 0 12px 26px rgba(30, 107, 255, 0.25);
}

.help-title {
    font-family: 'Outfit', sans-serif;
    font-size: 14px;
    font-weight: 600;
    color: white;
}

.help-text {
    font-size: 12px;
    color: #aab8ca;
    margin-top: 5px;
    line-height: 1.5;
}

.main-header {
    position: relative;
    overflow: hidden;
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 30px 34px;
    margin-bottom: 30px;
    border-radius: 24px;
    border: 1px solid var(--card-border);
    background:
        radial-gradient(circle at 82% 18%, rgba(56, 189, 248, 0.35), transparent 42%),
        repeating-radial-gradient(circle at 90% 10%, rgba(255, 255, 255, 0.05) 0 1px, transparent 1px 46px),
        linear-gradient(135deg, #0B3FD0 0%, #082A85 50%, #041043 100%);
    animation: fadeUp 0.6s ease both;
}

.main-header::before {
    content: "";
    position: absolute;
    width: 300px;
    height: 300px;
    right: 4%;
    top: -40%;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(96, 165, 250, 0.35), transparent 65%);
    filter: blur(26px);
    animation: floatGlow 9s ease-in-out infinite;
    pointer-events: none;
}

.header-text {
    position: relative;
    z-index: 2;
}

.header-title {
    font-family: 'Outfit', sans-serif;
    color: #FFFFFF;
    font-size: 30px;
    font-weight: 600;
    letter-spacing: -0.5px;
}

.header-sub {
    color: #DCE7FF;
    font-weight: 300;
    font-size: 14px;
    margin-top: 6px;
}

.online-status {
    position: relative;
    z-index: 2;
    display: flex;
    align-items: center;
    gap: 10px;
    background: rgba(255, 255, 255, 0.08);
    border: 1px solid rgba(255, 255, 255, 0.4);
    color: #FFFFFF;
    padding: 8px 18px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 0.04em;
}

.online-status::before {
    content: "";
    width: 9px;
    height: 9px;
    border-radius: 50%;
    background: #34D399;
    animation: dotPulse 2s ease-in-out infinite;
}

.welcome {
    text-align: center;
    padding: 40px 10px 25px 10px;
    animation: fadeUp 0.7s 0.1s ease both;
}

.welcome-tag {
    display: inline-block;
    margin-bottom: 20px;
    padding: 6px 20px;
    border-radius: 999px;
    font-family: 'Outfit', sans-serif;
    font-size: 12px;
    font-weight: 500;
    letter-spacing: 0.1em;
    color: #BFDBFE;
    border: 1px dashed rgba(147, 197, 253, 0.6);
    background: rgba(30, 107, 255, 0.12);
}

.welcome h1 {
    font-family: 'Outfit', sans-serif;
    color: #FFFFFF;
    font-size: 42px;
    font-weight: 600;
    letter-spacing: -1px;
    margin-bottom: 10px;
}

.welcome p {
    color: var(--muted);
    font-weight: 300;
    font-size: 16px;
}

.ticket-card {
    background: linear-gradient(160deg, rgba(234, 179, 8, 0.18), rgba(234, 179, 8, 0.07));
    border: 1px solid rgba(234, 179, 8, 0.5);
    border-radius: 16px;
    padding: 16px 18px;
    margin-top: 12px;
    animation: popIn 0.4s ease both, ticketGlow 2.6s ease-in-out 0.4s 2;
}

.ticket-heading {
    font-family: 'Outfit', sans-serif;
    font-size: 15px;
    font-weight: 600;
    margin-bottom: 8px;
}

.ticket-detail {
    font-size: 13px;
    margin-top: 4px;
}

[data-testid="stChatMessage"] .ticket-card,
[data-testid="stChatMessage"] .ticket-card * {
    color: #FDE68A !important;
}

.chat-footer {
    text-align: center;
    color: #8CA0C2;
    font-size: 11px;
    padding: 15px 0;
}

[data-testid="stBottom"],
[data-testid="stBottomBlockContainer"] {
    background: var(--navy-900) !important;
}

[data-testid="stChatInput"] {
    background: var(--card-bottom) !important;
    border: 1px solid rgba(96, 165, 250, 0.35) !important;
    border-radius: 999px !important;
    transition: border-color 0.2s ease, box-shadow 0.2s ease;
}

[data-testid="stChatInput"]:focus-within {
    border-color: #60A5FA !important;
    box-shadow: 0 0 0 3px rgba(96, 165, 250, 0.25);
}

[data-testid="stChatInput"] textarea {
    color: #F8FAFC !important;
    font-family: 'Inter', sans-serif;
}

[data-testid="stChatInput"] textarea::placeholder {
    color: #94A3B8 !important;
}

[data-testid="stChatMessage"] {
    border: 1px solid var(--card-border);
    border-radius: 20px;
    background: linear-gradient(160deg, var(--card-top), var(--card-bottom)) !important;
    padding: 16px 22px;
    margin-bottom: 14px;
    color: #F1F5F9 !important;
    animation: popIn 0.35s ease both;
}

[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
    background: linear-gradient(160deg, #1E6BFF, #0B3FD9) !important;
    border-color: rgba(255, 255, 255, 0.25);
    margin-left: 10%;
}

[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] li,
[data-testid="stChatMessage"] h1,
[data-testid="stChatMessage"] h2,
[data-testid="stChatMessage"] h3,
[data-testid="stChatMessage"] strong,
[data-testid="stChatMessage"] em,
[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] {
    color: #F1F5F9 !important;
}

[data-testid="stChatMessage"] strong {
    color: #FFFFFF !important;
}

[data-testid="stChatMessage"] a {
    color: #93C5FD !important;
}

[data-testid="stChatMessage"] code {
    color: #BFDBFE !important;
    background: rgba(255, 255, 255, 0.1) !important;
}

.stButton button[kind="primary"] {
    border: none;
}

@media (max-width: 768px) {
    .welcome h1 {
        font-size: 28px;
    }

    .welcome {
        padding-top: 25px;
    }

    .main-header {
        flex-direction: column;
        align-items: flex-start;
        gap: 14px;
    }

    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
        margin-left: 0;
    }
}

@media (prefers-reduced-motion: reduce) {
    * {
        animation: none !important;
        transition: none !important;
    }
}
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def get_agent():
    support_agent.retrieve_context.kb_texts = (
        support_agent.load_kb_texts(None)
    )

    if hasattr(support_agent.retrieve_context, "vectorstore"):
        delattr(support_agent.retrieve_context, "vectorstore")

    return support_agent.build_graph()


agent = get_agent()


if "sessions" not in st.session_state:
    st.session_state.sessions = load_chats()

    if not st.session_state.sessions:
        first_id = str(uuid.uuid4())

        st.session_state.sessions[first_id] = {
            "title": "New conversation",
            "messages": [],
            "agent_messages": [],
            "created_at": datetime.now().isoformat(timespec="seconds")
        }

        save_chat(
            first_id,
            st.session_state.sessions[first_id]
        )

    st.session_state.active_chat_id = next(
        iter(st.session_state.sessions)
    )


def new_chat():
    chat_id = str(uuid.uuid4())

    st.session_state.sessions[chat_id] = {
        "title": "New conversation",
        "messages": [],
        "agent_messages": [],
        "created_at": datetime.now().isoformat(timespec="seconds")
    }

    st.session_state.active_chat_id = chat_id

    save_chat(
        chat_id,
        st.session_state.sessions[chat_id]
    )


def select_chat(chat_id):
    st.session_state.active_chat_id = chat_id


def delete_chat(chat_id):
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM chat_sessions WHERE chat_id = ?",
            (chat_id,)
        )

    st.session_state.sessions.pop(chat_id, None)

    if not st.session_state.sessions:
        new_chat()
    else:
        st.session_state.active_chat_id = next(
            iter(st.session_state.sessions)
        )


with st.sidebar:
    st.markdown(
        '<div class="brand">Cloud<span>Sync</span></div>'
        '<div class="sidebar-caption">AI CUSTOMER SUPPORT</div>',
        unsafe_allow_html=True
    )

    if st.button(
        "New Conversation",
        type="primary",
        width="stretch"
    ):
        new_chat()
        st.rerun()

    st.markdown(
        '<div class="sidebar-heading">SEARCH CONVERSATIONS</div>',
        unsafe_allow_html=True
    )

    search_query = st.text_input(
        "Search conversations",
        placeholder="Search titles or messages...",
        key="conversation_search",
        label_visibility="collapsed"
    )

    st.markdown(
        '<div class="sidebar-heading">YOUR CONVERSATIONS</div>',
        unsafe_allow_html=True
    )

    filtered_sessions = [
        (chat_id, chat)
        for chat_id, chat in reversed(
            list(st.session_state.sessions.items())
        )
        if chat_matches_search(chat, search_query.strip())
    ]

    if filtered_sessions:
        for chat_id, chat in filtered_sessions:
            title = chat["title"]

            if chat_id == st.session_state.active_chat_id:
                button_label = f"● {title[:25]}"
            else:
                button_label = title[:28]

            if st.button(
                button_label,
                key=f"select_{chat_id}",
                width="stretch"
            ):
                select_chat(chat_id)
                st.rerun()

            if chat_id == st.session_state.active_chat_id:

                with st.expander("Manage conversation"):

                    with st.form(
                        key=f"rename_form_{chat_id}"
                    ):
                        new_title = st.text_input(
                            "Conversation name",
                            value=title,
                            max_chars=60,
                            key=f"rename_input_{chat_id}"
                        )

                        rename_submitted = st.form_submit_button(
                            "Save name",
                            width="stretch"
                        )

                        if rename_submitted:
                            new_title = new_title.strip()

                            if new_title:
                                chat["title"] = new_title

                                save_chat(chat_id, chat)

                                st.success("Conversation renamed.")
                                st.rerun()
                            else:
                                st.warning(
                                    "Conversation name cannot be empty."
                                )

                    st.divider()

                    confirm_delete = st.checkbox(
                        "I want to delete this conversation",
                        key=f"confirm_delete_{chat_id}"
                    )

                    if st.button(
                        "Delete conversation",
                        key=f"delete_{chat_id}",
                        disabled=not confirm_delete,
                        width="stretch",
                        type="secondary"
                    ):
                        delete_chat(chat_id)
                        st.rerun()

    else:
        st.caption("No matching conversations found.")

    if search_query:
        st.caption(
            f"{len(filtered_sessions)} matching conversation(s)"
        )

    st.markdown("---")

    st.markdown(
        '<div class="sidebar-heading">SUPPORT INFORMATION</div>',
        unsafe_allow_html=True
    )

    st.markdown("""
    <div>
        <div class="info-line">AI assistant available</div>
        <div class="info-line">Human ticket escalation</div>
        <div class="info-line">Secure support conversations</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("""
    <div class="help-box">
        <div class="help-title">
            Need human assistance?
        </div>
        <div class="help-text">
            Ask the AI assistant to connect you with our support team.
        </div>
    </div>
    """, unsafe_allow_html=True)


active_id = st.session_state.active_chat_id
current_chat = st.session_state.sessions[active_id]


st.markdown("""
<div class="main-header">
    <div class="header-text">
        <div class="header-title">AI Support Assistant</div>
        <div class="header-sub">
            AI-powered customer support and ticket management
        </div>
    </div>
    <div class="online-status">Online</div>
</div>
""", unsafe_allow_html=True)


if not current_chat["messages"]:
    st.markdown("""
    <div class="welcome">
        <div class="welcome-tag">CLOUDSYNC AI</div>
        <h1>How can we help you today?</h1>
        <p>I'm your CloudSync AI assistant. Ask me anything about your account, plans or technical issues.</p>
    </div>
    """, unsafe_allow_html=True)


for message in current_chat["messages"]:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        if message.get("ticket"):
            ticket = message["ticket"]

            st.markdown(f"""
            <div class="ticket-card">
                <div class="ticket-heading">Support ticket created</div>
                <div class="ticket-detail">
                    <b>Ticket ID:</b> {ticket["ticket_id"]}
                </div>
                <div class="ticket-detail">
                    <b>Category:</b> {ticket["category"]}
                </div>
                <div class="ticket-detail">
                    <b>Priority:</b> {ticket["priority"]}
                </div>
                <div class="ticket-detail">
                    <b>Status:</b> Open
                </div>
            </div>
            """, unsafe_allow_html=True)


user_input = st.chat_input("Message CloudSync AI Support...")


if user_input:
    current_chat["messages"].append({
        "role": "user",
        "content": user_input
    })

    if current_chat["title"] == "New conversation":
        current_chat["title"] = " ".join(user_input.split()[:6])

    save_chat(active_id, current_chat)

    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        with st.spinner("CloudSync AI is thinking..."):
            try:
                messages = (
                    current_chat["agent_messages"]
                    + [HumanMessage(content=user_input)]
                )

                state = {
                    "messages": messages,
                    "user_input": user_input,
                    "retrieved_context": "",
                    "response": "",
                    "escalate": False,
                    "ticket_id": "",
                    "category": "",
                    "priority": ""
                }

                result = agent.invoke(state)

                response_text = result["response"]

                current_chat["agent_messages"] = result["messages"]

                ticket = None

                if result.get("ticket_id"):
                    ticket = {
                        "ticket_id": result["ticket_id"],
                        "category": result["category"],
                        "priority": result["priority"]
                    }

                st.markdown(response_text)

                if ticket:
                    st.markdown(f"""
                    <div class="ticket-card">
                        <div class="ticket-heading">
                            Support ticket created
                        </div>
                        <div class="ticket-detail">
                            <b>Ticket ID:</b> {ticket["ticket_id"]}
                        </div>
                        <div class="ticket-detail">
                            <b>Category:</b> {ticket["category"]}
                        </div>
                        <div class="ticket-detail">
                            <b>Priority:</b> {ticket["priority"]}
                        </div>
                        <div class="ticket-detail">
                            <b>Status:</b> Open
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

                current_chat["messages"].append({
                    "role": "assistant",
                    "content": response_text,
                    "ticket": ticket
                })

                save_chat(active_id, current_chat)

            except Exception as error:
                error_message = (
                    "I'm sorry, something went wrong while processing "
                    "your request. Please try again."
                )

                st.error(error_message)
                st.caption(str(error))

                current_chat["messages"].append({
                    "role": "assistant",
                    "content": error_message
                })

                save_chat(active_id, current_chat)

    st.rerun()


st.markdown("""
<div class="chat-footer">
    CloudSync AI Support - Powered by LangGraph and Groq
    <br>
    AI responses may occasionally be inaccurate.
</div>
""", unsafe_allow_html=True)
