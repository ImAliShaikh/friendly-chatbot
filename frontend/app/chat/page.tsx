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
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const token = localStorage.getItem("token");
    const userData = localStorage.getItem("user");
    if (!token || !userData) {
      router.push("/login");
      return;
    }
    const parsedUser = JSON.parse(userData);
    setUser(parsedUser);
    setMessages([{ role: "assistant", content: getGreeting(parsedUser.age_group, parsedUser.name) }]);
  }, [router]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  const getGreeting = (age: string, name: string) => {
    const firstName = name.split(" ")[0];
    if (age === "8-18") return `Heyyy ${firstName}! 👋 What's up? How was school today?`;
    if (age === "18-30") return `Yooo ${firstName}! 👊 What's good? How's your day been?`;
    if (age === "30-45") return `Hey ${firstName}! Good to see you. How's everything going?`;
    return `Hello ${firstName}! So good to chat. How are you doing today?`;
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
          history: messages.map((m) => ({ role: m.role, content: m.content })),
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

  return (
    <div style={{
      minHeight: "100vh",
      background: "linear-gradient(135deg, #0f0c29, #302b63, #24243e)",
      display: "flex", flexDirection: "column",
      alignItems: "center", justifyContent: "center",
      fontFamily: "'Inter', sans-serif", padding: "1rem",
    }}>
      <div style={{
        width: "100%", maxWidth: "680px", height: "88vh",
        background: "rgba(255,255,255,0.05)",
        backdropFilter: "blur(20px)",
        borderRadius: "24px",
        border: "1px solid rgba(255,255,255,0.1)",
        display: "flex", flexDirection: "column", overflow: "hidden",
      }}>
        {/* Header */}
        <div style={{
          padding: "1.1rem 1.5rem",
          borderBottom: "1px solid rgba(255,255,255,0.08)",
          display: "flex", alignItems: "center", justifyContent: "space-between",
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
              <div style={{ color: "#fff", fontWeight: 700, fontSize: "1rem" }}>
                Hey, {user.name.split(" ")[0]}!
              </div>
              <div style={{ color: "rgba(255,255,255,0.45)", fontSize: "0.78rem" }}>
                {getAgeLabel(user.age_group)}
              </div>
            </div>
          </div>
          <button
            onClick={logout}
            style={{
              background: "rgba(255,80,80,0.15)",
              border: "1px solid rgba(255,80,80,0.2)",
              borderRadius: "10px",
              color: "#ff6b6b",
              fontSize: "0.8rem",
              padding: "0.45rem 0.9rem",
              cursor: "pointer",
              transition: "all 0.2s",
            }}
          >
            Logout
          </button>
        </div>

        {/* Messages */}
        <div style={{ flex: 1, overflowY: "auto", padding: "1.5rem", display: "flex", flexDirection: "column", gap: "1rem" }}>
          {messages.map((msg, i) => (
            <div key={i} style={{
              display: "flex",
              justifyContent: msg.role === "user" ? "flex-end" : "flex-start",
              alignItems: "flex-end", gap: "8px",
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
                maxWidth: "70%", padding: "0.75rem 1rem",
                borderRadius: msg.role === "user" ? "18px 18px 4px 18px" : "18px 18px 18px 4px",
                background: msg.role === "user"
                  ? "linear-gradient(135deg, #667eea, #764ba2)"
                  : "rgba(255,255,255,0.1)",
                color: "#fff", fontSize: "0.92rem", lineHeight: 1.6,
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
          display: "flex", gap: "10px",
          background: "rgba(255,255,255,0.03)",
        }}>
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && sendMessage()}
            placeholder="Say something..."
            style={{
              flex: 1, background: "rgba(255,255,255,0.08)",
              border: "1px solid rgba(255,255,255,0.12)",
              borderRadius: "14px", padding: "0.8rem 1.1rem",
              color: "#fff", fontSize: "0.92rem", outline: "none",
            }}
          />
          <button
            onClick={sendMessage}
            disabled={loading || !input.trim()}
            style={{
              background: input.trim() && !loading
                ? "linear-gradient(135deg, #667eea, #764ba2)"
                : "rgba(255,255,255,0.08)",
              border: "none", borderRadius: "14px",
              padding: "0.8rem 1.3rem",
              color: input.trim() && !loading ? "#fff" : "rgba(255,255,255,0.3)",
              fontSize: "0.92rem", fontWeight: 600,
              cursor: input.trim() && !loading ? "pointer" : "not-allowed",
              transition: "all 0.2s ease", whiteSpace: "nowrap",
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