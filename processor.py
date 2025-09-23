import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import fitz
import docx

class DocumentProcessor:
    def __init__(self):
        self.supported_extensions = {'.pdf', '.docx', '.doc', '.jpg', '.jpeg', '.png', '.bmp'}
    
    def extract_pdf_text(self, pdf_path):
        try:
            doc = fitz.open(pdf_path)
            text = ""
            for i in range(len(doc)):
                page = doc.load_page(i)
                text += page.get_text()
            doc.close()
            return text.strip()
        except Exception as e:
            print(f"PDF extraction failed: {e}")
            return ""
    
    def extract_word_text(self, word_path):
        try:
            doc = docx.Document(word_path)
            text = ""
            for p in doc.paragraphs:
                text += p.text + "\n"
            return text.strip()
        except Exception as e:
            print(f"Word extract failed: {e}")
            return ""
    
    def process_file(self, file_path):
        ext = os.path.splitext(file_path)[1].lower()
        if ext == ".pdf":
            return self.extract_pdf_text(file_path)
        elif ext in [".docx", ".doc"]:
            return self.extract_word_text(file_path)
        return ""
