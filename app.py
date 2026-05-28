import os
import sys
import streamlit as st

sys.path.insert(0, os.path.dirname(__file__))
from career_advisor.agent import CareerAgentSystem

st.set_page_config(
    page_title="Tech Career Agents",
    page_icon="🤖",
    layout="centered",
)

if "system" not in st.session_state:
    st.session_state.system = CareerAgentSystem()
    st.session_state.messages = []
    st.session_state.started = False

system: CareerAgentSystem = st.session_state.system

st.title("🤖 Tech Career Agents")
st.caption("Dois Assistentes: um entrevistador e outro planejador de carreira.")

with st.sidebar:
    st.subheader("Agent status")

    if system.handoff_done:
        st.success("Agent 1 completed")
        st.info("Agent 2 active")
    else:
        st.info("Agent 1 active")
        st.caption("Agent 2 waiting")

    if system.profile_data:
        with st.expander("Collected profile", expanded=False):
            st.json(system.profile_data)

    if st.button("Reset conversation", use_container_width=True):
        st.session_state.system = CareerAgentSystem()
        st.session_state.messages = []
        st.session_state.started = False
        st.rerun()

if not st.session_state.started:
    with st.spinner("Starting Agent 1..."):
        agent_name, opening = system.start()

    st.session_state.messages.append(
        {
            "role": "assistant",
            "agent": agent_name,
            "content": opening,
        }
    )
    st.session_state.started = True

for msg in st.session_state.messages:
    if msg["role"] == "user":
        with st.chat_message("user", avatar="🧑"):
            st.markdown(msg["content"])
    else:
        avatar = "🎙️" if "Entrevistador" in msg["agent"] else "📋"
        with st.chat_message("assistant", avatar=avatar):
            st.caption(msg["agent"])
            st.markdown(msg["content"])

user_input = st.chat_input("Type your answer...")

if user_input:
    st.session_state.messages.append(
        {
            "role": "user",
            "agent": "User",
            "content": user_input,
        }
    )

    with st.spinner("Thinking..."):
        agent_name, response = system.chat(user_input)

    st.session_state.messages.append(
        {
            "role": "assistant",
            "agent": agent_name,
            "content": response,
        }
    )

    st.rerun()