"use client";
import { useState, useRef, useEffect } from "react";

const AGE_GROUPS = [
  { id: "8-18", label: "8 – 18", emoji: "🎮", desc: "Student & teen" },
  { id: "18-30", label: "18 – 30", emoji: "🔥", desc: "Young adult" },
  { id: "30-45", label: "30 – 45", emoji: "💼", desc: "Professional" },
  { id: "45-60", label: "45 – 60", emoji: "🌿", desc: "Experienced" },
];

type Message = { role: "user" | "assistant"; content: string };

const getGreeting = (age: string) => {
  if (age === "8-18") return "Heyyy! 👋 What's up? How was school today? Anything fun happen?";
  if (age === "18-30") return "Yooo! 👊 What's good bro? How's the day treating you?";
  if (age === "30-45") return "Hey! Good to see you. How's everything going today?";
  return "Hello! So lovely to chat. How are you feeling today?";
};

export default function Home() {
  const [ageGroup, setAgeGroup] = useState("");
  const [started, setStarted] = useState(false);
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  const startChat = () => {
    if (!ageGroup) return;
    setStarted(true);
    setMessages([{ role: "assistant", content: getGreeting(ageGroup) }]);
  };

  const resetChat = () => {
    setStarted(false);
    setMessages([]);
    setAgeGroup("");
    setInput("");
  };

  const sendMessage = async () => {
    if (!input.trim() || loading) return;
    const userMessage: Message = { role: "user", content: input };
    const updatedMessages = [...messages, userMessage];
    setMessages(updatedMessages);
    setInput("");
    setLoading(true);
    try {
      const res = await fetch("http://localhost:8000/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message: input,
          age_group: ageGroup,
          history: messages.map((m) => ({ role: m.role, content: m.content })),
        }),
      });
      const data = await res.json();
      setMessages([...updatedMessages, { role: "assistant", content: data.reply }]);
    } catch {
      setMessages([...updatedMessages, { role: "assistant", content: "Oops, something went wrong! Try again." }]);
    }
    setLoading(false);
  };

  const selectedGroup = AGE_GROUPS.find((g) => g.id === ageGroup);

  if (!started) {
    return (
      <div style={{
        minHeight: "100vh",
        background: "linear-gradient(135deg, #0f0c29, #302b63, #24243e)",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        fontFamily: "'Inter', sans-serif",
        padding: "1rem",
      }}>
        <div style={{
          width: "100%",
          maxWidth: "460px",
          background: "rgba(255,255,255,0.05)",
          backdropFilter: "blur(20px)",
          borderRadius: "24px",
          border: "1px solid rgba(255,255,255,0.1)",
          padding: "2.5rem",
        }}>
          <div style={{ textAlign: "center", marginBottom: "2rem" }}>
            <div style={{
              width: "64px", height: "64px",
              background: "linear-gradient(135deg, #667eea, #764ba2)",
              borderRadius: "20px",
              display: "flex", alignItems: "center", justifyContent: "center",
              fontSize: "28px", margin: "0 auto 1.25rem",
            }}>💬</div>
            <h1 style={{ color: "#fff", fontSize: "1.75rem", fontWeight: 700, margin: "0 0 0.5rem" }}>
              Friendly Chatbot
            </h1>
            <p style={{ color: "rgba(255,255,255,0.55)", fontSize: "0.95rem", margin: 0 }}>
              Your personal chill buddy. Pick your age group to get started.
            </p>
          </div>

          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "12px", marginBottom: "1.5rem" }}>
            {AGE_GROUPS.map((g) => (
              <button
                key={g.id}
                onClick={() => setAgeGroup(g.id)}
                style={{
                  background: ageGroup === g.id
                    ? "linear-gradient(135deg, #667eea, #764ba2)"
                    : "rgba(255,255,255,0.07)",
                  border: ageGroup === g.id ? "1px solid #764ba2" : "1px solid rgba(255,255,255,0.1)",
                  borderRadius: "16px",
                  padding: "1rem",
                  cursor: "pointer",
                  textAlign: "left",
                  transition: "all 0.2s ease",
                  transform: ageGroup === g.id ? "scale(1.03)" : "scale(1)",
                }}
              >
                <div style={{ fontSize: "1.5rem", marginBottom: "0.4rem" }}>{g.emoji}</div>
                <div style={{ color: "#fff", fontWeight: 600, fontSize: "0.95rem" }}>{g.label}</div>
                <div style={{ color: "rgba(255,255,255,0.5)", fontSize: "0.78rem", marginTop: "2px" }}>{g.desc}</div>
              </button>
            ))}
          </div>

          <button
            onClick={startChat}
            disabled={!ageGroup}
            style={{
              width: "100%",
              padding: "0.9rem",
              background: ageGroup ? "linear-gradient(135deg, #667eea, #764ba2)" : "rgba(255,255,255,0.1)",
              border: "none",
              borderRadius: "14px",
              color: ageGroup ? "#fff" : "rgba(255,255,255,0.3)",
              fontSize: "1rem",
              fontWeight: 600,
              cursor: ageGroup ? "pointer" : "not-allowed",
              transition: "all 0.2s ease",
              letterSpacing: "0.3px",
            }}
          >
            Start Chatting →
          </button>
        </div>
      </div>
    );
  }

  return (
    <div style={{
      minHeight: "100vh",
      background: "linear-gradient(135deg, #0f0c29, #302b63, #24243e)",
      display: "flex",
      flexDirection: "column",
      alignItems: "center",
      justifyContent: "center",
      fontFamily: "'Inter', sans-serif",
      padding: "1rem",
    }}>
      <div style={{
        width: "100%",
        maxWidth: "680px",
        height: "88vh",
        background: "rgba(255,255,255,0.05)",
        backdropFilter: "blur(20px)",
        borderRadius: "24px",
        border: "1px solid rgba(255,255,255,0.1)",
        display: "flex",
        flexDirection: "column",
        overflow: "hidden",
      }}>
        {/* Header */}
        <div style={{
          padding: "1.1rem 1.5rem",
          borderBottom: "1px solid rgba(255,255,255,0.08)",
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          background: "rgba(255,255,255,0.03)",
        }}>
          <div style={{ display: "flex", alignItems: "center", gap: "12px" }}>
            <div style={{
              width: "42px", height: "42px",
              background: "linear-gradient(135deg, #667eea, #764ba2)",
              borderRadius: "12px",
              display: "flex", alignItems: "center", justifyContent: "center",
              fontSize: "18px",
            }}>💬</div>
            <div>
              <div style={{ color: "#fff", fontWeight: 700, fontSize: "1rem" }}>Friendly Chatbot</div>
              <div style={{ color: "rgba(255,255,255,0.45)", fontSize: "0.78rem" }}>
                {selectedGroup?.emoji} {selectedGroup?.label} · {selectedGroup?.desc}
              </div>
            </div>
          </div>
          <button
            onClick={resetChat}
            style={{
              background: "rgba(255,255,255,0.08)",
              border: "1px solid rgba(255,255,255,0.12)",
              borderRadius: "10px",
              color: "rgba(255,255,255,0.6)",
              fontSize: "0.8rem",
              padding: "0.45rem 0.9rem",
              cursor: "pointer",
              transition: "all 0.2s",
            }}
          >
            ← Change group
          </button>
        </div>

        {/* Messages */}
        <div style={{ flex: 1, overflowY: "auto", padding: "1.5rem", display: "flex", flexDirection: "column", gap: "1rem" }}>
          {messages.map((msg, i) => (
            <div key={i} style={{
              display: "flex",
              justifyContent: msg.role === "user" ? "flex-end" : "flex-start",
              alignItems: "flex-end",
              gap: "8px",
            }}>
              {msg.role === "assistant" && (
                <div style={{
                  width: "32px", height: "32px", borderRadius: "10px",
                  background: "linear-gradient(135deg, #667eea, #764ba2)",
                  display: "flex", alignItems: "center", justifyContent: "center",
                  fontSize: "14px", flexShrink: 0,
                }}>🤖</div>
              )}
              <div style={{
                maxWidth: "70%",
                padding: "0.75rem 1rem",
                borderRadius: msg.role === "user" ? "18px 18px 4px 18px" : "18px 18px 18px 4px",
                background: msg.role === "user"
                  ? "linear-gradient(135deg, #667eea, #764ba2)"
                  : "rgba(255,255,255,0.1)",
                color: "#fff",
                fontSize: "0.92rem",
                lineHeight: 1.6,
                border: msg.role === "assistant" ? "1px solid rgba(255,255,255,0.08)" : "none",
              }}>
                {msg.content}
              </div>
              {msg.role === "user" && (
                <div style={{
                  width: "32px", height: "32px", borderRadius: "10px",
                  background: "rgba(255,255,255,0.15)",
                  display: "flex", alignItems: "center", justifyContent: "center",
                  fontSize: "14px", flexShrink: 0,
                }}>👤</div>
              )}
            </div>
          ))}

          {loading && (
            <div style={{ display: "flex", alignItems: "flex-end", gap: "8px" }}>
              <div style={{
                width: "32px", height: "32px", borderRadius: "10px",
                background: "linear-gradient(135deg, #667eea, #764ba2)",
                display: "flex", alignItems: "center", justifyContent: "center",
                fontSize: "14px",
              }}>🤖</div>
              <div style={{
                padding: "0.75rem 1rem",
                borderRadius: "18px 18px 18px 4px",
                background: "rgba(255,255,255,0.1)",
                border: "1px solid rgba(255,255,255,0.08)",
                display: "flex", gap: "5px", alignItems: "center",
              }}>
                {[0, 1, 2].map((i) => (
                  <div key={i} style={{
                    width: "7px", height: "7px", borderRadius: "50%",
                    background: "rgba(255,255,255,0.5)",
                    animation: `bounce 1.2s ease-in-out ${i * 0.2}s infinite`,
                  }} />
                ))}
              </div>
            </div>
          )}
          <div ref={bottomRef} />
        </div>

        {/* Input */}
        <div style={{
          padding: "1rem 1.25rem",
          borderTop: "1px solid rgba(255,255,255,0.08)",
          display: "flex",
          gap: "10px",
          background: "rgba(255,255,255,0.03)",
        }}>
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && sendMessage()}
            placeholder="Say something..."
            style={{
              flex: 1,
              background: "rgba(255,255,255,0.08)",
              border: "1px solid rgba(255,255,255,0.12)",
              borderRadius: "14px",
              padding: "0.8rem 1.1rem",
              color: "#fff",
              fontSize: "0.92rem",
              outline: "none",
            }}
          />
          <button
            onClick={sendMessage}
            disabled={loading || !input.trim()}
            style={{
              background: input.trim() && !loading
                ? "linear-gradient(135deg, #667eea, #764ba2)"
                : "rgba(255,255,255,0.08)",
              border: "none",
              borderRadius: "14px",
              padding: "0.8rem 1.3rem",
              color: input.trim() && !loading ? "#fff" : "rgba(255,255,255,0.3)",
              fontSize: "0.92rem",
              fontWeight: 600,
              cursor: input.trim() && !loading ? "pointer" : "not-allowed",
              transition: "all 0.2s ease",
              whiteSpace: "nowrap",
            }}
          >
            Send ↑
          </button>
        </div>
      </div>

      <style>{`
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');
        * { box-sizing: border-box; }
        ::-webkit-scrollbar { width: 4px; }
        ::-webkit-scrollbar-track { background: transparent; }
        ::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.15); border-radius: 4px; }
        input::placeholder { color: rgba(255,255,255,0.3); }
        @keyframes bounce {
          0%, 60%, 100% { transform: translateY(0); }
          30% { transform: translateY(-6px); }
        }
      `}</style>
    </div>
  );
}