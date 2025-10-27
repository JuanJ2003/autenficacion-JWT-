from flask import Flask, send_from_directory
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from rutas import auth_bp,admin_bp, docente_bp, estudiante_bp

app = Flask(
    __name__,
    static_folder="static",
    static_url_path="/"
)

CORS(app)
app.config["JWT_SECRET_KEY"] = "clave_super_secreta_escuela"
jwt = JWTManager(app)

#Registrar el blueprint
app.register_blueprint(auth_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(docente_bp)
app.register_blueprint(estudiante_bp)

@app.route("/")
def index():
    return send_from_directory(app.static_folder, "index.html")

if __name__ == "__main__":
    app.run(debug=True)
