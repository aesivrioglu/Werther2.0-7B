import streamlit as st
from chat import get_reply

st.title("🤖 Yerel Sohbet")

if "messages" not in st.session_state:
    st.session_state.messages = []

# TÜM geçmişi her çalışmada baştan çiz — eskilerin yukarıda kalmasını sağlayan şey BU
for m in st.session_state.messages:
    if m["role"] in ("user", "assistant") and m.get("content"):
        with st.chat_message(m["role"]):
            st.markdown(m["content"])

if prompt := st.chat_input("Type..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.spinner("Thinking..."):
        answer = get_reply(st.session_state.messages)
    st.session_state.messages.append({"role": "assistant", "content": answer})
    st.rerun()