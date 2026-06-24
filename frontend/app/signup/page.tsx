"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";

const AGE_GROUPS = [
  { id: "8-18", label: "8 – 18", emoji: "🎮" },
  { id: "18-30", label: "18 – 30", emoji: "🔥" },
  { id: "30-45", label: "30 – 45", emoji: "💼" },
  { id: "45-60", label: "45 – 60", emoji: "🌿" },
];

export default function Signup() {
  const router = useRouter();
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [ageGroup, setAgeGroup] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleSignup = async () => {
    if (!name || !email || !password || !ageGroup)
      return setError("Please fill in all fields and select an age group");
    setLoading(true);
    setError("");
    try {
      const res = await fetch("http://localhost:8000/signup", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name, email, password, age_group: ageGroup }),
      });
      const data = await res.json();
      if (!res.ok) return setError(data.detail || "Signup failed");
      localStorage.setItem("token", data.token);
      localStorage.setItem("user", JSON.stringify(data.user));
      router.push("/chat");
    } catch {
      setError("Something went wrong. Try again.");
    }
    setLoading(false);
  };

  return (
    <div style={{
      minHeight: "100vh",
      background: "linear-gradient(135deg, #0f0c29, #302b63, #24243e)",
      display: "flex", alignItems: "center", justifyContent: "center",
      fontFamily: "'Inter', sans-serif", padding: "1rem",
    }}>
      <div style={{
        width: "100%", maxWidth: "420px",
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
            Create account
          </h1>
          <p style={{ color: "rgba(255,255,255,0.55)", fontSize: "0.95rem", margin: 0 }}>
            Join and meet your friendly chatbot
          </p>
        </div>

        {error && (
          <div style={{
            background: "rgba(255,80,80,0.15)",
            border: "1px solid rgba(255,80,80,0.3)",
            borderRadius: "12px", padding: "0.75rem 1rem",
            color: "#ff6b6b", fontSize: "0.875rem", marginBottom: "1.25rem",
          }}>{error}</div>
        )}

        <div style={{ display: "flex", flexDirection: "column", gap: "1rem", marginBottom: "1.25rem" }}>
          <div>
            <label style={{ color: "rgba(255,255,255,0.6)", fontSize: "0.85rem", display: "block", marginBottom: "0.4rem" }}>
              Full Name
            </label>
            <input
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="Ali Raza"
              style={{
                width: "100%", padding: "0.85rem 1rem",
                background: "rgba(255,255,255,0.08)",
                border: "1px solid rgba(255,255,255,0.12)",
                borderRadius: "14px", color: "#fff",
                fontSize: "0.92rem", outline: "none",
                boxSizing: "border-box",
              }}
            />
          </div>
          <div>
            <label style={{ color: "rgba(255,255,255,0.6)", fontSize: "0.85rem", display: "block", marginBottom: "0.4rem" }}>
              Email
            </label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="you@example.com"
              style={{
                width: "100%", padding: "0.85rem 1rem",
                background: "rgba(255,255,255,0.08)",
                border: "1px solid rgba(255,255,255,0.12)",
                borderRadius: "14px", color: "#fff",
                fontSize: "0.92rem", outline: "none",
                boxSizing: "border-box",
              }}
            />
          </div>
          <div>
            <label style={{ color: "rgba(255,255,255,0.6)", fontSize: "0.85rem", display: "block", marginBottom: "0.4rem" }}>
              Password
            </label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
              style={{
                width: "100%", padding: "0.85rem 1rem",
                background: "rgba(255,255,255,0.08)",
                border: "1px solid rgba(255,255,255,0.12)",
                borderRadius: "14px", color: "#fff",
                fontSize: "0.92rem", outline: "none",
                boxSizing: "border-box",
              }}
            />
          </div>

          <div>
            <label style={{ color: "rgba(255,255,255,0.6)", fontSize: "0.85rem", display: "block", marginBottom: "0.6rem" }}>
              Select your age group
            </label>
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "10px" }}>
              {AGE_GROUPS.map((g) => (
                <button
                  key={g.id}
                  onClick={() => setAgeGroup(g.id)}
                  style={{
                    padding: "0.75rem",
                    background: ageGroup === g.id
                      ? "linear-gradient(135deg, #667eea, #764ba2)"
                      : "rgba(255,255,255,0.07)",
                    border: ageGroup === g.id
                      ? "1px solid #764ba2"
                      : "1px solid rgba(255,255,255,0.1)",
                    borderRadius: "12px",
                    color: "#fff",
                    fontSize: "0.88rem",
                    fontWeight: 600,
                    cursor: "pointer",
                    transition: "all 0.2s ease",
                    transform: ageGroup === g.id ? "scale(1.03)" : "scale(1)",
                  }}
                >
                  {g.emoji} {g.label}
                </button>
              ))}
            </div>
          </div>
        </div>

        <button
          onClick={handleSignup}
          disabled={loading}
          style={{
            width: "100%", padding: "0.9rem",
            background: "linear-gradient(135deg, #667eea, #764ba2)",
            border: "none", borderRadius: "14px",
            color: "#fff", fontSize: "1rem", fontWeight: 600,
            cursor: loading ? "not-allowed" : "pointer",
            opacity: loading ? 0.7 : 1,
            transition: "all 0.2s ease",
            marginBottom: "1rem",
          }}
        >
          {loading ? "Creating account..." : "Create Account →"}
        </button>

        <p style={{ textAlign: "center", color: "rgba(255,255,255,0.45)", fontSize: "0.875rem", margin: 0 }}>
          Already have an account?{" "}
          <span
            onClick={() => router.push("/login")}
            style={{ color: "#667eea", cursor: "pointer", fontWeight: 600 }}
          >
            Login
          </span>
        </p>
      </div>
      <style>{`
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');
        input::placeholder { color: rgba(255,255,255,0.3); }
      `}</style>
    </div>
  );
}