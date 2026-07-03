import os
import uuid
import shutil
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from pydantic import BaseModel
from typing import List

from backend.services.model_service import ModelService
from backend.database import save_chat, get_history

router = APIRouter()

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

class AskRequest(BaseModel):
    image_path: str
    question: str

class ImageRequest(BaseModel):
    image_path: str

@router.post("/upload")
async def upload_image(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(('.png', '.jpg', '.jpeg')):
        raise HTTPException(status_code=400, detail="Invalid file type. Only PNG and JPG are supported.")
    
    # Generate unique filename to avoid overwrites
    ext = file.filename.split('.')[-1]
    filename = f"{uuid.uuid4().hex}.{ext}"
    file_path = os.path.join(UPLOAD_DIR, filename)
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    return {"message": "File uploaded successfully", "image_path": file_path}

@router.post("/ask")
async def ask_question(request: AskRequest):
    try:
        answer = ModelService.ask_vision_model(request.image_path, request.question)
        # Save to history
        save_chat(request.image_path, request.question, answer)
        return {"answer": answer}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/summary")
async def generate_summary(request: ImageRequest):
    try:
        question = "Generate diagram summary"
        answer = ModelService.generate_summary(request.image_path)
        save_chat(request.image_path, question, answer)
        return {"answer": answer}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/quiz")
async def generate_quiz(request: ImageRequest):
    try:
        question = "Generate quiz"
        answer = ModelService.generate_quiz(request.image_path)
        save_chat(request.image_path, question, answer)
        return {"answer": answer}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/history")
async def fetch_history():
    try:
        history = get_history()
        return {"history": history}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
