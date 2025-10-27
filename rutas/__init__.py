from flask import Blueprint

# Crear el blueprint principal
auth_bp = Blueprint("auth_bp", __name__, url_prefix="/api")
admin_bp = Blueprint("admin_bp", __name__, url_prefix="/api")
docente_bp = Blueprint("docente_bp", __name__, url_prefix="/api")
estudiante_bp = Blueprint("estudiante_bp", __name__, url_prefix="/api")

# Importar las rutas después de crear el blueprint
from . import auth, admin, docente, estudiante
