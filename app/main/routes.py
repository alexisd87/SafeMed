from flask import redirect, render_template, url_for
from flask_login import current_user, login_required

from ..extensions import db, limiter
from . import bp


@bp.route("/")
def index():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    return render_template("main/index.html")


@bp.route("/dashboard")
@login_required
def dashboard():
    target = {"patient": "patient.list_appointments",
              "doctor": "doctor.agenda",
              "admin": "admin.users"}[current_user.role]
    return redirect(url_for(target))


@bp.route("/health")
@limiter.exempt
def health():
    db.session.execute(db.text("SELECT 1"))
    return {"status": "ok"}, 200
