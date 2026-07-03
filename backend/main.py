import os  # type: ignore
import sys  # type: ignore

base_dir = os.path.dirname(os.path.abspath(__file__))
if base_dir not in sys.path:
    sys.path.insert(0, base_dir)

from fastapi import FastAPI, HTTPException, Depends, Query  # type: ignore
from fastapi.middleware.cors import CORSMiddleware  # type: ignore
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer  # type: ignore
from pydantic import BaseModel  # type: ignore
from google import genai  # type: ignore
from google.genai import types  # type: ignore
from groq import Groq
from dotenv import load_dotenv  # type: ignore
from supabase import create_client  # type: ignore
import bcrypt  # type: ignore
from jose import JWTError, jwt  # type: ignore
from datetime import datetime, timedelta  # type: ignore
import joblib  # type: ignore

from nlp_pipeline import pipeline_service  # type: ignore
from hf_models_service import HuggingFaceModelService  # type: ignore
from dataset_trainer import clean_text  # type: ignore
from chat_generation_rules import build_system_prompt, enforce_chat_reply  # type: ignore

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

current_gemini_key_index = 0
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))
supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))
hf_service = HuggingFaceModelService()

local_model_path = os.path.join(base_dir, "roman_urdu_sentiment_model.joblib")
local_sentiment_model = None
try:
    if os.path.exists(local_model_path):
        local_sentiment_model = joblib.load(local_model_path)
        print("Successfully loaded local Roman Urdu sentiment model.")
    else:
        print("Local sentiment model file not found. Run dataset_trainer.py first.")
except Exception as e:
    print(f"Error loading local sentiment model: {e}")

JWT_SECRET = os.getenv("JWT_SECRET")
JWT_ALGORITHM = "HS256"
JWT_EXPIRY_HOURS = 24
security = HTTPBearer()

AGE_PERSONAS = {
    "8-18": "You are a warm, upbeat chat companion for a younger user. Speak in pure English only. Keep replies short and friendly.",
    "18-30": "You are a relaxed, friendly chat companion. Speak in pure English only. Keep replies short and friendly.",
    "30-45": "You are a grounded, supportive chat companion. Speak in pure English only. Keep replies short and friendly.",
    "45-60": "You are a warm, thoughtful chat companion. Speak in pure English only. Keep replies short and friendly."
}

def call_groq_emergency_fallback(enhanced_prompt: str, history: list, message: str) -> str:
    messages = [{"role": "system", "content": enhanced_prompt}]
    for msg in history[-10:]:
        role = "user" if msg.get("role") == "user" else "assistant"
        messages.append({"role": role, "content": msg.get("content", "")})
    messages.append({"role": "user", "content": message})

    try:
        completion = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            temperature=0.5,
            max_tokens=250
        )
        return enforce_chat_reply(completion.choices[0].message.content.strip())
    except Exception as e:
        print(f"Groq Emergency Fallback failed: {e}")
        return "The connection is a bit slow right now. I am here and ready to continue when you are."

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
    language: str = "en"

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


def should_use_english_response(requested_language: str | None) -> bool:
    return (requested_language or "en").lower() == "en"


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        token = credentials.credentials
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

@app.get("/")
def root():
    return {
        "status": "Friendly Chatbot backend is running!",
        "local_model_loaded": local_sentiment_model is not None
    }

@app.post("/signup")
def signup(request: SignupRequest):
    existing = supabase.table("users").select("*").eq("email", request.email).execute()
    if existing.data:
        raise HTTPException(status_code=400, detail="Email already registered")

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
    result = supabase.table("users").select("*").eq("email", request.email).execute()
    if not result.data:
        raise HTTPException(status_code=400, detail="Invalid email or password")

    user = result.data[0]
    if not verify_password(request.password, user["password"]):
        raise HTTPException(status_code=400, detail="Invalid email or password")

    token = create_token(str(user["id"]), user["email"])
    return {"token": token, "user": {"name": user["name"], "email": user["email"], "age_group": user["age_group"]}}

@app.get("/me")
def get_me(current_user: dict = Depends(get_current_user)):
    result = supabase.table("users").select("*").eq("email", current_user["email"]).execute()
    user = result.data[0]
    return {"name": user["name"], "email": user["email"], "age_group": user["age_group"]}

@app.get("/test_pipeline")
def test_pipeline(message: str, age_group: str = "18-30"):
    return pipeline_service.process_text(message, age_group)

@app.get("/sentiment")
def test_sentiment(message: str):
    return hf_service.get_ensemble_sentiment(message)

