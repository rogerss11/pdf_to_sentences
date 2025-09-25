from fastapi import FastAPI, UploadFile, File
import pymupdf4llm
import tempfile
import re
import requests
from lxml import etree
import os

app = FastAPI()

import os

def convert_pdf_to_tei(pdf_path):
    url = os.getenv("GROBID_URL", "http://localhost:8070/api/processFulltextDocument")
    with open(pdf_path, 'rb') as pdf_file:
        files = {'input': (pdf_path, pdf_file, 'application/pdf')}
        response = requests.post(url, files=files)

    if response.status_code == 200:
        return response.text
    else:
        raise Exception(f"Error {response.status_code}: {response.text}")

@app.post("/v1/extract-sentences")
async def extract_sentences(pdf_file: UploadFile = File(...)):
    # Save the uploaded file to a temporary PDF
    with tempfile.NamedTemporaryFile(delete=True, suffix=".pdf") as tmp:
        content = await pdf_file.read()
        tmp.write(content)
        tmp.flush()

        text = convert_pdf_to_tei(tmp.name)

        root = etree.fromstring(text.encode("utf-8"))
        ns = {"tei": "http://www.tei-c.org/ns/1.0"}

        sentences = []
        for tag in ["p", "head", "figDesc", "note"]:
            for elem in root.xpath(f".//tei:{tag}", namespaces=ns):
                content = " ".join(elem.itertext()).strip()
                if content:
                    parts = re.split(r"\.\s*", content)
                    # Remove empties and restore trailing '.' where needed
                    for part in parts:
                        if part.strip():
                            if not part.strip().endswith("."):
                                sentences.append(part.strip() + ".")
                            else:
                                sentences.append(part.strip())

    return {"sentences": sentences}

if __name__ == "__main__":
    path = "2303.15133.pdf"  # Example PDF file
    text = convert_pdf_to_tei(path)

    root = etree.fromstring(text.encode("utf-8"))
    ns = {"tei": "http://www.tei-c.org/ns/1.0"}

    sentences = []

    # Collect textual elements of interest
    for tag in ["p", "head", "figDesc", "note"]:
        for elem in root.xpath(f".//tei:{tag}", namespaces=ns):
            content = " ".join(elem.itertext()).strip()
            if content:
                parts = re.split(r"\.\s*", content)
                # Remove empties and restore trailing '.' where needed
                for part in parts:
                    if part.strip():
                        if not part.strip().endswith("."):
                            sentences.append(part.strip() + ".")
                        else:
                            sentences.append(part.strip())
                            
    print(sentences)