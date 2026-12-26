
import streamlit as st
import requests

# ---------------- CONFIGURATION ----------------

API_URL = "http://127.0.0.1:8000/api"
BACKEND_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="MultiDoc RAG",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- SESSION STATE ----------------

if "messages" not in st.session_state:
    st.session_state.messages = []

# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #f5f7fb;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1250px;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: #ffffff;
    border-right: 1px solid #e8edf5;
}

[data-testid="stSidebar"] h1 {
    color: #243b70;
    font-weight: 800;
}

[data-testid="stSidebar"] .stRadio label {
    font-weight: 500;
}

/* Headings */
h1, h2, h3 {
    color: #172554;
    font-weight: 700;
}

p {
    color: #64748b;
}

/* Metric cards */
[data-testid="stMetric"] {
    background: white;
    border: 1px solid #e5eaf3;
    border-radius: 14px;
    padding: 20px;
    box-shadow: 0 3px 12px rgba(20, 40, 90, 0.04);
}

[data-testid="stMetricLabel"] {
    color: #64748b;
    font-weight: 600;
}

[data-testid="stMetricValue"] {
    color: #263d79;
    font-weight: 800;
}

/* Buttons */
.stButton > button {
    border-radius: 9px;
    border: 1px solid #dce4f3;
    padding: 0.55rem 1rem;
    font-weight: 600;
    transition: all 0.2s ease;
}

.stButton > button[kind="primary"] {
    background: #425bd5;
    color: white;
    border: none;
}

.stButton > button:hover {
    border-color: #6479e5;
    color: #344cc0;
}

/* Containers */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: white;
    border: 1px solid #e5eaf3;
    border-radius: 14px;
}

/* Upload area */
[data-testid="stFileUploader"] {
    background: white;
    border: 1px dashed #a9b8e6;
    border-radius: 14px;
    padding: 16px;
}

/* Chat */
[data-testid="stChatMessage"] {
    border-radius: 14px;
    border: 1px solid #e9edf5;
    margin-bottom: 12px;
}

/* Inputs */
.stTextInput input, .stTextArea textarea {
    border-radius: 9px;
}

/* Divider */
hr {
    border-color: #e6ebf3;
}

/* Small labels */
.small-muted {
    color: #8793a8;
    font-size: 13px;
}

