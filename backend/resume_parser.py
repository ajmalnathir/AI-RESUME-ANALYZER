import spacy
import pdfplumber

nlp = spacy.load("en_core_web_sm")

def extract_text_from_pdf(file_bytes):
    text = ""
    with pdfplumber.open(file_bytes) as pdf:
        for page in pdf.pages:
            text += page.extract_text() or ""
    return text.lower()

def extract_skills(text, required_skills):
    found = set()
    doc = nlp(text)

    for skill in required_skills:
        if skill.lower() in text:
            found.add(skill)

    for token in doc:
        if token.lemma_ in required_skills:
            found.add(token.lemma_)

    return list(found)
