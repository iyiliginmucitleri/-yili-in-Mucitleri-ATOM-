import React, { useEffect, useState, useContext } from "react";
import { Link } from "react-router-dom";
import { ApiUrlContext } from "../App";

function UserPanel() {
  const apiUrl = useContext(ApiUrlContext);
  const [assignments, setAssignments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState({}); // assignmentId -> bool
  const [drafts, setDrafts] = useState({}); // assignmentId -> content
  const [fileInputs, setFileInputs] = useState({}); // assignmentId -> File
  const [editing, setEditing] = useState({}); // assignmentId -> bool (allows re-editing after confirm)
  const [confirmModal, setConfirmModal] = useState({ open: false, assignmentId: null, message: '' });

  function ConfirmModal({ open, message, onConfirm, onCancel }) {
    const [visible, setVisible] = React.useState(false);
    React.useEffect(() => {
      if (open) {
        // small delay so CSS transition can run
        requestAnimationFrame(() => setVisible(true));
      } else {
        setVisible(false);
      }
    }, [open]);

    if (!open && !visible) return null;

    const overlayStyle = {
      position: 'fixed', inset: 0, background: visible ? 'rgba(0,0,0,0.4)' : 'rgba(0,0,0,0)', display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 9999,
      transition: 'background-color 180ms ease'
    };

    const modalStyle = {
      background: '#fff', padding: 20, borderRadius: 8, width: 400, maxWidth: '90%',
      transform: visible ? 'translateY(0) scale(1)' : 'translateY(8px) scale(0.98)',
      opacity: visible ? 1 : 0,
      transition: 'transform 180ms ease, opacity 180ms ease'
    };

    return (
      <div style={overlayStyle}>
        <div style={modalStyle}>
          <div style={{ marginBottom: 12 }}>{message}</div>
          <div style={{ display: 'flex', justifyContent: 'flex-end', gap: 8 }}>
            <button onClick={onCancel} style={{ padding: '8px 12px', borderRadius: 6 }}>İptal</button>
            <button onClick={onConfirm} style={{ padding: '8px 12px', borderRadius: 6, background: '#dc3545', color: 'white', border: 'none' }}>Evet, Gönder</button>
          </div>
        </div>
      </div>
    );
  }

  useEffect(() => {
    fetchAssignments();
  }, []);

  const fetchAssignments = async () => {
    setLoading(true);
    try {
      const token = localStorage.getItem("token");
      const res = await fetch(`${apiUrl}/user/assignments`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      if (res.ok) {
        const data = await res.json();
        setAssignments(data);
        // initialize drafts with existing submission content if any
        const initial = {};
        data.forEach(a => {
          if (a.submission && a.submission.content) initial[a._id] = a.submission.content;
          else initial[a._id] = "";
        });
        setDrafts(initial);
      } else {
        console.error("Ödevler alınamadı", await res.text());
      }
    } catch (err) {
      console.error("Ödevler yüklenirken hata:", err);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (assignmentId) => {
    const content = drafts[assignmentId] || "";
    const file = fileInputs[assignmentId];
    if (!content && !file) {
      alert("Teslim içeriği veya dosya gerekli.");
      return;
    }
    setSubmitting(prev => ({ ...prev, [assignmentId]: true }));
    try {
      const token = localStorage.getItem("token");
      if (file) {
        const fd = new FormData();
        fd.append('file', file);
        fd.append('content', content);
        const res = await fetch(`${apiUrl}/assignments/${assignmentId}/submit-file`, {
          method: 'POST',
          headers: { Authorization: `Bearer ${token}` },
          body: fd
        });
        if (res.ok) {
          const submission = await res.json();
          // refresh my submissions for this assignment
          const mySubsRes = await fetch(`${apiUrl}/assignments/${assignmentId}/my-submissions`, { headers: { Authorization: `Bearer ${token}` } });
          if (mySubsRes.ok) {
            const mySubs = await mySubsRes.json();
            // attach latest submission if any and update count
            const latest = mySubs[mySubs.length - 1];
            setAssignments(prev => prev.map(a => a._id === assignmentId ? { ...a, submission: latest, submissionCount: mySubs.length } : a));
          }
          // exit editing mode if any
          setEditing(prev => ({ ...prev, [assignmentId]: false }));
          alert('Ödev dosya ile gönderildi.');
        } else {
          const err = await res.json();
          alert(err.error || 'Dosya gönderilirken hata oluştu');
        }
      } else {
        const res = await fetch(`${apiUrl}/assignments/${assignmentId}/submit`, {
          method: "POST",
          headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
          body: JSON.stringify({ content })
        });
        if (res.ok) {
          const submission = await res.json();
          // refresh my submissions to get count + latest
          const mySubsRes = await fetch(`${apiUrl}/assignments/${assignmentId}/my-submissions`, { headers: { Authorization: `Bearer ${token}` } });
          if (mySubsRes.ok) {
            const mySubs = await mySubsRes.json();
            const latest = mySubs[mySubs.length - 1];
            setAssignments(prev => prev.map(a => a._id === assignmentId ? { ...a, submission: latest, submissionCount: mySubs.length } : a));
          } else {
            // fallback: set returned submission
            setAssignments(prev => prev.map(a => a._id === assignmentId ? { ...a, submission } : a));
          }
          // exit editing mode
          setEditing(prev => ({ ...prev, [assignmentId]: false }));
          alert("Ödev başarıyla teslim edildi.");
        } else {
          const err = await res.json();
          alert(err.error || "Teslim sırasında hata oluştu.");
        }
      }
    } catch (err) {
      console.error("Teslim hatası:", err);
      alert("Teslim sırasında hata oluştu.");
    } finally {
      setSubmitting(prev => ({ ...prev, [assignmentId]: false }));
    }
  };

  if (loading) return <div>Ödevler yükleniyor...</div>;

  return (
    <div>
      <h2 style={{ fontSize: 26, fontWeight: 700, marginBottom: 24 }}>Ödevlerim</h2>
      {assignments.length === 0 && (
        <div style={{ color: "#666" }}>Size atanmış ödev bulunmamaktadır.</div>
      )}
      <div style={{ display: "grid", gap: 16 }}>
        {assignments.map(a => (
          <div key={a._id} style={{ background: "#fff", padding: 16, borderRadius: 10, boxShadow: "0 1px 4px #0001" }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <div>
                <div style={{ fontWeight: 700 }}>{a.title}</div>
                <div style={{ fontSize: 13, color: "#666" }}>{a.description}</div>
                <div style={{ fontSize: 13, color: "#888", marginTop: 6 }}>Kurs: {a.courseTitle || a.courseId}</div>
              </div>
              <div style={{ textAlign: "right" }}>
                <div style={{ fontSize: 13, color: "#666" }}>{a.dueDate ? new Date(a.dueDate).toLocaleDateString("tr-TR") : "Son tarih yok"}</div>
                {a.submission ? (
                  <div style={{ marginTop: 8 }}>
                    <div style={{ fontSize: 13, color: "#28a745" }}>Son Teslim: {new Date(a.submission.submittedAt).toLocaleDateString('tr-TR')}</div>
                    {a.submission.grade !== null && <div>Not: {a.submission.grade}</div>}
                    <div style={{ fontSize: 12, color: '#666' }}>Deneme: {a.submissionCount || 1} / 3</div>
                  </div>
                ) : (
                  <div style={{ marginTop: 8, color: "#888" }}>Henüz teslim edilmedi</div>
                )}
              </div>
            </div>

            <div style={{ marginTop: 12 }}>
              <textarea
                placeholder="Ödevinizi buraya yapıştırın veya kısa açıklama yazın"
                value={drafts[a._id] || ""}
                onChange={e => setDrafts(prev => ({ ...prev, [a._id]: e.target.value }))}
                rows={4}
                style={{ width: "100%", padding: 10, borderRadius: 8, border: "1px solid #ddd" }}
                // allow editing if deadline not passed and submissionCount < 3 OR editing mode enabled
                disabled={(() => {
                  const now = new Date();
                  const due = a.dueDate ? new Date(a.dueDate) : null;
                  const attempts = a.submissionCount || 0;
                  const isEditing = !!editing[a._id];
                  if (isEditing) return false;
                  if (due && now > due) return true;
                  if (attempts >= 3) return true;
                  // if already submitted and not editing -> disable
                  if (a.submission) return true;
                  return false;
                })()}
              />
              <div style={{ marginTop: 8 }}>
                <label style={{ fontSize: 13, color: '#666' }}>Dosya yükle (isteğe bağlı)</label>
                <input type="file" onChange={e => setFileInputs(prev => ({ ...prev, [a._id]: e.target.files[0] }))} style={{ display: 'block', marginTop: 6 }} disabled={(() => {
                  const now = new Date();
                  const due = a.dueDate ? new Date(a.dueDate) : null;
                  const attempts = a.submissionCount || 0;
                  const isEditing = !!editing[a._id];
                  if (isEditing) return false;
                  if (due && now > due) return true;
                  if (attempts >= 3) return true;
                  if (a.submission) return true;
                  return false;
                })()} />
              </div>
              <div style={{ display: "flex", gap: 8, marginTop: 8 }}>
                <button
                  onClick={() => handleSubmit(a._id)}
                  disabled={submitting[a._id] || (() => {
                    const now = new Date();
                    const due = a.dueDate ? new Date(a.dueDate) : null;
                    const attempts = a.submissionCount || 0;
                    if (due && now > due) return true;
                    if (attempts >= 3) return true;
                    return false;
                  })()}
                  style={{ background: submitting[a._id] ? "#ccc" : "#007bff", color: "white", padding: "8px 12px", borderRadius: 6, border: "none", cursor: "pointer" }}
                >
                  {submitting[a._id] ? "Gönderiliyor..." : (() => {
                    const attempts = a.submissionCount || 0;
                    const now = new Date();
                    const due = a.dueDate ? new Date(a.dueDate) : null;
                    if (due && now > due) return "Son tarih geçti";
                    if (attempts >= 3) return "Maks deneme aşıldı";
                    return `Teslim Et (${attempts}/3)`;
                  })()}
                </button>
                {a.submission && (
                  <>
                    <button onClick={() => navigator.clipboard?.writeText(a.submission.content || '')} style={{ padding: "8px 12px", borderRadius: 6 }}>Kopyala</button>
                    {a.submission.fileUrl && (
                      <a href={a.submission.fileUrl} target="_blank" rel="noreferrer" style={{ padding: '8px 12px', borderRadius: 6, background: '#f0f0f0', textDecoration: 'none' }}>Dosyayı Aç</a>
                    )}
                    {/* Yeniden Gönder button - only show when allowed */}
                      <div style={{ marginTop: 6, fontSize: 12, color: '#666' }}>Kalan deneme: {Math.max(0, 3 - (a.submissionCount || 0))}</div>
                      {(() => {
                      const now = new Date();
                      const due = a.dueDate ? new Date(a.dueDate) : null;
                      const attempts = a.submissionCount || 0;
                      const allowed = (!(due && now > due) && attempts < 3);
                      if (!allowed) return null;
                      // if currently editing show cancel button instead
                      if (editing[a._id]) {
                        return (
                          <button onClick={() => {
                            // cancel editing and reset draft to last submission
                            if (a.submission && a.submission.content) {
                              setDrafts(prev => ({ ...prev, [a._id]: a.submission.content }));
                            }
                            setFileInputs(prev => ({ ...prev, [a._id]: null }));
                            setEditing(prev => ({ ...prev, [a._id]: false }));
                          }} style={{ padding: '8px 12px', borderRadius: 6 }}>İptal</button>
                        );
                      }
                      return (
                        <button onClick={() => {
                          const ok = window.confirm('Ödevi tekrar göndermek istediğinizden emin misiniz? Bu yeni bir teslim olacaktır ve deneme hakkınızı tüketecektir.');
                          if (!ok) return;
                          // enable editing
                          setEditing(prev => ({ ...prev, [a._id]: true }));
                        }} style={{ padding: '8px 12px', borderRadius: 6, background: '#ffc107', border: 'none' }}>Yeniden Gönder</button>
                      );
                    })()}
                  </>
                )}
                <Link to={`/course/${a.courseId}`} style={{ marginLeft: "auto", alignSelf: "center", color: "#007bff", textDecoration: "none" }}>Kursa Git</Link>
              </div>
              {/* Submission history (student) */}
              <div style={{ marginTop: 12 }}>
                <details>
                  <summary style={{ cursor: 'pointer' }}>Teslim Geçmişini Gör</summary>
                  <SubmissionHistory assignmentId={a._id} />
                </details>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

export default UserPanel;

// Small component to fetch and show student's submission history for an assignment
function SubmissionHistory({ assignmentId }) {
  const apiUrl = React.useContext(ApiUrlContext);
  const [history, setHistory] = React.useState([]);
  const [loading, setLoading] = React.useState(false);

  useEffect(() => {
    let mounted = true;
    const fetchHistory = async () => {
      setLoading(true);
      try {
        const token = localStorage.getItem('token');
        const res = await fetch(`${apiUrl}/assignments/${assignmentId}/my-submissions`, { headers: { Authorization: `Bearer ${token}` } });
        if (res.ok) {
          const data = await res.json();
          if (mounted) setHistory(data);
        }
      } catch (e) {
        console.error(e);
      } finally {
        if (mounted) setLoading(false);
      }
    };
    fetchHistory();
    return () => { mounted = false };
  }, [assignmentId, apiUrl]);

  if (loading) return <div>Yükleniyor...</div>;
  if (!history || history.length === 0) return <div style={{ color: '#666', marginTop: 8 }}>Geçmiş yok.</div>;
  return (
    <div style={{ marginTop: 8 }}>
      {history.map(h => (
        <div key={h._id} style={{ padding: 8, borderBottom: '1px solid #eee' }}>
          <div style={{ fontSize: 13, color: '#666' }}>Tarih: {new Date(h.submittedAt).toLocaleString('tr-TR')}</div>
          <div style={{ marginTop: 6 }}>{h.content}</div>
          {h.fileUrl && (
            <div style={{ marginTop: 6 }}><a href={h.fileUrl} target="_blank" rel="noreferrer">Dosyayı indir / aç</a></div>
          )}
          {h.grade !== null && <div style={{ marginTop: 6 }}>Not: {h.grade} — Geri bildirim: {h.feedback}</div>}
        </div>
      ))}
    </div>
  );
}