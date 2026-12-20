from flask import abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from ..extensions import db
from ..forms import CreateStaffForm, EmptyForm
from ..logging_conf import log_event
from ..models import AuditLog, User
from ..security import audit, hash_password, role_required
from . import bp

ADMIN_USERS = "admin.users"

@bp.route("/usuarios")
@login_required
@role_required("admin")
def users():
    all_users = db.session.execute(db.select(User).order_by(User.role, User.full_name)).scalars().all()
    return render_template("admin/users.html", users=all_users, form=EmptyForm())


@bp.route("/usuarios/nuevo", methods=["GET", "POST"])
@login_required
@role_required("admin")
def new_staff():
    form = CreateStaffForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        if db.session.execute(db.select(User.id).filter_by(email=email)).first():
            flash("Ese correo ya está registrado.", "error")
        else:
            user = User(email=email, full_name=form.full_name.data.strip(),
                        password_hash=hash_password(form.password.data), role=form.role.data)
            db.session.add(user)
            db.session.flush()
            audit("staff_create", f"user:{user.id}:{user.role}")
            db.session.commit()
            log_event("role_assigned", user_id=current_user.id, target_id=user.id,
                      role=user.role, ip=request.remote_addr)
            flash("Usuario creado.", "info")
            return redirect(url_for(ADMIN_USERS))
    return render_template("admin/new_staff.html", form=form)


@bp.route("/usuarios/<int:user_id>/estado", methods=["POST"])
@login_required
@role_required("admin")
def toggle_user(user_id):
    form = EmptyForm()
    if not form.validate_on_submit():
        abort(400)
    user = db.get_or_404(User, user_id)
    if user.id == current_user.id:
        flash("No puede desactivar su propia cuenta.", "error")
        return redirect(url_for(ADMIN_USERS))
    user.is_active_account = not user.is_active_account
    audit("user_toggle", f"user:{user.id}:{'on' if user.is_active_account else 'off'}")
    db.session.commit()
    return redirect(url_for(ADMIN_USERS))

@bp.route("/auditoria")
@login_required
@role_required("admin")
def audit_log():
    entries = db.session.execute(
        db.select(AuditLog).order_by(AuditLog.created_at.desc()).limit(200)
    ).scalars().all()
    return render_template("admin/audit.html", entries=entries)
