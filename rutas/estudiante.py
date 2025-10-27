from flask import jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
import sqlite3
from . import estudiante_bp

def get_db_connection():
    conn = sqlite3.connect("login.db")
    conn.row_factory = sqlite3.Row
    return conn

@estudiante_bp.route("/estudiante_materias", methods=["GET"])
@jwt_required()
def estudiante_materias():
    correo = get_jwt_identity()
    conn = get_db_connection()
    user = conn.execute("SELECT * FROM usuarios WHERE correo = ?", (correo,)).fetchone()
    if user["rol"] != "estudiante":
        return jsonify({"msg": "Acceso denegado"}), 403
    notas = conn.execute("""
        SELECT m.nombre AS materia, n.nota
        FROM notas n
        JOIN materias m ON n.materia_id = m.id
        WHERE n.estudiante_id = ?
    """, (user["id"],)).fetchall()
    conn.close()
    return jsonify([dict(n) for n in notas])
