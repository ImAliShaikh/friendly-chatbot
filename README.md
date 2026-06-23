# 💬 Friendly Chatbot

A conversational AI chatbot that talks like a real friend — casual, warm, and relatable. Built to help users unwind after a long day by having a natural friendly conversation tailored to their age group.

## 🎯 Purpose

Most chatbots feel robotic and formal. Friendly Chatbot is different — it adapts its tone, language, and topics based on the user's age group, just like how you'd talk differently with a teenager vs a 50-year-old friend.

## 👥 Age Groups

| Age Group | Vibe |
|-----------|------|
| 8 – 18 | Fun older sibling energy, school & games |
| 18 – 30 | Chill college buddy, work & life talk |
| 30 – 45 | Grounded friend, career & family |
| 45 – 60 | Warm mature friend, calm & thoughtful |

## 🛠️ Tech Stack

| Layer | Technology |
|-------|------------|
| Frontend | Next.js, TypeScript, Tailwind CSS |
| Backend | FastAPI (Python) |
| LLM | Llama 3.1 8B via Groq API |
| Hosting (Frontend) | Vercel |
| Hosting (Backend) | Render |

## 🚀 Run Locally

### Backend
```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:3000`

## ⚙️ Environment Variables

Create a `.env` file inside the `backend` folder:


Get your free Groq API key at `console.groq.com`

## 📁 Project Structure


friendly-chatbot/

├── backend/

│   ├── main.py          # FastAPI server + Groq integration

│   ├── requirements.txt # Python dependencies

│   └── .env             # API keys (never commit this)

└── frontend/

├── app/

│   └── page.tsx     # Main chat UI

└── package.json



## 🔮 Upcoming Features

- 🔐 User authentication (signup & login)
- 🌐 Urdu language support
- 💾 Chat history saving
- 📊 Mood detection
- 🔄 Backup LLM for rate limit handling

## 👨‍💻 Developer

**Ali Raza Shaikh**  
CS Graduate — FAST-NUCES Karachi  
GitHub: [@ImAliShaikh](https://github.com/ImAliShaikh)