/* Hero */
.hero {
    background: linear-gradient(115deg, #edf1ff, #f6f3ff);
    padding: 25px 28px;
    border-radius: 16px;
    border: 1px solid #e1e7fa;
    margin-bottom: 25px;
}

.hero h2 {
    margin: 0;
    color: #263b7a;
    font-size: 25px;
}

.hero p {
    margin: 8px 0 0 0;
    color: #687795;
}
</style>
""", unsafe_allow_html=True)


# ---------------- HELPER FUNCTIONS ----------------

def get_documents():

    try:
        response = requests.get(
            f"{API_URL}/documents",
            timeout=20
        )
        response.raise_for_status()
        return response.json().get("documents", [])

    except requests.RequestException:
        return None


def render_sources(sources):

    if not sources:
        return

    with st.expander("📚 View source documents"):

        for source in sources:

            filename = source.get("filename", "Unknown")
            st.markdown(f"**📄 {filename}**")

            if source.get("page_number") is not None:
                st.caption(f"Page: {source['page_number']}")

            if source.get("sheet_name") is not None:
                st.caption(f"Sheet: {source['sheet_name']}")

            st.divider()


def page_header(title, subtitle):

    st.title(title)
    st.caption(subtitle)


# ---------------- SIDEBAR ----------------

with st.sidebar:

    st.markdown("# 📚 MultiDoc RAG")
    st.caption("Your intelligent document workspace")

    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "Dashboard",
            "Upload Documents",
            "Document Library",
            "AI Chat"
        ],
        label_visibility="visible"
    )

    st.divider()

    try:
        health = requests.get(
            f"{BACKEND_URL}/health",
            timeout=5
        )

        if health.status_code == 200:
            st.success("● Backend Connected")
        else:
            st.error("Backend Error")

    except requests.RequestException:
        st.error("● Backend Offline")

    st.markdown("---")
    st.caption("MultiDoc RAG · AI Document Intelligence")


# ---------------- DASHBOARD ----------------

if page == "Dashboard":

    st.markdown("""
    <div class="hero">
        <h2>Welcome to MultiDoc RAG 👋</h2>
        <p>Upload, organize and interact with your documents using AI.</p>
    </div>
    """, unsafe_allow_html=True)

    page_header(
        "Dashboard",
        "Overview of your document intelligence workspace."
    )

    documents = get_documents()

    if documents is None:
        st.error("Unable to connect to the backend.")
        st.stop()

    total_documents = len(documents)

    total_chunks = sum(
        doc.get("total_chunks", 0)
        for doc in documents
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("📄 Total Documents", total_documents)
    col2.metric("🧩 Indexed Chunks", total_chunks)
    col3.metric("📂 Supported Formats", "PDF · DOCX · XLSX")

    st.markdown("### Recent Documents")

    if documents:

        for doc in documents[:5]:

            with st.container(border=True):

                col1, col2 = st.columns([4, 1])

                with col1:
                    st.markdown(f"**📄 {doc['filename']}**")
                    st.caption(
                        f"{doc['file_type'].upper()} · "
                        f"{doc['total_chunks']} indexed chunks"
                    )

                with col2:
                    st.caption("Indexed")

    else:
        st.info(
            "Your workspace is empty. Upload your first document to get started."
        )

    st.markdown("---")
    st.markdown("### What can you do?")

    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown("#### 📤 Upload")
        st.caption("Upload PDF, Word and Excel documents.")

    with c2:
        st.markdown("#### 🤖 Ask AI")
        st.caption("Get answers from your uploaded documents.")

    with c3:
        st.markdown("#### 📚 Manage")
        st.caption("View and manage your document collection.")


# ---------------- UPLOAD DOCUMENTS ----------------

elif page == "Upload Documents":

    page_header(
        "Upload Documents",
        "Add your files to the AI-powered knowledge base."
    )

    st.markdown("""
    <div class="hero">
        <h2>Build your knowledge base</h2>
        <p>Upload multiple documents and let AI extract, process and index their content.</p>
    </div>
    """, unsafe_allow_html=True)

    uploaded_files = st.file_uploader(
        "Choose documents",
        type=["pdf", "docx", "xlsx"],
        accept_multiple_files=True,
        help="Supported formats: PDF, DOCX and XLSX."
    )

    if uploaded_files:

        st.markdown(f"**{len(uploaded_files)} file(s) selected**")

        for file in uploaded_files:
            st.write(f"📄 {file.name}")

    if st.button(
        "🚀 Upload and Process",
        type="primary",
        disabled=not uploaded_files
    ):

        files = []

        try:

            for file in uploaded_files:
                files.append(
                    (
                        "files",
                        (
                            file.name,
                            file.getvalue(),
                            file.type or "application/octet-stream"
                        )
                    )
                )

            with st.spinner(
                "Extracting, chunking and indexing your documents..."
            ):

                response = requests.post(
                    f"{API_URL}/upload",
                    files=files,
                    timeout=300
                )

            response.raise_for_status()

            result = response.json()

            st.success(result["message"])

            c1, c2 = st.columns(2)

            c1.metric("Files Uploaded", result["total_files"])
            c2.metric("Chunks Indexed", result["total_chunks"])

            st.balloons()

        except requests.RequestException as e:
            st.error(f"Upload failed: {e}")


# ---------------- DOCUMENT LIBRARY ----------------

elif page == "Document Library":

    page_header(
        "Document Library",
        "View and manage all your indexed documents."
    )

    documents = get_documents()

    if documents is None:
        st.error("Unable to retrieve documents.")
        st.stop()

    if not documents:

        st.info("No documents found. Upload documents to see them here.")

    else:

        st.markdown(f"**{len(documents)} documents in your library**")

        for doc in documents:

            with st.container(border=True):

                col1, col2 = st.columns([5, 1])

                with col1:

                    st.markdown(f"### 📄 {doc['filename']}")

                    st.caption(
                        f"{doc['file_type'].upper()} · "
                        f"{doc['total_chunks']} chunks"
                    )

                with col2:

                    if st.button(
                        "🗑️ Delete",
                        key=f"delete_{doc['document_id']}"
                    ):

                        try:

                            response = requests.delete(
                                f"{API_URL}/documents/"
                                f"{doc['document_id']}",
                                timeout=30
                            )

                            response.raise_for_status()

                            st.success("Document deleted successfully.")
                            st.rerun()

                        except requests.RequestException as e:
                            st.error(f"Delete failed: {e}")


# ---------------- AI CHAT ----------------

elif page == "AI Chat":

    page_header(
        "AI Document Assistant",
        "Ask questions and get intelligent answers from your documents."
    )

    documents = get_documents()

    if documents is None:
        st.error("Unable to connect to backend.")
        st.stop()

    if not documents:
        st.info("Upload at least one document before starting a conversation.")

    else:

        st.markdown("""
        <div class="hero">
            <h2>Ask your documents anything ✨</h2>
            <p>Your AI assistant searches across your uploaded files to find relevant information.</p>
        </div>
        """, unsafe_allow_html=True)

        if st.button("🧹 Clear Chat"):
            st.session_state.messages = []
            st.rerun()

        # Display conversation
        for message in st.session_state.messages:

            with st.chat_message(message["role"]):

                st.markdown(message["content"])
                render_sources(message.get("sources", []))

        question = st.chat_input(
            "Ask a question about your documents..."
        )

        if question:

            st.session_state.messages.append({
                "role": "user",
                "content": question
            })

            with st.chat_message("user"):
                st.markdown(question)

            with st.chat_message("assistant"):

                with st.spinner("Searching documents and generating answer..."):

                    try:

                        response = requests.post(
                            f"{API_URL}/ask",
                            json={"question": question},
                            timeout=180
                        )

                        response.raise_for_status()

                        result = response.json()

                        answer = result.get(
                            "answer",
                            "No answer returned."
                        )

                        sources = result.get("sources", [])

                        st.markdown(answer)
                        render_sources(sources)

                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": answer,
                            "sources": sources
                        })

                    except requests.RequestException as e:

                        error_message = f"Unable to get answer: {e}"

                        st.error(error_message)

                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": error_message
                        })
