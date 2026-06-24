from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel
from groq import Groq
from dotenv import load_dotenv
from supabase import create_client
import bcrypt
from jose import JWTError, jwt
from datetime import datetime, timedelta
import os

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Clients
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))
supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))

# Auth config
JWT_SECRET = os.getenv("JWT_SECRET")
JWT_ALGORITHM = "HS256"
JWT_EXPIRY_HOURS = 24
security = HTTPBearer()

# Age personas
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

# Models
class SignupRequest(BaseModel):
    name: str
    email: str
    password: str
    age_group: str

class LoginRequest(BaseModel):
    email: str
    password: str

class ChatRequest(BaseModel):
    message: str
    age_group: str
    history: list

# Auth helpers
def hash_password(password: str):    
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

def verify_password(plain: str, hashed: str):    
    return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))

def create_token(user_id: str, email: str):
    payload = {
        "sub": user_id,
        "email": email,
        "exp": datetime.utcnow() + timedelta(hours=JWT_EXPIRY_HOURS)
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        token = credentials.credentials
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

# Routes
@app.get("/")
def root():
    return {"status": "Friendly Chatbot backend is running!"}

@app.post("/signup")
def signup(request: SignupRequest):
    # Check if email already exists
    existing = supabase.table("users").select("*").eq("email", request.email).execute()
    if existing.data:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Hash password and save user
    hashed = hash_password(request.password)
    result = supabase.table("users").insert({
        "name": request.name,
        "email": request.email,
        "password": hashed,
        "age_group": request.age_group
    }).execute()

    user = result.data[0]
    token = create_token(str(user["id"]), user["email"])
    return {"token": token, "user": {"name": user["name"], "email": user["email"], "age_group": user["age_group"]}}

@app.post("/login")
def login(request: LoginRequest):
    # Find user
    result = supabase.table("users").select("*").eq("email", request.email).execute()
    if not result.data:
        raise HTTPException(status_code=400, detail="Invalid email or password")
    
    user = result.data[0]
    
    # Verify password
    if not verify_password(request.password, user["password"]):
        raise HTTPException(status_code=400, detail="Invalid email or password")
    
    token = create_token(str(user["id"]), user["email"])
    return {"token": token, "user": {"name": user["name"], "email": user["email"], "age_group": user["age_group"]}}

@app.get("/me")
def get_me(current_user: dict = Depends(get_current_user)):
    result = supabase.table("users").select("*").eq("email", current_user["email"]).execute()
    user = result.data[0]
    return {"name": user["name"], "email": user["email"], "age_group": user["age_group"]}

@app.post("/chat")
def chat(request: ChatRequest, current_user: dict = Depends(get_current_user)):
    system_prompt = AGE_PERSONAS.get(request.age_group, AGE_PERSONAS["18-30"])
    
    messages = [{"role": "system", "content": system_prompt}]
    for msg in request.history:
        messages.append(msg)
    messages.append({"role": "user", "content": request.message})
    
    response = groq_client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=messages,
        max_tokens=300,
        temperature=0.85
    )
    
    reply = response.choices[0].message.content
    return {"reply": reply}