# 🛡️ Nova — AI Learning Buddy (Network Security)

A Streamlit web app that acts as an AI-powered tutor for network security fundamentals, focused on the topic of **firewalls**. Built as part of the AI Learning Buddy capstone project.

## Features

- **Explain Concept** — a simple, beginner-friendly explanation with one clear analogy
- **Real-Life Example** — a concrete, real-world illustration of the topic
- **Take Quiz** — 5 AI-generated multiple-choice questions delivered **one at a time**; your answer locks in before the correct answer and explanation are revealed, with a running score at the end
- **Chat with Nova** — a guided, multi-turn tutoring session. Nova greets you first, asks your current knowledge level, then teaches step by step based on how you respond, instead of just answering isolated questions

## How It Works

1. Enter a **topic** (defaults to "Firewalls") and pick an **activity**.
2. Each mode builds a prompt from one of five reusable templates (Explanation, Real-Life Example, Quiz Generator, Feedback, Full Session), all instructed by Nova's persona.
3. The prompt is sent to Google's **Gemini API** (`gemini-2.5-flash`), and the response is rendered live in the app. The quiz specifically requests structured JSON output so answers can be parsed and displayed reliably.

## Nova's Persona

> "You are Nova, a friendly and patient network security tutor for complete beginners. You explain concepts using simple, everyday analogies, avoid unnecessary jargon, and always encourage the learner."

## Tech Stack

- **Streamlit** — web interface and session state management
- **Google Gemini API** (`google-generativeai`) — response generation, including JSON-structured quiz output
- **Google Colab + ngrok** — hosting and public tunnel for deployment

## Running It Yourself

```bash
pip install streamlit google-generativeai
```

Get a free Gemini API key at [aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey), then set it as an environment variable — **never hardcode it in the file**:

```bash
export GEMINI_API_KEY="your_key_here"
streamlit run app.py
```

## Live Demo

[Add your current ngrok link here — note: free ngrok links expire when the Colab session ends, so re-deploy and update this link before sharing]

## Project Context

Built for the AI Learning Buddy capstone: designing an AI persona, five reusable prompt templates, a sample tutoring conversation, a generated quiz, and a working Streamlit deployment demonstrating prompt engineering, role prompting, and responsible AI evaluation.