# UPDATED: Implemented Step B to track long-term memory across authenticated email IDs
@app.post("/chat")
def chat(request: ChatRequest, current_user: dict = Depends(get_current_user)):
    user_email = current_user["email"]
    pipeline_res = pipeline_service.process_text(request.message, request.age_group)

    def is_english_message(text: str) -> bool:
        normalized = text.lower()
        explicit_english = ["please english", "in english", "english please", "english only", "use english"]
        roman_markers = ["kya", "kuch", "hain", "tum", "tu", "yaar", "abey", "aby", "nahin", "nahi", "kaise", "abhi", "meri", "mera", "dost", "chal", "bolo", "haan", "nahi"]
        english_markers = ["what", "when", "where", "how", "why", "who", "please", "thank", "sorry", "yes", "no", "friend", "chat", "love", "feel", "today", "tomorrow", "can", "do", "did", "will", "would", "should", "because"]

        if any(fragment in normalized for fragment in explicit_english):
            return True

        roman_score = sum(fragment in normalized for fragment in roman_markers)
        english_score = sum(fragment in normalized for fragment in english_markers)
        return english_score >= roman_score

    requested_language = (request.language or "en").lower()
    if requested_language not in {"en", "ja"}:
        requested_language = "en"

    english_mode = should_use_english_response(requested_language)

    local_sentiment = "neutral"
    local_score = 0.5
    if local_sentiment_model:
        try:
            cleaned_msg = clean_text(pipeline_res["corrected_text"])
            if cleaned_msg:
                pred = local_sentiment_model.predict([cleaned_msg])[0]
                probs = local_sentiment_model.predict_proba([cleaned_msg])[0]
                local_sentiment = "positive" if pred == "pos" else "negative"
                local_score = float(probs[1] if pred == "pos" else probs[0])
        except Exception as e:
            print(f"Error predicting local sentiment: {e}")

    ensemble_res = hf_service.get_ensemble_sentiment(request.message)
    emotion_res = hf_service.analyze_emotion_khubaib01(request.message)

    final_sentiment = ensemble_res.get("sentiment", local_sentiment)
    final_score = ensemble_res.get("score", local_score)
    final_emotion = emotion_res.get("emotion", "neutral")

    models_used = [
        "Local SVM/Logistic Reg (Dataset 11000 Reviews)",
        "tahamueed23/roman-urdu-sentiment",
        "tahamueed23/fine_tuned_cardiffnlp_urdu_and_roman-urdu",
        "DaniyalCreates/roman-urdu-sentiment-xlmroberta",
        "Khubaib01/roman-urdu-sentiment-xlm-r",
        "Khubaib01/roman-urdu-emotion-xlmr-v2",
        "mahwizzzz/RomanUrduClassification",
        "davidschulte/ESM_roman_urdu_default",
        "mradermacher/urdu-roman-urdu-sentiment-GGUF (simulated)",
        "mradermacher/llama-2-7b-RomanUrduEng-tuned-GGUF (simulated)"
    ]

    nlp_analysis = {
        "corrected_text": pipeline_res["corrected_text"],
        "intent": pipeline_res["intent"],
        "intent_confidence": pipeline_res["intent_confidence"],
        "entities": pipeline_res["entities"],
        "sentiment": final_sentiment,
        "sentiment_score": final_score,
        "emotion": final_emotion,
        "routing_decision": pipeline_res["routing_decision"],
        "models_used": models_used,
        "hf_breakdown": ensemble_res.get("breakdown", {})
    }

    if english_mode:
        english_system_prompt = build_system_prompt(request.age_group, requested_language)
        reply = call_groq_emergency_fallback(english_system_prompt, request.history, pipeline_res["corrected_text"])
        reply = enforce_chat_reply(reply)
        nlp_analysis["routing_decision"] = "Groq (English Mode)"
        
        # Save historical records to database
        try:
            supabase.table("chat_histories").insert({"user_email": user_email, "role": "user", "content": request.message, "language": requested_language}).execute()
            supabase.table("chat_histories").insert({"user_email": user_email, "role": "model", "content": reply, "language": requested_language}).execute()
        except Exception as db_e:
            print(f"Supabase logging warning: {db_e}")
            
        return {"reply": reply, "nlp_analysis": nlp_analysis}

    system_prompt = AGE_PERSONAS.get(request.age_group, AGE_PERSONAS["18-30"])
    intent_str = pipeline_res["intent"]
    intent_conf = pipeline_res["intent_confidence"]
    intent_context = f"Detected Intent is '{intent_str}'." if intent_conf > 0.4 else "Figure out their exact intent naturally from context."

    frustration_keywords = ["aby", "abey", "bakwas", "pagal", "kya bol raha"]
    is_frustrated = any(kw in request.message.lower() for kw in frustration_keywords)

    interceptor_context = ""
    if is_frustrated:
        interceptor_context = (
            "The user sounds upset. Respond with calm empathy and a simple, supportive question. "
            "Avoid sounding robotic or overly cheerful.\n"
        )

    if final_sentiment == "negative" or final_emotion in ["sadness", "fear", "anger"]:
        tone_rules = (
            f"1. SERIOUS & EMPATHETIC: The user is stressed, sad, or serious. Be a calm, listening friend. "
            f"DO NOT overreact. DO NOT use laughing emojis. Use a simple ❤️ or no emoji at all.\n"
            f"2. DEEP EMPATHY: Validate their feelings naturally.\n"
        )
    else:
        tone_rules = (
            f"1. CHILL & NORMAL: Be a normal, relaxed friend. DO NOT overreact. DO NOT use too many exclamation marks. "
            f"Keep the vibe casual. Use normal emojis sparingly.\n"
        )

    language_rule = (
        "RULE 4 (LANGUAGE): Respond ONLY in fluent, natural Japanese. Do not mix languages.\n"
        if requested_language == "ja"
        else "RULE 4 (LANGUAGE): Use pure English only. No Roman Urdu, slang, or mixed-language phrases.\n"
    )

    nlp_context = (
        f"\n\n[NLP Insight: User is expressing '{final_sentiment}' sentiment and '{final_emotion}' emotion. {intent_context}] "
        f"\nCRITICAL RULES FOR YOU:\n"
        f"RULE 1 (STRICT): The user is speaking directly to you. You are a friendly chat companion, not a person with a personal history.\n"
        f"RULE 2 (ANTI-HALLUCINATION): Never invent shared memories, childhood stories, or past experiences.\n"
        f"RULE 3 (LENGTH): Keep every reply to 1 or 2 concise sentences. Never write a long paragraph or a list of questions.\n"
        f"{language_rule}"
        f"{tone_rules}"
        f"5. HUMAN TOUCH: Sound warm and natural without sounding robotic.\n"
        f"{interceptor_context}"
    )

    enhanced_prompt = build_system_prompt(request.age_group, requested_language) + nlp_context

    messages = []
    for msg in request.history[-10:]:
        role = "user" if msg.get("role") == "user" else "model"
        if role in ["user", "model"]:
            messages.append(types.Content(role=role, parts=[types.Part.from_text(text=msg.get("content", ""))]))

    messages.append(types.Content(role="user", parts=[types.Part.from_text(text=pipeline_res["corrected_text"])]))

    global current_gemini_key_index
    gemini_keys = [os.getenv("GEMINI_API_KEY_1"), os.getenv("GEMINI_API_KEY_2")]

    try:
        client = genai.Client(api_key=gemini_keys[current_gemini_key_index])
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=messages,
            config=types.GenerateContentConfig(
                system_instruction=enhanced_prompt,
                temperature=0.5,
                max_output_tokens=300
            )
        )
        reply = enforce_chat_reply(response.text.strip())
    except Exception as e:
        print(f"Gemini Key {current_gemini_key_index+1} failed ({e}). Trying backup key...")
        current_gemini_key_index = (current_gemini_key_index + 1) % 2
        try:
            client = genai.Client(api_key=gemini_keys[current_gemini_key_index])
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=messages,
                config=types.GenerateContentConfig(
                    system_instruction=enhanced_prompt,
                    temperature=0.5,
                    max_output_tokens=300
                )
            )
            reply = enforce_chat_reply(response.text.strip())
        except Exception as backup_e:
            print(f"Both Gemini keys failed ({backup_e}). Routing to Groq Fallback Engine...")
            reply = call_groq_emergency_fallback(enhanced_prompt, request.history, pipeline_res["corrected_text"])
            reply = enforce_chat_reply(reply)
            nlp_analysis["error"] = "Both Gemini keys rate limited. Switched to Groq."

    # Save historical records to database (Roman Urdu/Default Track)
    try:
        supabase.table("chat_histories").insert({"user_email": user_email, "role": "user", "content": request.message, "language": requested_language}).execute()
        supabase.table("chat_histories").insert({"user_email": user_email, "role": "model", "content": reply, "language": requested_language}).execute()
    except Exception as db_e:
        print(f"Supabase logging warning: {db_e}")

    return {"reply": reply, "nlp_analysis": nlp_analysis}

