from pydantic import BaseModel
from typing import List, Optional
from enum import Enum

class DifficultyLevel(str, Enum):
    EASY = "EASY"
    MEDIUM = "MEDIUM"
    HARD = "HARD"

class QuestionBase(BaseModel):
    question_text: str
    answer_text: str
    image_url: Optional[str] = None
    difficulty: DifficultyLevel = DifficultyLevel.MEDIUM
    board_type: str
    is_previous_year_question: bool = False
    pyq_year: Optional[int] = None

class Question(QuestionBase):
    id: int
    chapter_id: int

    class Config:
        from_attributes = True

class ChapterBase(BaseModel):
    name: str
    chapter_number: int

class Chapter(ChapterBase):
    id: int
    subject_id: int
    questions: List[Question] = []

    class Config:
        from_attributes = True

class SubjectBase(BaseModel):
    name: str

class Subject(SubjectBase):
    id: int
    class_id: int
    chapters: List[Chapter] = []

    class Config:
        from_attributes = True

class SchoolClassBase(BaseModel):
    name: str

class SchoolClass(SchoolClassBase):
    id: int
    subjects: List[Subject] = []

    class Config:
        orm_mode = True
