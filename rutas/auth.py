from flask import request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from datetime import timedelta
import hashlib, sqlite3
import datetime
from . import auth_bp

def get_db_connection():
    conn = sqlite3.connect("login.db")
    conn.row_factory = sqlite3.Row
    return conn

@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    correo = data.get("correo")
    contraseña = hashlib.sha256(data.get("contraseña").encode()).hexdigest()

    conn = get_db_connection()
    user = conn.execute(
        "SELECT * FROM usuarios WHERE correo = ? AND contraseña = ?",
        (correo, contraseña)
    ).fetchone()
    conn.close()

    if not user:
        return jsonify({"msg": "Credenciales incorrectas"}), 401

    rol = user["rol"]
    if rol == "admin":
        expires = False
    elif rol == "docente":
        expires = timedelta(minutes=60)
    else:
        expires = timedelta(minutes=30)

    token = create_access_token(identity=correo, expires_delta=expires)

    return jsonify({
        "token": token,
        "nombre": user["nombre"],
        "correo": user["correo"],
        "rol": rol,
        "expiracion": "Ilimitado" if not expires else f"{expires.seconds // 60} minutos"
    }), 200


@auth_bp.route("/perfil_datos", methods=["GET"])
@jwt_required()
def perfil_datos():
    correo = get_jwt_identity()
    conn = get_db_connection()
    user = conn.execute(
        "SELECT id, nombre, correo, rol FROM usuarios WHERE correo = ?", 
        (correo,)
    ).fetchone()
    conn.close()

    if not user:
        return jsonify({"msg": "Usuario no encontrado"}), 404

    return jsonify(dict(user)), 200
