from fastapi import FastAPI, Depends, HTTPException, File, UploadFile
from sqlalchemy.orm import Session
from typing import List
import google.generativeai as genai
import os
from dotenv import load_dotenv
import models, schemas, database

# Load environment variables from .env file
load_dotenv()

app = FastAPI(title="StudySpark AI API", version="2.0.0")

# Configure Gemini
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
    ai_model = genai.GenerativeModel('gemini-2.0-flash')
else:
    print("WARNING: GEMINI_API_KEY not found in environment variables.")

# Create tables on startup
models.Base.metadata.create_all(bind=database.engine)

@app.post("/query", tags=["AI"])
async def process_query(
    text: str = None, 
    file: UploadFile = File(None)
):
    """Process a text, voice, or screenshot query using Gemini AI."""
    if not GEMINI_API_KEY:
        raise HTTPException(status_code=500, detail="Gemini API Key not configured")

    prompt = "You are StudySpark, an expert tutor. Solve this problem step-by-step for a student."
    
    try:
        content = [prompt]
        if text:
            content.append(f"Student Question: {text}")
        
        if file:
            file_data = await file.read()
            content.append({
                "mime_type": file.content_type,
                "data": file_data
            })
            
        response = ai_model.generate_content(content)
        return {"answer": response.text}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/", tags=["Root"])
def read_root():
    return {"message": "Welcome to StudySpark AI API. Knowledge is power."}

@app.get("/classes", response_model=List[schemas.SchoolClass], tags=["Academic"])
def get_classes(db: Session = Depends(database.get_db)):
    return db.query(models.SchoolClass).all()

@app.get("/classes/{class_id}/subjects", response_model=List[schemas.Subject], tags=["Academic"])
def get_subjects(class_id: int, db: Session = Depends(database.get_db)):
    subjects = db.query(models.Subject).filter(models.Subject.class_id == class_id).all()
    if not subjects:
        raise HTTPException(status_code=404, detail="No subjects found for this class")
    return subjects

@app.get("/subjects/{subject_id}/chapters", response_model=List[schemas.Chapter], tags=["Academic"])
def get_chapters(subject_id: int, db: Session = Depends(database.get_db)):
    chapters = db.query(models.Chapter).filter(models.Chapter.subject_id == subject_id).all()
    return chapters

@app.get("/chapters/{chapter_id}/questions", response_model=List[schemas.Question], tags=["Academic"])
def get_questions(chapter_id: int, db: Session = Depends(database.get_db)):
    questions = db.query(models.Question).filter(models.Question.chapter_id == chapter_id).all()
    return questions
