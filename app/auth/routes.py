from flask import flash, redirect, render_template, request, session, url_for
from flask_login import current_user, login_required, login_user, logout_user

from ..extensions import db, limiter
from ..forms import EmptyForm, LoginForm, RegisterForm
from ..logging_conf import log_event
from ..models import User
from ..security import DUMMY_HASH, audit, hash_password, verify_password
from . import bp

GENERIC_ERROR = "Credenciales inválidas."
MAIN_DASHBOARD = "main.dashboard"

@bp.route("/login", methods=["GET", "POST"])
@limiter.limit("5 per minute", methods=["POST"])  # amenaza S1: fuerza bruta
def login():
    if current_user.is_authenticated:
        return redirect(url_for(MAIN_DASHBOARD))
    form = LoginForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        user = db.session.execute(db.select(User).filter_by(email=email)).scalar_one_or_none()
        # Siempre se verifica un hash, exista o no el usuario (amenaza I4)
        valid = verify_password(user.password_hash if user else DUMMY_HASH, form.password.data)
        if user and valid and user.is_active:
            session.clear()  # nueva sesión: evita fijación (amenaza S2)
            login_user(user)
            session.permanent = True
            log_event("login_ok", user_id=user.id, ip=request.remote_addr)
            audit("login", f"user:{user.id}")
            db.session.commit()
            return redirect(url_for(MAIN_DASHBOARD))
        log_event("login_fail", 30, ip=request.remote_addr)
        flash(GENERIC_ERROR, "error")
    return render_template("auth/login.html", form=form)


@bp.route("/register", methods=["GET", "POST"])
@limiter.limit("10 per hour", methods=["POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for(MAIN_DASHBOARD))
    form = RegisterForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        exists = db.session.execute(db.select(User.id).filter_by(email=email)).first()
        if not exists:
            user = User(email=email, full_name=form.full_name.data.strip(),
                        password_hash=hash_password(form.password.data), role="patient")
            db.session.add(user)
            db.session.commit()
            log_event("register", user_id=user.id, ip=request.remote_addr)
        # Mismo mensaje exista o no el correo (no revela cuentas)
        flash("Si los datos son válidos, la cuenta quedó creada. Inicie sesión.", "info")
        return redirect(url_for("auth.login"))
    return render_template("auth/register.html", form=form)


@bp.route("/logout", methods=["POST"])
@login_required
def logout():
    form = EmptyForm()
    if form.validate_on_submit():
        log_event("logout", user_id=current_user.id, ip=request.remote_addr)
        logout_user()
        session.clear()  # cierre de sesión real
    return redirect(url_for("auth.login"))
