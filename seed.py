import json
from sqlalchemy.orm import Session
from database import SessionLocal, engine
import models

def seed_database():
    db = SessionLocal()
    
    # Load the JSON data
    with open("seed_data.json", "r") as f:
        data = json.load(f)
    
    try:
        for class_data in data["classes"]:
            # Check if class exists
            db_class = db.query(models.SchoolClass).filter(models.SchoolClass.name == class_data["name"]).first()
            if not db_class:
                db_class = models.SchoolClass(name=class_data["name"])
                db.add(db_class)
                db.flush()  # Get ID without committing
            
            for sub_data in class_data["subjects"]:
                db_subject = models.Subject(name=sub_data["name"], class_id=db_class.id)
                db.add(db_subject)
                db.flush()
                
                for ch_data in sub_data["chapters"]:
                    db_chapter = models.Chapter(
                        name=ch_data["name"], 
                        chapter_number=ch_data["chapter_number"],
                        subject_id=db_subject.id
                    )
                    db.add(db_chapter)
                    db.flush()
                    
                    for q_data in ch_data["questions"]:
                        db_question = models.Question(
                            question_text=q_data["question_text"],
                            answer_text=q_data["answer_text"],
                            image_url=q_data.get("image_url"),
                            difficulty=q_data["difficulty"],
                            board_type=q_data["board_type"],
                            is_previous_year_question=q_data.get("is_previous_year_question", False),
                            pyq_year=q_data.get("pyq_year"),
                            chapter_id=db_chapter.id
                        )
                        db.add(db_question)
        
        db.commit()
        print("Database successfully seeded with StudySpark data!")
    except Exception as e:
        db.rollback()
        print(f"Error during seeding: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    # Create tables first
    models.Base.metadata.create_all(bind=engine)
    seed_database()
