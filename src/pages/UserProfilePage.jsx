import React, { useState, useEffect } from "react";
import { useHistory } from "react-router-dom";

export default function UserProfilePage() {
  const history = useHistory();
  const [user, setUser] = useState({
    name: "",
    email: "",
    role: ""
  });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchUserProfile();
  }, []);

  const fetchUserProfile = async () => {
    try {
      const token = localStorage.getItem("token");
      const response = await fetch('/api/user/profile', {
        headers: { 
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      });
      
      if (response.ok) {
        const userData = await response.json();
        setUser(userData);
      } else {
        console.error("Profil bilgileri alınamadı");
      }
    } catch (error) {
      console.error("Profil yüklenirken hata:", error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div style={{ display: "flex", justifyContent: "center", alignItems: "center", height: "50vh" }}>
        <div>Profil yükleniyor...</div>
      </div>
    );
  }

  return (
    <div style={{ maxWidth: 600, margin: "0 auto", padding: "20px" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 30 }}>
        <h1 style={{ color: "#333333e3", margin: 0 }}>Profilim</h1>
        <button
          onClick={() => history.goBack()}
          style={{
            background: "#8e9398ff",
            color: "white",
            border: "none",
            padding: "8px 16px",
            borderRadius: 6,
            cursor: "pointer"
          }}
        >
          Geri Dön
        </button>
      </div>

      <div style={{ 
        background: "white", 
        borderRadius: 12, 
        padding: 30, 
        boxShadow: "0 2px 10px rgba(0,0,0,0.1)" 
      }}>
        {/* Avatar Bölümü */}
        <div style={{ textAlign: "center", marginBottom: 30 }}>
          <div
            style={{
              width: 100,
              height: 100,
              borderRadius: "50%",
              background: "#389d5dff",
              color: "white",
              display: "inline-flex",
              alignItems: "center",
              justifyContent: "center",
              fontWeight: "bold",
              fontSize: 36,
              marginBottom: 15
            }}
          >
            {user.name?.charAt(0) || 'K'}
          </div>
          <h2 style={{ margin: "10px 0 5px 0", color: "#333" }}>{user.name}</h2>
          <p style={{ color: "#666", margin: 0 }}>{user.email}</p>
        </div>

        {/* Bilgiler Bölümü */}
        <div style={{ display: "flex", flexDirection: "column", gap: 20 }}>
          <div>
            <label style={{ display: "block", marginBottom: 5, fontWeight: 600, color: "#333" }}>
              Ad Soyad
            </label>
            <div style={{ 
              padding: "10px", 
              background: "#f8f9fa", 
              borderRadius: 6,
              border: "1px solid #e9ecef"
            }}>
              {user.name}
            </div>
          </div>

          <div>
            <label style={{ display: "block", marginBottom: 5, fontWeight: 600, color: "#333" }}>
              E-posta
            </label>
            <div style={{ 
              padding: "10px", 
              background: "#f8f9fa", 
              borderRadius: 6,
              border: "1px solid #e9ecef"
            }}>
              {user.email}
            </div>
          </div>

          <div>
            <label style={{ display: "block", marginBottom: 5, fontWeight: 600, color: "#333" }}>
              Rol
            </label>
            <div style={{ 
              padding: "10px", 
              background: "#f8f9fa", 
              borderRadius: 6,
              border: "1px solid #e9ecef"
            }}>
              {user.role === "instructor" ? "Eğitmen" : 
               user.role === "admin" ? "Yönetici" : "Öğrenci"}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
