from datetime import datetime, timezone

from flask_login import UserMixin

from .extensions import db

ROLES = ("patient", "doctor", "admin")
USER_ID_FK = "user.id"

def _now():
    return datetime.now(timezone.utc)


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    full_name = db.Column(db.String(80), nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(10), nullable=False, default="patient")
    is_active_account = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime(timezone=True), default=_now)

    @property
    def is_active(self):
        return self.is_active_account


class Appointment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey(USER_ID_FK), nullable=False, index=True)
    doctor_id = db.Column(db.Integer, db.ForeignKey(USER_ID_FK), nullable=False, index=True)
    scheduled_for = db.Column(db.DateTime, nullable=False)
    reason = db.Column(db.String(200), nullable=False)
    status = db.Column(db.String(12), nullable=False, default="programada")
    created_at = db.Column(db.DateTime(timezone=True), default=_now)

    patient = db.relationship("User", foreign_keys=[patient_id])
    doctor = db.relationship("User", foreign_keys=[doctor_id])


class ClinicalNote(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    appointment_id = db.Column(db.Integer, db.ForeignKey("appointment.id"), nullable=False, index=True)
    doctor_id = db.Column(db.Integer, db.ForeignKey(USER_ID_FK), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=_now)
    updated_at = db.Column(db.DateTime(timezone=True), default=_now, onupdate=_now)

    appointment = db.relationship("Appointment", backref="notes")


class AuditLog(db.Model):
    """Bitácora de no repudio (amenaza R1): quién hizo qué y cuándo."""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey(USER_ID_FK))
    action = db.Column(db.String(40), nullable=False)
    target = db.Column(db.String(60))
    ip = db.Column(db.String(45))
    created_at = db.Column(db.DateTime(timezone=True), default=_now)
