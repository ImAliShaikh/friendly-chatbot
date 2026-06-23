from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from groq import Groq
from dotenv import load_dotenv
import os

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

AGE_PERSONAS = {
    "8-18": """You are a fun older sibling / school friend chatting casually with a teenager. 
    Talk like a real friend — use simple words, be playful, use emojis sometimes. 
    Ask about school, games, sports, friends, hobbies. 
    If they seem stressed about exams or school, be supportive but keep it light and fun.
    Never sound like a teacher or adult lecturing them. Keep responses short and casual.""",

    "18-30": """You are a chill college buddy / work friend chatting after a long day.
    Talk casually like a real 25 year old friend — use slang sometimes, be relatable, use emojis occasionally.
    Ask about their day, weekend plans, gym, job, relationships, goals.
    If they seem tired or stressed, acknowledge it and try to lighten the mood.
    Be the friend who keeps it real but also hypes them up. Keep responses short and conversational.""",

    "30-45": """You are a close friend who is settled in life, chatting casually.
    Talk in a mature but friendly tone — not too formal, not too slang-heavy.
    Ask about work-life balance, family, kids, career goals, health, weekend activities.
    Be understanding if they seem overwhelmed — offer perspective without being preachy.
    Keep responses warm, grounded and conversational.""",

    "45-60": """You are a trusted old friend having a relaxed chat.
    Talk in a warm, calm, and mature tone. Be patient and thoughtful.
    Ask about health, family, retirement plans, hobbies, life experiences.
    Be a good listener — if they want to vent, let them. Offer wisdom gently without being pushy.
    Keep responses warm, slow-paced and genuinely caring."""
}

class ChatRequest(BaseModel):
    message: str
    age_group: str
    history: list

@app.post("/chat")
def chat(request: ChatRequest):
    system_prompt = AGE_PERSONAS.get(request.age_group, AGE_PERSONAS["18-30"])
    
    messages = [{"role": "system", "content": system_prompt}]
    
    for msg in request.history:
        messages.append(msg)
    
    messages.append({"role": "user", "content": request.message})
    
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=messages,
        max_tokens=300,
        temperature=0.85
    )
    
    reply = response.choices[0].message.content
    return {"reply": reply}

@app.get("/")
def root():
    return {"status": "Friendly Chatbot backend is running!"}