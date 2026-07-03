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
    <div className="auth-page">
      <div className="auth-card">
        <div className="auth-sidebar">
          <div className="brand-block">
            <div className="brand-mark">
              <img src="/new-partner-logo.svg" alt="New Partner" className="brand-logo" />
            </div>
            <div className="brand-caption">New Partner — Conversations reimagined.</div>
          </div>
          <div className="hero-block">
            <div className="hero-title">Create an account.</div>
            <div className="hero-copy">Create your account and start delightful, private conversations.</div>
          </div>
          <div className="hero-footnote">Quick & secure onboarding</div>
        </div>

        <div className="auth-form-panel">
          <div className="form-header">
            <div className="form-title">Create account</div>
            <div className="form-subtitle">Choose your details to begin.</div>
          </div>

          {error && <div className="form-error">{error}</div>}

          <div className="form-fields">
            <label>Full Name</label>
            <input
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="Ali Raza"
            />

            <label>Email</label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="you@example.com"
            />

            <label>Password</label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
            />

            <label>Age group</label>
            <div className="age-grid">
              {AGE_GROUPS.map((g) => (
                <button
                  key={g.id}
                  onClick={() => setAgeGroup(g.id)}
                  className={ageGroup === g.id ? "age-pill age-pill--active" : "age-pill"}
                >
                  <span>{g.emoji}</span> {g.label}
                </button>
              ))}
            </div>
          </div>

          <button className="primary-button" onClick={handleSignup} disabled={loading}>
            {loading ? "Creating account..." : "Create Account"}
          </button>

          <div className="form-footer">
            <span>Already have an account?</span>
            <button className="link-button" onClick={() => router.push("/login")}>Login</button>
          </div>
        </div>
      </div>

      <style>{`
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        :global(body) {
          margin: 0;
          min-height: 100vh;
          font-family: 'Inter', sans-serif;
          background: radial-gradient(circle at top left, rgba(102,126,234,0.18), transparent 24%),
                      radial-gradient(circle at bottom right, rgba(255,255,255,0.08), transparent 18%),
                      #090b16;
          color: #f7f8ff;
        }

        * { box-sizing: border-box; }

        .auth-page {
          min-height: 100vh;
          display: flex;
          align-items: center;
          justify-content: center;
          padding: 1.5rem;
        }

        .auth-card {
          width: min(100%, 980px);
          display: grid;
          grid-template-columns: 1.05fr 1fr;
          border-radius: 32px;
          overflow: hidden;
          box-shadow: 0 36px 90px rgba(0,0,0,0.32);
          background: rgba(10, 14, 28, 0.92);
          border: 1px solid rgba(255,255,255,0.08);
          backdrop-filter: blur(24px);
        }

        .auth-sidebar {
          padding: 3rem 2.5rem;
          background: linear-gradient(180deg, rgba(103,126,234,0.95), rgba(118,75,162,0.95));
          color: #ffffff;
          display: flex;
          flex-direction: column;
          justify-content: space-between;
          gap: 1.75rem;
        }

        .brand-block {
          display: flex;
          flex-direction: column;
          gap: 1rem;
        }

        .brand-mark {
          width: 220px;
          height: 220px;
          display: grid;
          place-items: center;
          font-weight: 700;
          letter-spacing: 0.02em;
          color: #fff;
          background: linear-gradient(180deg, rgba(255,255,255,0.06), rgba(255,255,255,0.02));
          border-radius: 22px;
          padding: 18px;
          box-shadow: 0 28px 80px rgba(8,10,24,0.6), inset 0 1px 0 rgba(255,255,255,0.02);
          transform: translateZ(0);
        }

        .brand-logo {
          width: 160px;
          height: 160px;
          object-fit: contain;
          display: block;
          filter: drop-shadow(0 10px 30px rgba(2,8,23,0.55));
        }

        .brand-caption {
          margin-top: 0.9rem;
          font-size: 1.02rem;
          color: rgba(255,255,255,0.95);
          font-weight: 600;
        }

        .brand-caption {
          color: rgba(255,255,255,0.9);
          font-size: 0.92rem;
          line-height: 1.7;
        }

        .hero-block {
          display: flex;
          flex-direction: column;
          gap: 1rem;
        }

        .hero-title {
          font-size: 2.25rem;
          font-weight: 800;
          letter-spacing: -0.04em;
        }

        .hero-copy {
          font-size: 1rem;
          color: rgba(255,255,255,0.85);
          line-height: 1.8;
          max-width: 18rem;
        }

        .hero-footnote {
          color: rgba(255,255,255,0.75);
          font-size: 0.92rem;
          line-height: 1.7;
        }

        .auth-form-panel {
          padding: 3rem 2.75rem;
          display: flex;
          flex-direction: column;
          gap: 2rem;
          background: rgba(14, 18, 38, 0.96);
        }

        .form-header {
          display: flex;
          flex-direction: column;
          gap: 0.35rem;
        }

        .form-title {
          font-size: 2rem;
          font-weight: 800;
          color: #ffffff;
        }

        .form-subtitle {
          color: rgba(255,255,255,0.66);
          font-size: 0.96rem;
        }

        .form-error {
          padding: 1rem 1.15rem;
          border-radius: 18px;
          background: rgba(255,80,80,0.14);
          border: 1px solid rgba(255,80,80,0.25);
          color: #ff7b7b;
          font-size: 0.95rem;
        }

        .form-fields {
          display: grid;
          gap: 1rem;
        }

        .form-fields label {
          display: block;
          margin-bottom: 0.35rem;
          color: rgba(255,255,255,0.72);
          font-size: 0.9rem;
          font-weight: 500;
        }

        .form-fields input {
          width: 100%;
          padding: 1rem 1rem;
          border-radius: 18px;
          border: 1px solid rgba(255,255,255,0.12);
          background: rgba(255,255,255,0.05);
          color: #eef2ff;
          font-size: 0.96rem;
          outline: none;
        }

        .form-fields input:focus {
          border-color: rgba(103,126,234,0.8);
          box-shadow: 0 0 0 4px rgba(103,126,234,0.09);
        }

        .age-grid {
          display: grid;
          grid-template-columns: repeat(2, minmax(0, 1fr));
          gap: 0.85rem;
        }

        .age-pill {
          display: inline-flex;
          align-items: center;
          gap: 0.5rem;
          padding: 0.9rem 1rem;
          border-radius: 18px;
          border: 1px solid rgba(255,255,255,0.12);
          background: rgba(255,255,255,0.05);
          color: #eef2ff;
          cursor: pointer;
          font-size: 0.9rem;
          transition: transform 0.18s ease, border-color 0.18s ease, background 0.18s ease;
        }

        .age-pill:hover {
          transform: translateY(-1px);
        }

        .age-pill--active {
          background: linear-gradient(135deg, rgba(102,126,234,0.95), rgba(118,75,162,0.95));
          border-color: rgba(126,87,194,0.6);
        }

        .primary-button {
          width: 100%;
          padding: 1rem 1.1rem;
          border: none;
          border-radius: 18px;
          background: linear-gradient(135deg, #8b9eff 0%, #6f63ff 100%);
          color: #fff;
          font-size: 1rem;
          font-weight: 700;
          cursor: pointer;
          transition: transform 0.18s ease, box-shadow 0.18s ease;
        }

        .primary-button:hover:enabled {
          transform: translateY(-1px);
          box-shadow: 0 18px 38px rgba(103,126,234,0.18);
        }

        .primary-button:disabled {
          opacity: 0.65;
          cursor: not-allowed;
          transform: none;
          box-shadow: none;
        }

        .form-footer {
          display: flex;
          align-items: center;
          justify-content: center;
          gap: 0.5rem;
          color: rgba(255,255,255,0.65);
          font-size: 0.95rem;
        }

        .link-button {
          border: none;
          background: transparent;
          color: #96b7ff;
          font-weight: 700;
          cursor: pointer;
          padding: 0;
        }

        .link-button:hover {
          text-decoration: underline;
        }

        @media (max-width: 924px) {
          .auth-card {
            grid-template-columns: 1fr;
          }

          .auth-sidebar {
            padding: 2rem;
          }

          .auth-form-panel {
            padding: 2rem;
          }
        }

        @media (max-width: 560px) {
          .auth-card {
            border-radius: 22px;
          }

          .auth-sidebar {
            padding: 1.75rem;
          }

          .auth-form-panel {
            padding: 1.75rem;
          }
        }
      `}</style>
    </div>
  );
}