from flask import Blueprint

bp = Blueprint("doctor", __name__, url_prefix="/medico")

from . import routes  # noqa: E402,F401
