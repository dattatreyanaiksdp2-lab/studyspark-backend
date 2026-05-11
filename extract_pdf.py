import PyPDF2
import os

def peek_pdf(filename, pages=2):
    print(f"--- Peeking into {filename} ---")
    if not os.path.exists(filename):
        print("File not found!")
        return
        
    try:
        with open(filename, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            num_pages = len(reader.pages)
            print(f"Total Pages: {num_pages}")
            
            for i in range(min(pages, num_pages)):
                print(f"\n[Page {i+1}]")
                text = reader.pages[i].extract_text()
                print(text[:1000]) # Show first 1000 chars per page
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    peek_pdf("sslc model papers.pdf")
    print("\n" + "="*50 + "\n")
    peek_pdf("pu model papers.pdf")
