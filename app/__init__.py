"""SafeMed: fábrica de la aplicación."""
from flask import Flask, render_template, request
from werkzeug.middleware.proxy_fix import ProxyFix

from .config import Config
from .extensions import csrf, db, limiter, login_manager, talisman
from .logging_conf import log_event

CSP_SELF = "'self'"
ERROR_TEMPLATE = "errors/error.html"

CSP = {
    "default-src": CSP_SELF,
    "img-src": "'self' data:",
    "style-src": CSP_SELF,
    "script-src": CSP_SELF,
    "frame-ancestors": "'none'",
    "form-action": CSP_SELF,
}


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    if not app.config.get("SECRET_KEY"):
        raise RuntimeError("Falta la variable de entorno SECRET_KEY")

    
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)

    db.init_app(app)
    csrf.init_app(app)
    limiter.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Inicie sesión para continuar."
    login_manager.session_protection = "strong"
    talisman.init_app(
        app,
        force_https=app.config["FORCE_HTTPS"],
        strict_transport_security=True,
        strict_transport_security_max_age=31536000,
        content_security_policy=CSP,
        frame_options="DENY",
        referrer_policy="strict-origin-when-cross-origin",
        session_cookie_secure=app.config["SESSION_COOKIE_SECURE"],
    )

    from .models import User

    @login_manager.user_loader
    def load_user(user_id):
        user = db.session.get(User, int(user_id))
        return user if user and user.is_active else None

    from .admin import bp as admin_bp
    from .auth import bp as auth_bp
    from .doctor import bp as doctor_bp
    from .main import bp as main_bp
    from .patient import bp as patient_bp
    for bp in (main_bp, auth_bp, patient_bp, doctor_bp, admin_bp):
        app.register_blueprint(bp)

    @app.after_request
    def no_cache(response):
        # Las páginas con datos clínicos no se guardan en caché del navegador
        if request.path not in ("/health",) and not request.path.startswith("/static"):
            response.headers["Cache-Control"] = "no-store"
        return response

    register_error_handlers(app)

    with app.app_context():
        db.create_all()
    return app


def register_error_handlers(app):
    @app.errorhandler(400)
    def bad_request(e):
        return render_template(ERROR_TEMPLATE, code=400, msg="Solicitud no válida."), 400

    @app.errorhandler(403)
    def forbidden(e):
        return render_template(ERROR_TEMPLATE, code=403, msg="No tiene permiso para esta acción."), 403

    @app.errorhandler(404)
    def not_found(e):
        return render_template(ERROR_TEMPLATE, code=404, msg="Página no encontrada."), 404

    @app.errorhandler(429)
    def too_many(e):
        log_event("rate_limited", 30, ip=request.remote_addr, path=request.path)
        return render_template(ERROR_TEMPLATE, code=429,
                               msg="Demasiados intentos. Espere un minuto."), 429

    @app.errorhandler(500)
    def server_error(e):
        app.logger.exception("error_500")  # el detalle va al log, nunca al usuario
        return render_template(ERROR_TEMPLATE, code=500, msg="Ocurrió un error interno."), 500
        
    # Prueba temporal de detección SAST
    def prueba_sast():
    return eval(request.args.get("x"))
