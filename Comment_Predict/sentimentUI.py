import tkinter as tk
from tkinter import messagebox
from tensorflow.keras.models import load_model
import joblib
import numpy as np
from scipy.sparse import hstack
import re

model = load_model("sentiment_model.keras")
vectorizer = joblib.load("vectorizer.pkl")
scaler = joblib.load("scaler.pkl")

def clean_text(text):
    text = re.sub(r"https?://\S+", "", text)
    return text.lower()

def has_positive_emoji(text):
    return int(any(e in text for e in ['👍', '❤️', '😍', '🔥', '😄', '😁', '😊']))

def has_negative_emoji(text):
    return int(any(e in text for e in ['👎', '😡', '🤮', '😠', '😤', '🥱']))

def has_negative_words(text):
    return int(bool(re.search(r'bad|sucks|boring|annoying|awful|terrible|poor|hate|dislike|lame|worst|useless|ridiculous|dull|cringe|pointless|broken|repetitive|slow|execution|pacing|editing', text, re.IGNORECASE)))

def has_thank_you(text):
    return int(bool(re.search(r'thanks|thank you|awesome|great|nice|excellent|well done|perfect|love|amazing|fantastic|brilliant|superb|cool|beautiful|incredible|wonderful|outstanding|enjoyed|intro|visuals|idea|style|ending|good', text, re.IGNORECASE)))

def predict_sentiment(comment):
    cleaned = clean_text(comment)
    vec = vectorizer.transform([cleaned])

    meta = [[
        has_positive_emoji(comment),
        has_negative_emoji(comment),
        has_thank_you(comment),
        has_negative_words(comment),
        len(comment.split())
    ]]
    meta_scaled = scaler.transform(meta)
    vec_full = hstack([vec, meta_scaled])

    probs = model.predict(vec_full.toarray())[0]
    labels = ['negative', 'neutral', 'positive']
    return labels[np.argmax(probs)]

def analyze():
    text = entry.get("1.0", tk.END).strip()
    if not text:
        messagebox.showinfo("Chyba", "Zadej komentář!")
        return
    result = predict_sentiment(text)
    messagebox.showinfo("Výsledek", f"Predikovaný sentiment: {result}")

root = tk.Tk()
root.title("🎬 YouTube Sentiment Analyzer")
root.geometry("500x300")

label = tk.Label(root, text="Zadej YouTube komentář:", font=("Arial", 12))
label.pack(pady=10)

entry = tk.Text(root, height=7, width=50)
entry.pack()

analyze_button = tk.Button(root, text="Analyzuj sentiment", command=analyze, font=("Arial", 12), bg="#4CAF50", fg="white")
analyze_button.pack(pady=15)

root.mainloop()
