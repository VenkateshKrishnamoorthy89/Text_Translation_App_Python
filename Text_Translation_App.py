# -*- coding: utf-8 -*-
"""
Created on Sun Mar 30 18:14:58 2025

@author: Venkatesh Krishnamoorthy
""" 
import streamlit as st
from gtts import gTTS
import tempfile
import os
import openai
from PyPDF2 import PdfReader
from docx import Document
import pandas as pd

# Set your OpenAI API key
openai.api_key = st.secrets["openai"]["api_key"]

# Supported languages for translation (language: code for gTTS)
LANGUAGES = {
    "English": "en",
    "French": "fr",
    "Spanish": "es",
    "German": "de",
    "Hindi": "hi",
    "Chinese": "zh",
    "Japanese": "ja",
    "Korean": "ko",
    "Arabic": "ar",
    "Russian": "ru",
    "Tamil": "ta"
}

# Function to call GPT-3.5-turbo for translation
def translate_text(text, target_language):
    prompt = f"Translate the following text to {target_language}:\n{text}"
   # response = openai.ChatCompletion.create(
   #     model="gpt-3.5-turbo",
   #    messages=[
   #       {"role": "user", "content": prompt}
   #    ]
   #  )
    
response = openai.chat.completions.create(
    model="gpt-4",
    messages=[{"role": "user", "content": prompt}]
)
    return response.choices[0].message['content'].strip()

# Function to convert text to speech using gTTS
def text_to_speech(text, lang_code):
    tts = gTTS(text=text, lang=lang_code)
    temp_audio = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
    tts.save(temp_audio.name)
    return temp_audio.name

# Extract text from uploaded file
def extract_text_from_file(uploaded_file):
    if uploaded_file.type == "application/pdf":
        reader = PdfReader(uploaded_file)
        text = "\n".join([page.extract_text() for page in reader.pages if page.extract_text()])
    elif uploaded_file.type == "text/plain":
        text = uploaded_file.read().decode("utf-8")
    elif uploaded_file.type in ["application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "text/csv"]:
        if uploaded_file.type == "text/csv":
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)
        text = ' '.join(df.astype(str).apply(lambda row: ' '.join(row), axis=1))
    elif uploaded_file.type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
        doc = Document(uploaded_file)
        text = "\n".join([para.text for para in doc.paragraphs])
    else:
        text = ""
    return text

# Streamlit UI
st.title("Multilingual Text Translator and Speech Generator")

input_method = st.radio("Choose input method:", ("Enter Text", "Upload File"))

user_text = ""
if input_method == "Enter Text":
    user_text = st.text_area("Enter the text you want to translate:")
else:
    uploaded_file = st.file_uploader("Upload a file (PDF, TXT, CSV, Excel, DOCX):", type=["pdf", "txt", "csv", "xlsx", "docx"])
    if uploaded_file is not None:
        user_text = extract_text_from_file(uploaded_file)
        st.text_area("Extracted Text:", user_text, height=200)

if user_text:
    target_language = st.selectbox("Select language to translate to:", list(LANGUAGES.keys()))
    if st.button("Translate and Convert to Speech"):
        try:
            with st.spinner("Translating..."):
                translated_text = translate_text(user_text, target_language)
            st.success("Translation completed!")
            st.text_area("Translated Text:", translated_text, height=200)

            with st.spinner("Converting text to speech..."):
                audio_file_path = text_to_speech(translated_text, LANGUAGES[target_language])

            st.audio(audio_file_path, format="audio/mp3")
            with open(audio_file_path, "rb") as file:
                st.download_button(
                    label="Download Audio",
                    data=file,
                    file_name="translated_audio.mp3",
                    mime="audio/mp3"
                )
            os.remove(audio_file_path)
        except Exception as e:
            st.error(f"An error occurred: {e}")
else:
    st.info("Please enter text or upload a file to begin.")
