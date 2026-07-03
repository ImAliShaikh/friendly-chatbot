"use client";
import { useState, useRef, useEffect } from "react";
import { useRouter } from "next/navigation";

type Message = { role: "user" | "assistant"; content: string };

export default function Chat() {
  const router = useRouter();
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [user, setUser] = useState<{ name: string; email: string; age_group: string } | null>(null);
  const [language, setLanguage] = useState<"en" | "ja">("en");
  const [hasLoadedHistory, setHasLoadedHistory] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);

  const loadChatHistory = async (selectedLanguage: "en" | "ja") => {
    const token = localStorage.getItem("token");
    const userData = localStorage.getItem("user");
    if (!token || !userData) {
      router.push("/login");
      return;
    }
    const parsedUser = JSON.parse(userData);
    setUser(parsedUser);
    setMessages([]);
    setHasLoadedHistory(false);

    try {
      const res = await fetch(`http://localhost:8000/chat/history?language=${selectedLanguage}`, {
        method: "GET",
        headers: {
          "Authorization": `Bearer ${token}`,
        },
      });
      const data = await res.json();

      if (res.ok && data.history && data.history.length > 0) {
        const formattedHistory = data.history.map((msg: any) => ({
          role: msg.role === "model" ? "assistant" : "user",
          content: msg.content,
        }));
        setMessages(formattedHistory);
        setHasLoadedHistory(true);
      } else {
        setMessages([{ role: "assistant", content: getGreeting(parsedUser.age_group, parsedUser.name, selectedLanguage) }]);
        setHasLoadedHistory(false);
      }
    } catch (err) {
      console.error("Error fetching chat history from backend:", err);
      setMessages([{ role: "assistant", content: getGreeting(parsedUser.age_group, parsedUser.name, selectedLanguage) }]);
      setHasLoadedHistory(false);
    }
  };

  useEffect(() => {
    loadChatHistory(language);
  }, [router, language]);

  useEffect(() => {
    if (!user || hasLoadedHistory) return;
    setMessages([{ role: "assistant", content: getGreeting(user.age_group, user.name, language) }]);
  }, [language, user, hasLoadedHistory]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  const getGreeting = (age: string, name: string, selectedLanguage: "en" | "ja" = "en") => {
    const firstName = name.split(" ")[0];
    if (selectedLanguage === "ja") {
      if (age === "8-18") return `こんにちは、${firstName}! 👋 今日は学校はどうでしたか？`;
      if (age === "18-30") return `やあ、${firstName}! 👊 今日はどうでしたか？`;
      if (age === "30-45") return `こんにちは、${firstName}! お会いできてうれしいです。最近どうですか？`;
      return `こんにちは、${firstName}! どうぞお掛けください。最近どうですか？`;
    }
    if (age === "8-18") return `Heyyy ${firstName}! 👋 What's up? How was school today?`;
    if (age === "18-30") return `Yooo ${firstName}! 👊 What's good? How's your day been?`;
    if (age === "30-45") return `Hey ${firstName}! Good to see you. How's everything going?`;
    return `Hello ${firstName}! Come on in, take a seat. What's going on in life these days?`;
  };

  const getAgeLabel = (age: string) => {
    const map: Record<string, string> = {
      "8-18": "🎮 8–18", "18-30": "🔥 18–30",
      "30-45": "💼 30–45", "45-60": "🌿 45–60",
    };
    return map[age] || age;
  };

  const logout = () => {
    localStorage.removeItem("token");
    localStorage.removeItem("user");
    router.push("/login");
  };

  const sendMessage = async () => {
    if (!input.trim() || loading || !user) return;
    const token = localStorage.getItem("token");
    const selectedLanguage = language;
    const userMessage: Message = { role: "user", content: input };
    const updatedMessages = [...messages, userMessage];
    setMessages(updatedMessages);
    setInput("");
    setLoading(true);
    try {
      const res = await fetch("http://localhost:8000/chat", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "Authorization": `Bearer ${token}`,
        },
        body: JSON.stringify({
          message: input,
          age_group: user.age_group,
          history: messages.map((m) => ({ role: m.role === "assistant" ? "model" : "user", content: m.content })),
          language: selectedLanguage,
        }),
      });
      const data = await res.json();
      if (res.status === 401) {
        localStorage.removeItem("token");
        localStorage.removeItem("user");
        router.push("/login");
        return;
      }
      setMessages([...updatedMessages, { role: "assistant", content: data.reply }]);
    } catch {
      setMessages([...updatedMessages, { role: "assistant", content: "Oops, something went wrong! Try again." }]);
    }
    setLoading(false);
  };

  if (!user) return null;

  const hasText = input.trim().length > 0;
  const activeStreamLabel = language === "en" ? "English Stream" : "日本語ストリーム";

  return (
    <div className="chat-app">
      <div className="chat-panel">
        <aside className="chat-sidebar">
          <div className="sidebar-brand">
            <div>
              <div className="sidebar-badge">New Partner</div>
              <div className="sidebar-welcome">Conversations reimagined</div>
            </div>
            <button className="sidebar-new">New Partner</button>
          </div>

          <div className="sidebar-search">
            <input placeholder="Search chats" />
          </div>

          <div className="sidebar-list">
            <button className="sidebar-item sidebar-item--active">Pitch Deck Structure</button>
          </div>

          <div className="sidebar-footer">
            <div className="user-chip">{user.name.split(" ")[0]}</div>
            <button className="logout-text" onClick={logout}>Logout</button>
          </div>
        </aside>

        <main className="chat-main">
          <div className="chat-header">
            <div>
              <div className="chat-title">Chat Companion</div>
              <div className="chat-subtitle">{activeStreamLabel} • {getAgeLabel(user.age_group)}</div>
            </div>
            <div className="language-pill-group">
              <button className={language === "en" ? "language-pill active" : "language-pill"} onClick={() => setLanguage("en")}>EN</button>
              <button className={language === "ja" ? "language-pill active" : "language-pill"} onClick={() => setLanguage("ja")}>JP</button>
            </div>
          </div>

          <div className="chat-messages">
            {messages.map((msg, i) => (
              <div key={i} className={msg.role === "user" ? "message-row user" : "message-row assistant"} style={{ animationDelay: `${i * 35}ms` }}>
                {msg.role === "assistant" && <span className="message-icon">🤖</span>}
                <div className="message-card">
                  <p>{msg.content}</p>
                </div>
                {msg.role === "user" && <span className="message-icon user">👤</span>}
              </div>
            ))}

            {loading && (
              <div className="message-row assistant typing">
                <span className="message-icon">🤖</span>
                <div className="typing-card">
                  <span className="typing-dot" />
                  <span className="typing-dot" />
                  <span className="typing-dot" />
                </div>
              </div>
            )}

            <div ref={bottomRef} />
          </div>

          <div className="chat-input-bar">
            <div className={hasText ? "chat-input chat-input--active" : "chat-input"}>
              <input
                type="text"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={(e) => e.key === "Enter" && sendMessage()}
                placeholder="Ask something like: What should I write next?"
              />
            </div>
            <button className={hasText && !loading ? "send-button active" : "send-button"} onClick={sendMessage} disabled={loading || !hasText}>
              Send
            </button>
          </div>
        </main>
      </div>

      <style>{`
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        :global(body) {
          margin: 0;
          min-height: 100vh;
          font-family: 'Inter', sans-serif;
          background: radial-gradient(circle at top left, rgba(102,126,234,0.18), transparent 20%),
                      radial-gradient(circle at bottom right, rgba(255,255,255,0.08), transparent 18%),
                      #05060e;
          color: #f4f7ff;
        }

        * { box-sizing: border-box; }

        .chat-app {
          min-height: 100vh;
          padding: 1.25rem;
          display: flex;
          justify-content: center;
          align-items: center;
        }

        .chat-panel {
          width: min(100%, 1280px);
          display: grid;
          grid-template-columns: 280px 1fr;
          gap: 1.25rem;
        }

        .chat-sidebar {
          display: flex;
          flex-direction: column;
          gap: 1rem;
          min-height: 88vh;
          padding: 1.25rem;
          border-radius: 30px;
          background: rgba(9, 12, 24, 0.94);
          border: 1px solid rgba(255,255,255,0.06);
          box-shadow: 0 32px 70px rgba(0, 0, 0, 0.35);
          backdrop-filter: blur(24px);
        }

        .sidebar-brand {
          display: flex;
          align-items: flex-start;
          justify-content: space-between;
          gap: 1rem;
        }

        .sidebar-badge {
          font-size: 1.4rem;
          font-weight: 700;
          letter-spacing: -0.03em;
          color: #ffffff;
        }

        .sidebar-welcome {
          margin-top: 0.35rem;
          color: rgba(255,255,255,0.65);
          font-size: 0.92rem;
        }

        .sidebar-new {
          border: none;
          border-radius: 999px;
          padding: 0.7rem 1rem;
          background: rgba(102,126,234,0.14);
          color: #dfe7ff;
          cursor: pointer;
          font-weight: 600;
        }

        .sidebar-search input {
          width: 100%;
          border: 1px solid rgba(255,255,255,0.08);
          border-radius: 18px;
          padding: 0.95rem 1rem;
          background: rgba(255,255,255,0.04);
          color: #eef2ff;
          outline: none;
        }

        .sidebar-search input::placeholder {
          color: rgba(255,255,255,0.45);
        }

        .sidebar-list {
          display: flex;
          flex-direction: column;
          gap: 0.7rem;
        }

        .sidebar-item {
          width: 100%;
          border: none;
          text-align: left;
          padding: 0.95rem 1rem;
          border-radius: 18px;
          background: rgba(255,255,255,0.03);
          color: #dfe7ff;
          cursor: pointer;
          transition: background 0.2s ease, transform 0.2s ease;
        }

        .sidebar-item:hover,
        .sidebar-item--active {
          background: rgba(102,126,234,0.16);
          transform: translateX(2px);
        }

        .sidebar-footer {
          margin-top: auto;
          display: flex;
          flex-direction: column;
          gap: 0.75rem;
          padding-top: 1rem;
          border-top: 1px solid rgba(255,255,255,0.06);
        }

        .user-chip {
          padding: 0.95rem 1rem;
          border-radius: 18px;
          background: rgba(255,255,255,0.05);
          color: #eef2ff;
          font-weight: 600;
        }

        .logout-text {
          border: none;
          background: transparent;
          color: rgba(255,255,255,0.75);
          cursor: pointer;
          text-align: left;
          font-size: 0.95rem;
        }

        .chat-main {
          display: flex;
          flex-direction: column;
          gap: 1rem;
          min-height: 88vh;
          padding: 1.25rem;
          border-radius: 30px;
          background: rgba(14, 18, 36, 0.94);
          border: 1px solid rgba(255,255,255,0.06);
          box-shadow: 0 32px 80px rgba(0,0,0,0.3);
          backdrop-filter: blur(24px);
        }

        .chat-header {
          display: flex;
          align-items: center;
          justify-content: space-between;
          gap: 1rem;
          padding: 1rem 1.2rem;
          border-radius: 22px;
          background: rgba(255,255,255,0.03);
          border: 1px solid rgba(255,255,255,0.07);
        }

        .chat-title {
          font-size: 1.35rem;
          font-weight: 700;
          color: #fff;
        }

        .chat-subtitle {
          margin-top: 0.35rem;
          color: rgba(255,255,255,0.66);
          font-size: 0.92rem;
        }

        .language-pill-group {
          display: inline-flex;
          gap: 0.5rem;
          background: rgba(255,255,255,0.05);
          padding: 0.25rem;
          border-radius: 999px;
          border: 1px solid rgba(255,255,255,0.08);
        }

        .language-pill {
          border: none;
          border-radius: 999px;
          padding: 0.55rem 0.9rem;
          background: transparent;
          color: rgba(255,255,255,0.75);
          cursor: pointer;
          font-weight: 600;
          transition: background 0.18s ease, color 0.18s ease;
        }

        .language-pill.active {
          background: rgba(102,126,234,0.95);
          color: #fff;
        }

        .chat-messages {
          flex: 1;
          display: flex;
          flex-direction: column;
          gap: 1rem;
          padding: 1rem 0.5rem;
          overflow-y: auto;
        }

        .message-row {
          display: flex;
          align-items: flex-end;
          gap: 0.75rem;
          opacity: 0;
          animation: fadeIn 0.32s ease forwards;
        }

        .message-row.assistant {
          justify-content: flex-start;
        }

        .message-row.user {
          justify-content: flex-end;
        }

        .message-icon {
          display: grid;
          place-items: center;
          width: 42px;
          height: 42px;
          border-radius: 16px;
          background: rgba(255,255,255,0.06);
          font-size: 1rem;
          color: #ffffff;
        }

        .message-icon.user {
          background: rgba(102,126,234,0.18);
        }

        .message-card {
          max-width: 72%;
          padding: 1rem 1.15rem;
          border-radius: 26px;
          background: rgba(255,255,255,0.05);
          border: 1px solid rgba(255,255,255,0.08);
          color: #edf2ff;
          line-height: 1.7;
          box-shadow: 0 18px 36px rgba(0,0,0,0.22);
          backdrop-filter: blur(16px);
        }

        .message-row.user .message-card {
          background: linear-gradient(135deg, rgba(102,126,234,0.95), rgba(118,75,162,0.95));
          color: #ffffff;
          border: 1px solid rgba(126,87,194,0.22);
        }

        .typing {
          opacity: 1 !important;
          animation: none !important;
        }

        .typing-card {
          display: inline-flex;
          align-items: center;
          gap: 0.55rem;
          padding: 0.85rem 1rem;
          border-radius: 26px;
          background: rgba(255,255,255,0.08);
          border: 1px solid rgba(255,255,255,0.08);
          box-shadow: inset 0 0 0 1px rgba(255,255,255,0.02);
        }

        .typing-dot {
          width: 10px;
          height: 10px;
          border-radius: 999px;
          background: rgba(255,255,255,0.75);
          animation: typingPulse 1.2s ease-in-out infinite;
        }

        .typing-dot:nth-child(2) {
          animation-delay: 0.16s;
        }

        .typing-dot:nth-child(3) {
          animation-delay: 0.32s;
        }

        .chat-input-bar {
          display: grid;
          grid-template-columns: 1fr auto;
          gap: 1rem;
          align-items: center;
        }

        .chat-input {
          width: 100%;
          border-radius: 22px;
          padding: 0.2rem;
          background: rgba(255,255,255,0.04);
          border: 1px solid rgba(255,255,255,0.08);
          transition: box-shadow 0.2s ease, border-color 0.2s ease;
        }

        .chat-input--active {
          box-shadow: 0 0 0 1px rgba(102,126,234,0.18);
          border-color: rgba(102,126,234,0.24);
        }

        .chat-input input {
          width: 100%;
          border: none;
          background: transparent;
          outline: none;
          color: #f4f7ff;
          padding: 1rem 1rem;
          font-size: 0.98rem;
        }

        .chat-input input::placeholder {
          color: rgba(255,255,255,0.48);
        }

        .send-button {
          border: none;
          border-radius: 22px;
          padding: 0.95rem 1.4rem;
          min-width: 130px;
          font-weight: 700;
          color: rgba(255,255,255,0.65);
          background: rgba(255,255,255,0.05);
          cursor: default;
          transition: transform 0.18s ease, background 0.18s ease, color 0.18s ease;
        }

        .send-button.active {
          background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
          color: #ffffff;
          cursor: pointer;
        }

        .send-button.active:hover {
          transform: translateY(-1px);
        }

        .send-button:disabled {
          opacity: 0.6;
        }

        @keyframes fadeIn {
          from { opacity: 0; transform: translateY(10px); }
          to { opacity: 1; transform: translateY(0); }
        }

        @keyframes typingPulse {
          0%, 100% { transform: translateY(0); opacity: 0.5; }
          50% { transform: translateY(-4px); opacity: 1; }
        }

        ::-webkit-scrollbar {
          width: 8px;
        }

        ::-webkit-scrollbar-thumb {
          background: rgba(255,255,255,0.14);
          border-radius: 999px;
        }

        ::-webkit-scrollbar-track {
          background: transparent;
        }
      `}</style>
    </div>
  );
}