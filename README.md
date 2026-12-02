# Dual-Mode AI – AI Assistant & Meeting Intelligence Bot

An AI-powered application that combines an intelligent conversational assistant with a meeting intelligence system. Built using Python and Streamlit, Dual-Mode AI helps users interact with AI, analyze documents and media files, extract meeting insights, and retrieve information through Retrieval-Augmented Generation (RAG).

The application provides two modes in a single interface:

- **AI Assistant Mode:** For general-purpose conversations with an AI model.
- **Meeting Mode:** For analyzing uploaded files, understanding meeting content, extracting action items, and asking context-based questions.

---

##  Table of Contents

- [Project Overview](#-project-overview)
- [Key Features](#-key-features)
- [Application Workflow](#-application-workflow)
- [Technology Stack](#️-technology-stack)
- [Project Architecture](#-project-architecture)
- [Installation and Setup](#️-installation-and-setup)
- [Environment Configuration](#-environment-configuration)
- [Running the Application](#️-running-the-application)
- [Supported File Formats](#-supported-file-formats)
- [RAG Implementation](#-rag-implementation)
- [Action Item Extraction](#-action-item-extraction)
- [Database Design](#️-database-design)
- [Future Enhancements](#-future-enhancements)
- [Security Considerations](#-security-considerations)
- [Contributing](#-contributing)
- [License](#-license)

---

##  Project Overview

Dual-Mode AI is designed to simplify everyday AI interactions and automate meeting-related tasks.

Traditional AI chat applications focus mainly on conversations, while meeting transcription tools primarily convert recordings into text. Dual-Mode AI brings these capabilities together in one application.

Users can interact with an AI assistant, upload meeting recordings or documents, generate summaries, identify important decisions, extract actionable tasks, and ask questions about the uploaded content.

The system uses Google's Gemini API for AI-powered processing and ChromaDB for semantic document retrieval.

---

##  Key Features

### 1.  AI Assistant Mode

An interactive AI chatbot designed for general-purpose conversations.

**Features:**

- Context-aware conversational chat.
- Streaming AI responses for a smoother experience.
- Powered by Google's Gemini models.
- Persistent chat history using SQLite.
- Resume previous conversations.
- Dark and light theme support.
- Responsive Streamlit interface.

### 2.  Meeting Mode – Smart Document & Media Analysis

An intelligent analysis system that processes different types of files and extracts useful information.

**Features:**

**Multi-Format File Upload**
- Upload multiple files in a single session.
- Supports audio, video, images, PDFs, and code files.
- Processes uploaded content for AI-based analysis.

**AI-Powered Transcription and Extraction**
- Converts supported audio and video recordings into text.
- Extracts text and relevant information from supported documents and images.
- Uses Gemini's multimodal capabilities for supported media inputs.

**Intelligent Meeting Summarization**

Generates structured meeting insights, including:

- Meeting objective.
- Comprehensive summary.
- Important discussion points.
- Decisions taken.
- Pending items.
- Next steps.

**Action Item Extraction**

Automatically identifies tasks discussed in the meeting and organizes them into a structured table.

| Field | Description |
|---|---|
| Task | Action that needs to be completed |
| Assignee | Person responsible for the task |
| Deadline | Expected completion date |
| Status | Task status, where supported |

Users can export extracted action items as a CSV file.

**Interactive Document Q&A – RAG**

- Splits extracted content into smaller chunks.
- Generates embeddings using SentenceTransformers.
- Stores vectors in ChromaDB.
- Retrieves relevant information using semantic similarity.
- Generates answers using Gemini based on retrieved context.

**Multilingual Interaction**

Users can ask questions in languages such as Telugu, Hindi, and English. The system is designed to respond in the language used by the user.

---

##  Application Workflow

### AI Assistant Mode

```text
       User Input
           |
           v
    Streamlit Interface
           |
           v
      Chat Engine
           |
           v
      Gemini API
           |
           v
   Streaming Response
           |
           v
    Display Response
           |
           v
    SQLite Database
    (Chat History)
```

### Meeting Mode

```text
       File Upload
           |
           v
    File Validation
           |
           v
   Content Extraction
           |
           v
   Audio / Document /
    Media Processing
           |
           v
     Gemini API
           |
           v
   Extracted Content
           |
           v
   +---------------------+
   |                     |
   v                     v
Meeting Summarization  Action Extraction
   |                     |
   v                     v
Summary & Decisions   Tasks & Deadlines
   |                     |
   +----------+----------+
              |
              v
       Embedding Model
              |
              v
          ChromaDB
              |
              v
        User Question
              |
              v
      Semantic Retrieval
              |
              v
      Relevant Context
              |
              v
          Gemini API
              |
              v
        Final Answer
```

---

##  Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| LLM & Multimodal AI | Google Gemini API |
| API Integration | google-genai |
| Vector Database | ChromaDB |
| Embedding Model | SentenceTransformers |
| Embedding Model Name | all-MiniLM-L6-v2 |
| Audio Processing | Pydub, FFmpeg |
| Database | SQLite |
| Data Validation | Pydantic |
| Environment Management | Python Virtual Environment |
| Version Control | Git and GitHub |

---

##  Project Architecture

The project follows a modular architecture to separate the user interface, AI processing, document retrieval, and database operations.

```text
Dual-Mode-AI/
│
├── .env
├── .gitignore
├── requirements.txt
├── README.md
├── app.py
│
├── data/
│   ├── uploads/
│   └── chat_history.db
│
├── src/
│   ├── __init__.py
│   ├── chat_engine.py
│   ├── transcriber.py
│   ├── extractor.py
│   └── schemas.py
│
└── utils/
    ├── __init__.py
    ├── audio_processor.py
    ├── rag_engine.py
    └── database.py
```

### Module Responsibilities

| File | Responsibility |
|---|---|
| `app.py` | Main Streamlit application and mode navigation |
| `chat_engine.py` | Handles Gemini-powered conversational responses and streaming |
| `transcriber.py` | Processes supported audio, video, and document inputs |
| `extractor.py` | Generates structured meeting insights and action items |
| `schemas.py` | Defines Pydantic models for structured data validation |
| `audio_processor.py` | Handles audio preprocessing and chunking |
| `rag_engine.py` | Manages embeddings, ChromaDB, retrieval, and context-based Q&A |
| `database.py` | Handles SQLite database operations and chat history |

---

## ⚙️ Installation and Setup

Follow these steps to run the project locally.

### Step 1: Clone the Repository

```bash
git clone https://github.com/your-username/Dual-Mode-AI.git
```

### Step 2: Navigate to the Project Directory

```bash
cd Dual-Mode-AI
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 4: Activate the Virtual Environment

**Windows:**

```bash
venv\Scripts\activate
```

**Linux / macOS:**

```bash
source venv/bin/activate
```

### Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Configure Environment Variables

Create a `.env` file in the root directory and add your Gemini API key.

```env
GEMINI_API_KEY=your_gemini_api_key
```

### Step 7: Run the Application

```bash
streamlit run app.py
```

The application will open in your browser, usually at:

```text
http://localhost:8501
```

---

##  Environment Configuration

The application requires a valid Google Gemini API key.

You can obtain an API key through Google AI Studio:

https://aistudio.google.com/

Keep your API key private. Never commit your `.env` file to GitHub.

Add the following entries to `.gitignore`:

```gitignore
.env
venv/
__pycache__/
*.pyc
data/uploads/*
data/*.db
.chroma/
```

If you intend to preserve an empty uploads directory in Git, add a `.gitkeep` file and adjust the ignore rules accordingly.

---

##  Supported File Formats

The application is designed to support multiple file categories.

| Category | Supported Formats |
|---|---|
| Audio | MP3, WAV |
| Video | MP4 |
| Images | JPG, JPEG, PNG |
| Documents | PDF |
| Python | PY |
| JavaScript | JS |
| Java | JAVA |
| Other Code Files | Additional text-based source formats, where supported |

**Note:** Actual file support depends on the implemented extraction pipeline, MIME validation, Gemini API capabilities, and file-size limits. Video and audio processing may require FFmpeg and appropriate preprocessing.

---

##  RAG Implementation

Dual-Mode AI uses Retrieval-Augmented Generation (RAG) to answer questions based on uploaded content.

Instead of relying only on the LLM's general knowledge, the application retrieves relevant content from the uploaded documents and supplies it as context to the model.

### RAG Pipeline

1. **Document Ingestion:** Extract text from uploaded files.
2. **Text Chunking:** Divide large content into smaller chunks.
3. **Embedding Generation:** Convert chunks into numerical vectors using SentenceTransformers.
4. **Vector Storage:** Store embeddings and associated text in ChromaDB.
5. **Query Embedding:** Convert the user's question into a vector.
6. **Semantic Search:** Retrieve relevant chunks based on similarity.
7. **Context Construction:** Prepare the retrieved content for the LLM.
8. **Answer Generation:** Generate a response using Gemini and the retrieved context.

### Example

**Uploaded meeting content:**

```text
The development team will complete the login module
by Friday. Ravi is responsible for testing the API.
The next review meeting is scheduled for Monday.
```

**User Question:**

```text
Who is responsible for API testing?
```

**Expected Answer:**

```text
Ravi is responsible for testing the API.
```

The application should instruct the LLM to use retrieved context and clearly state when the uploaded content does not contain the answer. This reduces unsupported answers but does not guarantee that hallucinations will never occur.

---

##  Action Item Extraction

The system uses Gemini and Pydantic to convert unstructured meeting discussions into structured information.

### Example Output

| Task | Assignee | Deadline |
|---|---|---|
| Complete login module | Development Team | Friday |
| Test the API | Ravi | Not specified |
| Conduct review meeting | Team | Monday |

The extracted information can be validated using Pydantic and exported as a CSV file.

**Important:** The system should not invent missing assignees or deadlines. If a meeting does not specify them, return `Not specified`.

---

##  Database Design

SQLite is used to maintain persistent chat history.

### Purpose

- Store conversation sessions.
- Maintain user messages.
- Maintain AI responses.
- Retrieve previous conversations.
- Support conversation continuation.

ChromaDB serves a different purpose: storing document embeddings and retrieving relevant content for RAG.

**Why use two databases?**

- SQLite manages structured application data and chat history.
- ChromaDB manages vector representations and semantic document retrieval.

---

##  Future Enhancements

The following features can be considered for future development:

- User authentication and personalized workspaces.
- Meeting history and searchable archives.
- Speaker identification and diarization.
- Automatic meeting title generation.
- Task tracking and completion status.
- Calendar integration for meeting follow-ups.
- Advanced video understanding and frame extraction.
- Improved multilingual transcription and retrieval.
- Cloud deployment and scalable storage.
- Evaluation of transcription accuracy and RAG retrieval quality.

---

##  Security Considerations

- Store API keys in environment variables.
- Never expose API credentials in source code.
- Validate uploaded file types and sizes.
- Use temporary storage for uploaded media where possible.
- Clean up temporary files when processing is complete.
- Avoid logging sensitive meeting content unnecessarily.
- Protect stored chat history and uploaded documents.
- Review the privacy and data-retention policies of external AI services before uploading confidential recordings.

---

## Contributing

Contributions, suggestions, and improvements are welcome.

1. Fork the repository.
2. Create a feature branch.
3. Implement your changes.
4. Test the changes locally.
5. Submit a pull request with a clear description.

---

##  Author

**Venkata Ramana**

Computer Science and Engineering – Data Science

- GitHub: https://github.com/venkataramana-muthyam
- LinkedIn: https://linkedin.com/in/muthyam-venkata-ramana-17a9b025b

---

## License

This project is intended for learning, development, and demonstration purposes. Add an appropriate open-source license, such as the MIT License, if you intend to permit others to use, modify, and distribute the project.

---

**Built with Python, Streamlit, Gemini, and RAG.**

*Bringing AI conversations and meeting intelligence together in one application.*