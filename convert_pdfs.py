import PyPDF2
import json
import re
import os

def extract_questions_from_pdf(pdf_path, grade):
    questions = []
    current_subject = "General"
    
    try:
        with open(pdf_path, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            full_text = ""
            for page in reader.pages:
                full_text += page.extract_text() + "\n"
                
            # Basic regex to find subjects
            subject_matches = re.findall(r"Subject\s*:\s*([A-Za-z\s]+)", full_text)
            if subject_matches:
                current_subject = subject_matches[0].strip()

            # Regex to find questions like "12) Question text..." or "1. Question text..."
            # This is a simplified pattern; model papers often have complex layouts
            q_pattern = re.compile(r"(\d+)[\)\.]\s*(.+?)(?=\n\d+[\)\.]|\nSECTION|\n[IIVX]+\.)", re.DOTALL)
            matches = q_pattern.findall(full_text)
            
            for q_num, q_text in matches:
                # Clean up the question text
                clean_q = re.sub(r'\s+', ' ', q_text).strip()
                if len(clean_q) > 10: # Avoid noise
                    questions.append({
                        "question_text": clean_q,
                        "answer_text": "Please refer to the textbook for the detailed solution.", # Default answer
                        "difficulty": "MEDIUM",
                        "board_type": "KSEAB",
                        "is_previous_year_question": True,
                        "pyq_year": 2025
                    })
                    
        return {
            "name": current_subject,
            "chapters": [{
                "name": "Model Paper Questions",
                "chapter_number": 1,
                "questions": questions[:50] # Limit to 50 questions per PDF for now
            }]
        }
    except Exception as e:
        print(f"Error processing {pdf_path}: {e}")
        return None

def main():
    final_data = {"classes": []}
    
    # Process SSLC (10th)
    sslc_subject = extract_questions_from_pdf("sslc model papers.pdf", "10th")
    if sslc_subject:
        final_data["classes"].append({
            "name": "10th",
            "subjects": [sslc_subject]
        })
        
    # Process PU (12th)
    pu_subject = extract_questions_from_pdf("pu model papers.pdf", "12th")
    if pu_subject:
        final_data["classes"].append({
            "name": "12th",
            "subjects": [pu_subject]
        })

    with open("seed_data.json", "w") as f:
        json.dump(final_data, f, indent=2)
    
    print("seed_data.json has been updated with questions from the PDFs!")

if __name__ == "__main__":
    main()
