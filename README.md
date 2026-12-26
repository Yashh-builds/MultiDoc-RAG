# MultiDoc-RAG 📚🤖
### AI-Powered Multi-Document Question Answering System

MultiDoc-RAG is an AI-powered document question-answering application that allows users to upload multiple PDF, DOCX, and Excel files and ask questions across their content.

It uses **Retrieval-Augmented Generation (RAG)** to retrieve relevant document information and generate context-aware answers using Google's Gemini model.

## 🚀 Features

- **Multi-format document support:** Upload PDF, DOCX, and XLSX files.
- **Document processing:** Extract text and structure from different file formats.
- **Intelligent chunking:** Split documents into smaller chunks for efficient retrieval.
- **Semantic search:** Retrieve relevant information using Sentence Transformers embeddings.
- **Vector database:** Store and search document embeddings using ChromaDB.
- **Cross-Encoder reranking:** Improve retrieval relevance by reranking candidate results.
- **AI-powered Q&A:** Generate answers using Google Gemini.
- **Source references:** Display document names and available page or sheet information.
- **Document management:** View uploaded documents and delete documents from the index.
- **Interactive interface:** Use a Streamlit frontend to upload, manage, and chat with documents.

## 🛠️ Tech Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Backend | FastAPI |
| Frontend | Streamlit |
| LLM | Google Gemini |
| Embeddings | Sentence Transformers |
| Reranking | Cross-Encoder |
| Vector Database | ChromaDB |
| Document Processing | PyMuPDF, python-docx, Pandas, OpenPyXL |
| Text Chunking | LangChain Text Splitters |
| API Communication | REST API |

## 🏗️ System Architecture

1. **Document Upload:** Users upload PDF, DOCX, or Excel files.
2. **Text Extraction:** The backend extracts document content.
3. **Text Chunking:** Extracted content is divided into smaller chunks.
4. **Embedding Generation:** Sentence Transformers converts chunks into vector embeddings.
5. **Vector Storage:** ChromaDB stores the embeddings and metadata.
6. **Query Processing:** The user's question is converted into an embedding.
7. **Retrieval and Reranking:** Relevant chunks are retrieved and reranked using a Cross-Encoder.
8. **Answer Generation:** Gemini generates an answer using the retrieved context.
9. **Source References:** Relevant document information is returned with the answer.

## 📁 Project Structure

```text
MultiDoc-RAG/
│
├── backend/
│   ├── config.py
│   ├── main.py
│   ├── routes/
│   │   ├── upload.py
│   │   ├── qa.py
│   │   └── documents.py
│   └── services/
│       ├── pdf_processor.py
│       ├── docx_processor.py
│       ├── excel_processor.py
│       ├── chunker.py
│       └── vector_store.py
│
├── frontend/
│   └── app.py
│
├── data/
│   ├── chroma_db/
│   └── uploads/
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/MultiDoc-RAG.git
cd MultiDoc-RAG
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the root directory:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-2.5-flash
```

Get your API key from [Google AI Studio](https://aistudio.google.com/).

### 5. Start the FastAPI backend

```bash
uvicorn backend.main:app --reload
```

Backend API: `http://127.0.0.1:8000`

Swagger documentation: `http://127.0.0.1:8000/docs`

### 6. Start the Streamlit frontend

Open another terminal, activate the virtual environment, and run:

```bash
streamlit run frontend/app.py
```

Frontend: `http://localhost:8501`

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Backend welcome message |
| GET | `/health` | Health check |
| POST | `/api/upload` | Upload and index documents |
| POST | `/api/ask` | Ask questions about documents |
| GET | `/api/documents` | List indexed documents |
| DELETE | `/api/documents/{document_id}` | Delete a document |

## 🎯 Project Objective

The objective of MultiDoc-RAG is to make information retrieval from multiple documents easier by combining semantic search, reranking, vector storage, and Large Language Models.

Instead of manually searching through multiple files, users can ask questions in natural language and receive answers grounded in retrieved document content.

## 🔮 Future Improvements

- Conversation memory and persistent chat history.
- Improved source-level citation verification.
- Advanced hybrid retrieval combining keyword and semantic search.
- Support for additional document formats.
- Deployment with cloud-based infrastructure.

## 👨‍💻 Author

**Yash Doifode**

B.Tech – Artificial Intelligence and Machine Learning

GitHub: [Yashh-builds](https://github.com/Yashh-builds)

LinkedIn: [Yash Doifode](https://www.linkedin.com/in/yash-doifode-a06788332/)