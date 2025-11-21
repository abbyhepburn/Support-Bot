from dotenv import load_dotenv
load_dotenv()
import os
from openai import OpenAI
import gradio
from rag import *

os.makedirs("uploads", exist_ok=True)
os.makedirs("processed", exist_ok=True)

client = OpenAI()

def process(docs):
    if not isinstance(docs, list):
        docs = [docs]

    for doc in docs:
        path = doc.name
        filename = os.path.basename(path)

        if os.path.getsize(path) < 1024:
            print(f"{filename} too small to process.")
            continue

        text = None

        if filename.endswith(".pdf"):
            try:
                text = extract_pdf(path)
            except Exception as e:
                print(f"Error extracting PDF {filename}: {e}")

        elif filename.endswith(".txt"):
            text = extract_txt(path)

        elif filename.endswith(".docx"):
            try:
                text = extract_docx(path)
            except Exception as e:
                print(f"Error extracting DOCX {filename}: {e}")

        else:
            print(f"Unsupported file type: {filename}")
            continue

        if text:
            savepath = os.path.join("processed", filename + ".txt")
            save(text, savepath)
            print("Saved processed file:", savepath)

    return "Files uploaded and processed successfully!"

def load_all():
    docs = []
    for file in os.listdir("processed/"):
        path = os.path.join("processed", file)
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()
        docs.append({"filename": file, "text": text})
    return docs

def chat(prompt):
    docs = load_all()
    context = findbest(prompt, docs)
    if context is None:
        context = "No relevant context found"
    user_input = f"Use this context if relevant:\n{context}\nUser: {prompt}"
    try:
        response = client.responses.create(
            model="gpt-4o-mini",
            input=user_input 
        )
        return response.output_text

    except Exception as e:
        print("ERROR:", e)
        return "ERROR"

ui = gradio.Blocks()
with ui:
    gradio.Markdown("# Welcome to Support-Bot!")

    upload = gradio.File(
        label="Upload PDF, DOCX, or TXT",
        file_types=[".pdf", ".docx", ".txt"],
        file_count="multiple"
    )
    button = gradio.Button("Add Document")
    uploadout = gradio.Textbox(label="Upload Status")
    user_input = gradio.Textbox(label="Ask a question")
    button.click(process, upload, uploadout)
    ask_button = gradio.Button("Ask")
    chatout = gradio.Textbox(label="Response", lines=20)
    ask_button.click(chat, user_input, chatout)
ui.launch(share=True)
