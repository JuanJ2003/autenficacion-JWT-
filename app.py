from flask import Flask, request, jsonify, send_from_directory
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from flask_cors import CORS
import sqlite3
import hashlib
import os

app = Flask(__name__)
CORS(app)

# 🔐 Clave secreta para firmar los tokens
app.config["JWT_SECRET_KEY"] = "clave_super_secreta"
jwt = JWTManager(app)

# 📂 Carpeta de los archivos HTML
STATIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")


def get_db_connection():
    conn = sqlite3.connect("login.db")
    conn.row_factory = sqlite3.Row
    return conn


@app.route("/")
def index():
    return send_from_directory(STATIC_DIR, "index.html")


@app.route("/perfil")
def perfil_page():
    return send_from_directory(STATIC_DIR, "perfil.html")


@app.route("/register", methods=["POST"])
def register():
    data = request.get_json()

    if not data or "nombre" not in data or "correo" not in data or "contraseña" not in data:
        return jsonify({"msg": "Faltan campos"}), 400

    nombre = data["nombre"]
    correo = data["correo"]
    contraseña = data["contraseña"]

    contraseña_hash = hashlib.sha256(contraseña.encode()).hexdigest()

    conn = get_db_connection()
    try:
        conn.execute(
            "INSERT INTO usuarios (nombre, correo, contraseña) VALUES (?, ?, ?)",
            (nombre, correo, contraseña_hash),
        )
        conn.commit()
        return jsonify({"msg": "Usuario registrado correctamente"}), 201
    except sqlite3.IntegrityError:
        return jsonify({"msg": "El correo ya está registrado"}), 400
    finally:
        conn.close()


@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()

    if not data or "correo" not in data or "contraseña" not in data:
        return jsonify({"msg": "Faltan campos"}), 400

    correo = data["correo"]
    contraseña = data["contraseña"]
    contraseña_hash = hashlib.sha256(contraseña.encode()).hexdigest()

    conn = get_db_connection()
    user = conn.execute(
        "SELECT * FROM usuarios WHERE correo = ? AND contraseña = ?",
        (correo, contraseña_hash),
    ).fetchone()
    conn.close()

    if user:
        token = create_access_token(identity=correo)
        return jsonify({"token": token, "nombre": user["nombre"], "correo": user["correo"]}), 200
    else:
        return jsonify({"msg": "Credenciales incorrectas"}), 401


@app.route("/datos_usuario", methods=["GET"])
@jwt_required()
def datos_usuario():
    correo = get_jwt_identity()
    conn = get_db_connection()
    user = conn.execute("SELECT nombre, correo FROM usuarios WHERE correo = ?", (correo,)).fetchone()
    conn.close()
    return jsonify({"nombre": user["nombre"], "correo": user["correo"], "token_valido": True})


if __name__ == "__main__":
    app.run(debug=True)
