
import streamlit as st
from langchain_core.messages import HumanMessage

from agent import build_graph, load_kb_texts, retrieve_context

st.set_page_config(
    page_title="CloudSync AI Support",
    page_icon="🎧",
    layout="centered"
)

st.title("CloudSync AI Support")
st.caption("AI-powered customer support assistant")

if "agent" not in st.session_state:
    retrieve_context.kb_texts = load_kb_texts(None)

    if hasattr(retrieve_context, "vectorstore"):
        delattr(retrieve_context, "vectorstore")

    st.session_state.agent = build_graph()

if "messages" not in st.session_state:
    st.session_state.messages = []

if "agent_state" not in st.session_state:
    st.session_state.agent_state = {
        "messages": [],
        "user_input": "",
        "retrieved_context": "",
        "response": "",
        "escalate": False
    }

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

user_input = st.chat_input("How can I help you today?")

if user_input:
    st.session_state.messages.append(
        {"role": "user", "content": user_input}
    )

    with st.chat_message("user"):
        st.markdown(user_input)

    st.session_state.agent_state["user_input"] = user_input
    st.session_state.agent_state["messages"].append(
        HumanMessage(content=user_input)
    )

    with st.chat_message("assistant"):
        with st.spinner("Finding the best answer..."):
            st.session_state.agent_state = st.session_state.agent.invoke(
                st.session_state.agent_state
            )

            response = st.session_state.agent_state["response"]
            escalated = st.session_state.agent_state.get("escalate", False)

            st.markdown(response)

            if escalated:
                st.warning("This query requires human support.")

    st.session_state.messages.append(
        {"role": "assistant", "content": response}
    )
