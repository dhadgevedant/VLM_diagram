# VisualTutor AI – Diagram Explainer and Visual Question Answering System

A full-stack AI application that allows users to upload a diagram image and ask questions about it using a Vision Language Model (Ollama + LLaVA). The application can explain diagrams, answer questions, generate summaries, and create quizzes based on the uploaded image.

## Tech Stack
* **Frontend**: Streamlit
* **Backend**: FastAPI
* **AI Model**: Ollama + llava:7b
* **Database**: SQLite (for chat history)
* **Deployment**: Docker Compose

## Prerequisites
1. Ensure Docker and Docker Compose are installed.
2. Install [Ollama](https://ollama.com/) natively on your machine (host).
3. Pull the LLaVA model:
   ```bash
   ollama run llava
   ```

## Setup & Running

1. **Start the Application using Docker Compose**:
   ```bash
   docker-compose up --build
   ```

2. **Access the Application**:
   - **Frontend (Streamlit)**: Open `http://localhost:8501` in your browser.
   - **Backend API (FastAPI)**: Open `http://localhost:8000/docs` to view the API documentation.

## Features
- Upload diagrams (PNG, JPG).
- Ask questions about the diagram using ChatGPT-style chat.
- Auto-generate a summary of the diagram.
- Auto-generate MCQs and Viva questions based on the diagram.
- Chat history displayed in the sidebar.
- Download chat history as a TXT file.

## Project Structure
- `backend/`: FastAPI application, endpoints, model service, database.
- `frontend/`: Streamlit application and UI components.
- `database/`: Stores the SQLite `chat_history.db`.
- `uploads/`: Stores uploaded images.
