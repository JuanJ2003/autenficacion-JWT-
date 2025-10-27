from flask import jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
import sqlite3
from . import docente_bp

def get_db_connection():
    conn = sqlite3.connect("login.db")
    conn.row_factory = sqlite3.Row
    return conn

@docente_bp.route("/docente_cursos", methods=["GET"])
@jwt_required()
def docente_cursos():
    correo = get_jwt_identity()
    conn = get_db_connection()
    user = conn.execute("SELECT * FROM usuarios WHERE correo = ?", (correo,)).fetchone()
    if user["rol"] != "docente":
        return jsonify({"msg": "Acceso denegado"}), 403
    cursos = conn.execute("SELECT nombre, descripcion FROM cursos WHERE docente_id = ?", (user["id"],)).fetchall()
    conn.close()
    return jsonify([dict(c) for c in cursos])
