from flask import Blueprint

bp = Blueprint("patient", __name__, url_prefix="/citas")

from . import routes  # noqa: E402,F401
