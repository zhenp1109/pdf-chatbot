import streamlit as st
import tempfile, hashlib
from embed_store import build_index
from rag import ask

st.set_page_config(page_title="PDF Q&A Chatbot")
st.title("📄 Chat with your PDF")

if "messages" not in st.session_state:
    st.session_state.messages = []
if "indexed_hash" not in st.session_state:
    st.session_state.indexed_hash = None

uploaded_file = st.file_uploader("Upload a PDF", type="pdf")

if uploaded_file:
    file_bytes = uploaded_file.read()
    file_hash = hashlib.md5(file_bytes).hexdigest()

    # only re-embed if this is a new/different file
    if file_hash != st.session_state.indexed_hash:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            tmp.write(file_bytes)
            tmp_path = tmp.name
        with st.spinner("Reading and indexing your PDF..."):
            build_index(tmp_path)
        st.session_state.indexed_hash = file_hash
        st.session_state.messages = []
        st.success("Ready — ask a question below.")

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    question = st.chat_input("Ask something about the document...")
    if question:
        st.session_state.messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.write(question)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                result = ask(question)
                answer = f"{result['answer']}\n\n*Sources: page(s) {', '.join(map(str, result['sources']))}*"
                st.write(answer)
        st.session_state.messages.append({"role": "assistant", "content": answer})
else:
    st.info("Upload a PDF to get started.")
