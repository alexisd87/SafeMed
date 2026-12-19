from flask import abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from ..extensions import db
from ..forms import NoteForm
from ..logging_conf import log_event
from ..models import Appointment, ClinicalNote
from ..security import audit, role_required
from . import bp


def _doctor_appointment_or_404(cita_id):
    cita = db.session.execute(
        db.select(Appointment).filter_by(id=cita_id, doctor_id=current_user.id)
    ).scalar_one_or_none()
    if cita is None:
        log_event("access_denied", 30, user_id=current_user.id, ip=request.remote_addr,
                  path=request.path, target_id=cita_id)
        abort(404)
    return cita


@bp.route("/agenda")
@login_required
@role_required("doctor")
def agenda():
    citas = db.session.execute(
        db.select(Appointment).filter_by(doctor_id=current_user.id)
        .order_by(Appointment.scheduled_for)
    ).scalars().all()
    return render_template("doctor/agenda.html", citas=citas)


@bp.route("/citas/<int:cita_id>", methods=["GET", "POST"])
@login_required
@role_required("doctor")
def appointment_notes(cita_id):
    cita = _doctor_appointment_or_404(cita_id)
    form = NoteForm()
    if form.validate_on_submit():
        note = ClinicalNote(appointment_id=cita.id, doctor_id=current_user.id,
                            content=form.content.data.strip())
        db.session.add(note)
        db.session.flush()
        audit("note_create", f"note:{note.id}")
        db.session.commit()
        flash("Nota guardada.", "info")
        return redirect(url_for("doctor.appointment_notes", cita_id=cita.id))
    return render_template("doctor/notes.html", cita=cita, form=form)
