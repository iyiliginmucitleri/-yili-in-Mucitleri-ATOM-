import React, { useState, useContext } from "react";
import { Link } from "react-router-dom";
import { ApiUrlContext } from "../App";

function RegisterPage({ onAuth }) {
    const [googleLoading, setGoogleLoading] = useState(false);

    // Google ile kayıt olma akışı
    const handleGoogleRegister = async () => {
      setGoogleLoading(true);
      try {
        const res = await fetch(`${apiUrl}/google-login`);
        const data = await res.json();
        if (data.url) {
          const width = 500;
          const height = 600;
          const left = window.screenX + (window.outerWidth - width) / 2;
          const top = window.screenY + (window.outerHeight - height) / 2;
          const popup = window.open(
            data.url,
            "GoogleRegisterPopup",
            `width=${width},height=${height},left=${left},top=${top},resizable,scrollbars=yes`
          );
          const listener = async (event) => {
            if (event.origin && event.origin.startsWith(window.location.origin)) {
              if (event.data && event.data.type === "google-auth-token") {
                if (event.data.token) {
                  onAuth(event.data.token);
                }
                setGoogleLoading(false);
                window.removeEventListener("message", listener);
                if (popup) popup.close();
              }
            }
          };
          window.addEventListener("message", listener);
          const popupInterval = setInterval(() => {
            if (popup && popup.closed) {
              setGoogleLoading(false);
              clearInterval(popupInterval);
              window.removeEventListener("message", listener);
            }
          }, 500);
        } else {
          setGoogleLoading(false);
        }
      } catch {
        setGoogleLoading(false);
      }
    };
  const apiUrl = useContext(ApiUrlContext);
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [birthDate, setBirthDate] = useState("");
  const [parentEmail, setParentEmail] = useState("");
  const [error, setError] = useState("");
  const [success, setSuccess] = useState(false);

  const calculateAge = (dateStr) => {
    if (!dateStr) return null;
    const dob = new Date(dateStr);
    if (isNaN(dob.getTime())) return null;
    const diff = Date.now() - dob.getTime();
    const ageDate = new Date(diff);
    return Math.abs(ageDate.getUTCFullYear() - 1970);
  };

  const age = calculateAge(birthDate);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    if (password.length < 8) {
      setError("Şifre en az 8 karakter olmalı.");
      return;
    }
    if (age === null) {
      setError("Geçerli bir doğum tarihi giriniz.");
      return;
    }
    if (age <= 5) {
      setError("Kayıt olmak için 5 yaşından büyük olmalısınız.");
      return;
    }
    if (age < 15 && age > 5 && !parentEmail.trim()) {
      setError("15 yaş altı için ebeveyn e-postası gerekli.");
      return;
    }
    try {
      const payload = { name, email, password, birth_date: birthDate };
      if (age < 15 && age > 5) {
        payload.parent_email = parentEmail.trim();
      }
      const res = await fetch(`${apiUrl}/register`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await res.json();
      if (res.ok && data.token) {
        setSuccess(true);
        onAuth(data.token);
      } else {
        setError(data.error || "Kayıt başarısız.");
      }
    } catch {
      setError("Sunucu hatası.");
    }
  };

  return (
    <div
      style={{
        minHeight: "100vh",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        background: "linear-gradient(135deg, #e0e7ff 0%, #f7f7f7 100%)",
        padding: 16,
      }}
    >
      <div
        style={{
          width: "100%",
          maxWidth: 370,
          background: "#fff",
          padding: "32px 20px",
          borderRadius: 18,
          boxShadow: "0 4px 24px #0002",
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
        }}
      >
        <div
          style={{
            fontSize: 38,
            fontWeight: 800,
            color: "#3b3b99",
            marginBottom: 8,
            letterSpacing: 1,
            textAlign: "center",
          }}
        >
          <span role="img" aria-label="logo">
            ⏻
          </span>{" "}
          İyiliğin Mucitleri
        </div>
        <h2 style={{ textAlign: "center", marginBottom: 24, color: "#222" }}>
          Kayıt Ol
        </h2>
        <form onSubmit={handleSubmit} style={{ width: "100%" }}>
          <button
            type="button"
            onClick={handleGoogleRegister}
            disabled={googleLoading}
            style={{
              width: "100%",
              padding: "12px 0",
              background: "#fff",
              color: "#222",
              border: "1px solid #d1d5db",
              borderRadius: 8,
              fontWeight: 700,
              fontSize: 16,
              letterSpacing: 1,
              marginBottom: 16,
              marginTop: 2,
              boxShadow: "0 2px 8px #6366f122",
              cursor: googleLoading ? "not-allowed" : "pointer",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              gap: 8
            }}
          >
            <img src="https://developers.google.com/identity/images/g-logo.png" alt="Google" style={{ width: 22, height: 22, marginRight: 4 }} />
            {googleLoading ? "Yönlendiriliyor..." : "Google ile Kayıt Ol"}
          </button>
          <div style={{ marginBottom: 18 }}>
            <label style={{ fontWeight: 600, color: "#444" }}>Ad Soyad</label>
            <input
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
              required
              style={{
                width: "100%",
                padding: 10,
                marginTop: 6,
                borderRadius: 8,
                border: "1px solid #d1d5db",
                fontSize: 15,
                outline: "none",
                background: "#f5f7fa",
              }}
              placeholder="Adınız Soyadınız"
            />
          </div>
          <div style={{ marginBottom: 18 }}>
            <label style={{ fontWeight: 600, color: "#444" }}>E-posta</label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
              style={{
                width: "100%",
                padding: 10,
                marginTop: 6,
                borderRadius: 8,
                border: "1px solid #d1d5db",
                fontSize: 15,
                outline: "none",
                background: "#f5f7fa",
              }}
              placeholder="E-posta adresiniz"
            />
          </div>
          <div style={{ marginBottom: 18 }}>
            <label style={{ fontWeight: 600, color: "#444" }}>Doğum Tarihi</label>
            <input
              type="date"
              value={birthDate}
              onChange={(e) => setBirthDate(e.target.value)}
              required
              style={{
                width: "100%",
                padding: 10,
                marginTop: 6,
                borderRadius: 8,
                border: "1px solid #d1d5db",
                fontSize: 15,
                outline: "none",
                background: "#f5f7fa",
              }}
            />
            {age !== null && age <= 5 && (
              <div style={{ fontSize: 12, color: "#e53935", marginTop: 6 }}>
                Kayıt olmak için 5 yaşından büyük olmalısınız.
              </div>
            )}
          </div>
          {age !== null && age > 5 && age < 15 && (
            <div style={{ marginBottom: 18 }}>
              <label style={{ fontWeight: 600, color: "#444" }}>Ebeveyn E-postası</label>
              <input
                type="email"
                value={parentEmail}
                onChange={(e) => setParentEmail(e.target.value)}
                required
                style={{
                  width: "100%",
                  padding: 10,
                  marginTop: 6,
                  borderRadius: 8,
                  border: "1px solid #d1d5db",
                  fontSize: 15,
                  outline: "none",
                  background: "#f5f7fa",
                }}
                placeholder="ebeveyn@example.com"
              />
              <div style={{ fontSize: 12, color: "#666", marginTop: 4 }}>
                15 yaş altı kayıtlar için ebeveyn onayı amacıyla gereklidir.
              </div>
            </div>
          )}
          <div style={{ marginBottom: 18 }}>
            <label style={{ fontWeight: 600, color: "#444" }}>Şifre</label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              style={{
                width: "100%",
                padding: 10,
                marginTop: 6,
                borderRadius: 8,
                border: "1px solid #d1d5db",
                fontSize: 15,
                outline: "none",
                background: "#f5f7fa",
              }}
              placeholder="Şifreniz"
            />
            <div style={{ fontSize: 12, color: "#888", marginTop: 4 }}>
              Şifre en az 8 karakter olmalı.
            </div>
          </div>
          {error && (
            <div
              style={{
                color: "#e53935",
                marginBottom: 14,
                background: "#ffeaea",
                padding: "8px 12px",
                borderRadius: 6,
                fontSize: 14,
              }}
            >
              {error}
            </div>
          )}
          <button
            type="submit"
            style={{
              width: "100%",
              padding: "12px 0",
              background:
                "linear-gradient(90deg, #6366f1 0%, #3b3b99 100%)",
              color: "#fff",
              border: "none",
              borderRadius: 8,
              fontWeight: 700,
              fontSize: 17,
              letterSpacing: 1,
              marginTop: 4,
              boxShadow: "0 2px 8px #6366f122",
              cursor: "pointer",
              transition: "background 0.2s",
            }}
          >
            Kayıt Ol
          </button>
        </form>
        <div
          style={{
            marginTop: 22,
            textAlign: "center",
            fontSize: 15,
            color: "#666",
          }}
        >
          Zaten hesabınız var mı?{" "}
          <Link
            to="/"
            style={{
              color: "#3b3b99",
              textDecoration: "underline",
              fontWeight: 600,
            }}
          >
            Giriş Yap
          </Link>
        </div>
      </div>
    </div>
  );
}

export default RegisterPage;
