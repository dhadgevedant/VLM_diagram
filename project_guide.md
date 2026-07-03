# VisualTutor AI – Diagram Explainer & Visual QA System Guide

This guide explains the underlying concepts, architecture, code structure, and data flow of **VisualTutor AI**. 

---

## 1. Core Concepts

### Vision-Language Models (VLMs)
Traditional Language Models (LLMs) only process text. **Vision-Language Models (VLMs)**, such as **LLaVA** (Large Language and Vision Assistant), are multimodal models trained to understand both text and images. They process an image by converting it into visual tokens, aligning them with textual tokens, and generating a text-based output.

### How LLaVA Works in this Application
When you upload a diagram (e.g., a flowchart or circuit diagram), the VLM performs **Visual Question Answering (VQA)**. It inspects visual details—like nodes, connections, shapes, and text labels—and crosses that with your question (e.g., *"What does this block do?"*). The model is prompted directly with the raw image path and the text, eliminating the need for complex preprocessing or OCR engines.

### Why No RAG or Vector Databases?
Retrieval-Augmented Generation (RAG) relies on extracting text, embedding it, storing it in vector databases, and retrieving relevant chunks. RAG works well for massive text corpuses, but fails on structural, visual layouts like UML, ER diagrams, or circuit flow paths. 
Instead of slicing the diagram into text snippets, we pass the **entire visual context** straight to LLaVA, allowing the VLM to use its spatial reasoning to interpret the layout as a whole.

---

## 2. Architecture & Components

The application is structured into two main layers connected via a REST API:

```mermaid
graph TD
    User([User Interface]) -->|1. Upload Image / Send Chat| Streamlit[Streamlit Frontend]
    Streamlit -->|2. HTTP POST API Request| FastAPI[FastAPI Backend]
    FastAPI -->|3. Query History / Save Chat| SQLite[(SQLite DB)]
    FastAPI -->|4. Forward Image + Prompt| Ollama[Ollama Server LLaVA]
    Ollama -->|5. VLM Response| FastAPI
    FastAPI -->|6. JSON Response| Streamlit
```

### A. Frontend (Streamlit)
Streamlit serves as the presentation layer. It manages:
- **UI State**: Using `st.session_state` to track uploaded image paths, message histories, and clicked suggestions.
- **Image Processing**: Previewing images using Pillow (`PIL`) before uploading.
- **Interactions**: ChatGPT-style conversational box, quick action buttons ("Generate Summary", "Generate Quiz"), and suggested templates.

### B. Backend (FastAPI)
FastAPI functions as the orchestrator. It exposes:
- `POST /api/upload`: Saves the uploaded diagram to the `uploads/` directory with a unique UUID name.
- `POST /api/ask`: Takes the saved image path and question, calls the VLM service, and persists the QA session to SQLite.
- `POST /api/summary`: Sends a pre-constructed system prompt to summarize the layout.
- `POST /api/quiz`: Requests 5 MCQs and 5 Viva questions based on the diagram.
- `GET /api/history`: Reads historical entries from SQLite so users can see past chats in the sidebar.

### C. Database (SQLite)
A lightweight SQLite database (`chat_history.db`) is configured to store history with the schema:
```sql
CREATE TABLE chat_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    image_path TEXT NOT NULL,
    question TEXT NOT NULL,
    answer TEXT NOT NULL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

---

## 3. Detailed Data Flow (Example: User Asks a Question)

1. **User Input**: The user uploads `flowchart.png` and selects "Explain the workflow".
2. **File Transfer**: The frontend uploads the binary file to `/api/upload`. The backend saves it to `uploads/abcdef...png` and returns the file path.
3. **Trigger VQA**: The user submits the prompt. Streamlit sends a POST request to `/api/ask` containing:
   ```json
   {
     "image_path": "uploads/abcdef...png",
     "question": "Explain the workflow."
   }
   ```
4. **VLM Evaluation**: `ModelService` receives the request and utilizes the `ollama` SDK:
   ```python
   ollama.chat(
       model="llava",
       messages=[
           {
               "role": "user",
               "content": "Explain the workflow.",
               "images": ["uploads/abcdef...png"]
           }
       ]
   )
   ```
5. **Database Logging**: Once the response returns, `save_chat` is called to insert the question, response, and image reference into `chat_history.db`.
6. **Display**: The response is sent back to Streamlit and rendered as a markdown chat bubble.

---

## 4. Understanding the Docker Configuration

Running Python services across different containers requires structured networking:

- **Docker Bridge Network**: The frontend container talks to the backend via container name resolution (`http://backend:8000/api`).
- **Accessing Host Ollama**: Inside `docker-compose.yml`, the environment variable `OLLAMA_HOST` is configured to `http://host.docker.internal:11434`.
  - `host.docker.internal` is a special DNS name resolved by Docker on macOS/Windows to connect the container to the host OS. This allows the backend inside the container to leverage the host's native GPU/CPU power running Ollama.

---

## 5. Troubleshooting & Limitations

- **Model Latency**: VLMs are computationally expensive. LLaVA:7b can take several seconds to generate a response depending on your machine (GPU vs. CPU execution). If responses take too long, check `ollama ps` to see if the model is fully loaded in RAM/VRAM.
- **Text Recognition (OCR)**: Sometimes, small or stylized fonts inside UML/Circuit diagrams can confuse LLaVA. Clear, high-resolution diagrams yield the best explanations.
