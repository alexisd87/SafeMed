from datetime import datetime

from flask import abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from ..extensions import db
from ..forms import AppointmentForm, EmptyForm
from ..logging_conf import log_event
from ..models import Appointment, User
from ..security import audit, role_required
from . import bp


def _own_appointment_or_404(cita_id):
    """Control de acceso por objeto (amenaza I1 / IDOR): filtra por propietario."""
    cita = db.session.execute(
        db.select(Appointment).filter_by(id=cita_id, patient_id=current_user.id)
    ).scalar_one_or_none()
    if cita is None:
        log_event("access_denied", 30, user_id=current_user.id, ip=request.remote_addr,
                  path=request.path, target_id=cita_id)
        abort(404)  # 404 y no 403: no confirma que la cita exista
    return cita


@bp.route("/")
@login_required
@role_required("patient")
def list_appointments():
    citas = db.session.execute(
        db.select(Appointment).filter_by(patient_id=current_user.id)
        .order_by(Appointment.scheduled_for)
    ).scalars().all()
    return render_template("patient/list.html", citas=citas, form=EmptyForm())


@bp.route("/nueva", methods=["GET", "POST"])
@login_required
@role_required("patient")
def new_appointment():
    form = AppointmentForm()
    doctors = db.session.execute(
        db.select(User).filter_by(role="doctor", is_active_account=True).order_by(User.full_name)
    ).scalars().all()
    form.doctor_id.choices = [(d.id, d.full_name) for d in doctors]
    if form.validate_on_submit():
        if form.scheduled_for.data <= datetime.now():
            flash("La fecha debe ser futura.", "error")
        else:
            cita = Appointment(patient_id=current_user.id, doctor_id=form.doctor_id.data,
                               scheduled_for=form.scheduled_for.data, reason=form.reason.data.strip())
            db.session.add(cita)
            db.session.flush()
            audit("appointment_create", f"appointment:{cita.id}")
            db.session.commit()
            flash("Cita creada.", "info")
            return redirect(url_for("patient.list_appointments"))
    return render_template("patient/new.html", form=form)


@bp.route("/<int:cita_id>")
@login_required
@role_required("patient")
def view_appointment(cita_id):
    cita = _own_appointment_or_404(cita_id)
    return render_template("patient/view.html", cita=cita, form=EmptyForm())


@bp.route("/<int:cita_id>/cancelar", methods=["POST"])
@login_required
@role_required("patient")
def cancel_appointment(cita_id):
    form = EmptyForm()
    if not form.validate_on_submit():
        abort(400)
    cita = _own_appointment_or_404(cita_id)
    cita.status = "cancelada"
    audit("appointment_cancel", f"appointment:{cita.id}")
    db.session.commit()
    flash("Cita cancelada.", "info")
    return redirect(url_for("patient.list_appointments"))
