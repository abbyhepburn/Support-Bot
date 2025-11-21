from PyPDF2 import PdfReader
from docx import Document
import pdfplumber
def extract_pdf(path):
    reader = PdfReader(path)
    out = ""
    for page in reader.pages:
        out += page.extract_text() + "\n"
    return out
def extract_txt(path):
    with open(path, "r",encoding="utf-8") as file:
        out = file.read()
    return out
def extract_docx(path):
    doc = Document(path)
    out = ""
    for p in doc.paragraphs:
        out += p.text + "\n"
    return out
def load(path):
    if path.endswith(".pdf"):
        return extract_pdf(path)
    elif path.endswith(".txt"):
        return extract_txt(path)
    elif path.endswith(".docx"):
        return extract_docx(path)
    else:
        return None
def save(text,path):
    with open(path,"w",encoding="utf-8") as file:
        file.write(text)
def findbest(prompt,files):
    best = None
    high = 0
    words = prompt.lower().split()
    for file in files:
        score = 0
        text = file["text"].lower()
        for word in words:
            if word in text:
                score += 1
        if score > high:
            high = score
            best = text
    return best