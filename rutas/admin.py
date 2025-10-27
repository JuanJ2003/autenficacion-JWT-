from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
import sqlite3, hashlib
from . import admin_bp

def get_db_connection():
    conn = sqlite3.connect("login.db")
    conn.row_factory = sqlite3.Row
    return conn

@admin_bp.route("/register_user", methods=["POST"])
@jwt_required()
def register_user():
    admin_email = get_jwt_identity()
    conn = get_db_connection()
    admin = conn.execute("SELECT * FROM usuarios WHERE correo = ?", (admin_email,)).fetchone()

    if admin["rol"] != "admin":
        return jsonify({"msg": "Solo el administrador puede registrar usuarios"}), 403

    data = request.get_json()
    nombre = data.get("nombre")
    correo = data.get("correo")
    contraseña = hashlib.sha256(data.get("contraseña").encode()).hexdigest()
    rol = data.get("rol")

    conn.execute("INSERT INTO usuarios (nombre, correo, contraseña, rol) VALUES (?, ?, ?, ?)",
                 (nombre, correo, contraseña, rol))
    conn.commit()
    conn.close()
    return jsonify({"msg": f"Usuario {rol} registrado exitosamente"}), 201
