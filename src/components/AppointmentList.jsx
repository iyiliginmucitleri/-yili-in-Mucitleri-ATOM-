import React, { useState, useEffect } from "react";
import appointmentService from "../services/appointmentService";
import "../styles/appointments.css";

const AppointmentList = ({ appointmentType = "tech_lab", status = null }) => {
  const [appointments, setAppointments] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [filterStatus, setFilterStatus] = useState(status || "all");
  const token = localStorage.getItem("token");

  useEffect(() => {
    fetchAppointments();
  }, [appointmentType, filterStatus]);

  const fetchAppointments = async () => {
    try {
      setLoading(true);
      let response;

      if (appointmentType === "tech_lab") {
        const statusFilter = filterStatus === "all" ? null : filterStatus;
        response = await appointmentService.getTechLabAppointments(statusFilter, token);
      } else {
        const statusFilter = filterStatus === "all" ? null : filterStatus;
        response = await appointmentService.getAksarayAppointments(statusFilter, null, token);
      }

      setAppointments(response.appointments || []);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleCancel = async (appointmentId) => {
    if (window.confirm("Randevuyu iptal etmek istediğinize emin misiniz?")) {
      try {
        setLoading(true);
        if (appointmentType === "tech_lab") {
          await appointmentService.cancelTechLabAppointment(appointmentId, token);
        } else {
          await appointmentService.cancelAksarayAppointment(appointmentId, token);
        }
        fetchAppointments();
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    }
  };

  return (
    <div className="appointments-list-container">
      <div className="list-header">
        <h3>Randevular</h3>
        <div className="filter-controls">
          <select
            value={filterStatus}
            onChange={(e) => setFilterStatus(e.target.value)}
            className="filter-select"
          >
            <option value="all">Tümü</option>
            <option value="pending">Beklemede</option>
            <option value="approved">Onaylı</option>
            <option value="rejected">Reddedilmiş</option>
            <option value="cancelled">İptal Edilmiş</option>
          </select>
        </div>
      </div>

      {error && <div className="alert alert-error">{error}</div>}

      {loading ? (
        <p className="loading">Yükleniyor...</p>
      ) : appointments.length === 0 ? (
        <p className="empty-message">Randevu bulunamadı</p>
      ) : (
        <div className="appointments-grid">
          {appointments.map(apt => (
            <div key={apt._id} className={`appointment-item status-${apt.status}`}>
              <div className="item-header">
                <h4>
                  {apt.full_name || `${apt.first_name} ${apt.last_name}`}
                </h4>
                <span className={`status-pill ${apt.status}`}>{apt.status}</span>
              </div>

              <div className="item-content">
                {apt.purpose && (
                  <p><strong>Amaç:</strong> {apt.purpose}</p>
                )}
                {apt.event_type && (
                  <p><strong>Tür:</strong> {apt.event_type}</p>
                )}
                <p>
                  <strong>📅 Tarih:</strong> {apt.appointment_date}{" "}
                  <strong>🕐 Saat:</strong> {apt.appointment_time}
                </p>
                <p><strong>👥 Katılımcılar:</strong> {apt.participant_count} kişi</p>
                
                {apt.phone && (
                  <p><strong>📱 Telefon:</strong> {apt.phone}</p>
                )}
                {apt.email && (
                  <p><strong>📧 E-posta:</strong> {apt.email}</p>
                )}
              </div>

              <div className="item-footer">
                <small className="created-date">
                  {new Date(apt.created_at).toLocaleString("tr-TR")}
                </small>
                {apt.status === "pending" && (
                  <button
                    className="btn btn-sm btn-danger"
                    onClick={() => handleCancel(apt._id)}
                    disabled={loading}
                  >
                    İptal Et
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default AppointmentList;