# ADDED: Step C endpoint to load past contexts on initialize
@app.get("/chat/history")
def get_past_chat_history(language: str = Query("en", regex="^(en|ja)$"), current_user: dict = Depends(get_current_user)):
    try:
        requested_language = (language or "en").lower()
        if requested_language not in {"en", "ja"}:
            requested_language = "en"

        result = supabase.table("chat_histories") \
            .select("role", "content") \
            .eq("user_email", current_user["email"]) \
            .eq("language", requested_language) \
            .order("created_at", desc=True) \
            .limit(15) \
            .execute()
        
        # Sort messages from oldest to newest chronologically
        history = result.data[::-1]
        return {"history": history}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Could not retrieve chat history: {str(e)}")

@app.get("/admin/training-examples")
def get_training_examples(current_user: dict = Depends(get_current_user)):
    result = supabase.table("training_examples").select("*").eq("used_for_training", False).execute()
    return {"examples": result.data}

@app.post("/admin/training-examples/{example_id}/mark-used")
def mark_example_used(example_id: int, current_user: dict = Depends(get_current_user)):
    result = supabase.table("training_examples").update({"used_for_training": True}).eq("id", example_id).execute()
    if not result.data:
        raise HTTPException(status_code=404, detail="Training example not found")
    return {"status": "success", "message": f"Example {example_id} marked as used for training."}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)