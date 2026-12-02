from flask import Flask, render_template, request, redirect, url_for, session, flash
import os
import re
import mysql.connector
from mysql.connector import IntegrityError
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
# Clave para administrar las sesiones
app.secret_key = "clave_secreta_ods14_2026"

# Configuración de MySQL mediante variables de entorno
MYSQL_HOST = os.environ.get("MYSQL_HOST", "localhost")
MYSQL_DATABASE = os.environ.get("MYSQL_DATABASE", "ods14")
MYSQL_USER = os.environ.get("MYSQL_USER", "root")
MYSQL_PASSWORD = os.environ.get("MYSQL_PASSWORD", "")
UBICACIONES_REPORTE = ["Playa", "Costa", "Río o arroyo", "Mar abierto", "Otro"]
RESIDUOS_REPORTE = ["Botellas", "Bolsas", "Redes de pesca", "Envases", "Otro"]


# CONEXIÓN CON LA BASE DE DATOS
def conectar():
    if not MYSQL_PASSWORD:
        raise RuntimeError("Configurá MYSQL_PASSWORD antes de iniciar la aplicación.")

    return mysql.connector.connect(
        host=MYSQL_HOST,
        user=MYSQL_USER,
        password=MYSQL_PASSWORD,
        database=MYSQL_DATABASE,
        charset="utf8mb4",
    )


# CREAR TABLA DE USUARIOS
def crear_tabla():
    if not MYSQL_PASSWORD:
        raise RuntimeError("Configurá MYSQL_PASSWORD antes de iniciar la aplicación.")
    if not re.fullmatch(r"[A-Za-z0-9_]+", MYSQL_DATABASE):
        raise RuntimeError("MYSQL_DATABASE solo puede contener letras, números y guiones bajos.")

    conexion_sistema = mysql.connector.connect(
        host=MYSQL_HOST,
        user=MYSQL_USER,
        password=MYSQL_PASSWORD,
        charset="utf8mb4",
    )
    try:
        with conexion_sistema.cursor() as cursor:
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{MYSQL_DATABASE}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
    finally:
        conexion_sistema.close()

    conexion = conectar()
    try:
        with conexion.cursor() as cursor:
            cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
            usuario VARCHAR(255) UNIQUE NOT NULL,
            password VARCHAR(255) NOT NULL
        ) ENGINE=InnoDB
    """)
            cursor.execute("""
        CREATE TABLE IF NOT EXISTS reportes (
            id INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
            ubicacion VARCHAR(100) NOT NULL,
            residuo VARCHAR(100) NOT NULL,
            gravedad TINYINT UNSIGNED NOT NULL,
            descripcion TEXT NOT NULL,
            fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB
    """)
        conexion.commit()
    finally:
        conexion.close()


# FUNCIÓN PARA GUARDAR USUARIOS (INSERT)
def guardar(usuario, password):
    conexion = conectar()
    password_encriptada = generate_password_hash(password)
    cursor = conexion.cursor()
    try:
        cursor.execute(
            "INSERT INTO usuarios (usuario, password) VALUES (%s, %s)",
            (usuario, password_encriptada)
        )
        conexion.commit()
        return True
    except IntegrityError:
        return False
    finally:
        cursor.close()
        conexion.close()


# FUNCIÓN PARA VALIDAR EL INICIO DE SESIÓN (SELECT)
def validar(usuario, password):
    conexion = conectar()
    try:
        with conexion.cursor(dictionary=True) as cursor:
            cursor.execute(
                "SELECT * FROM usuarios WHERE usuario = %s",
                (usuario,)
            )
            usuario_encontrado = cursor.fetchone()
    finally:
        conexion.close()

    if usuario_encontrado:
        if check_password_hash(usuario_encontrado["password"], password):
            return usuario_encontrado
    return None


# PÁGINA PRINCIPAL: INICIO DE SESIÓN
@app.route("/")
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        usuario = request.form["usuario"].strip()
        password = request.form["password"]

        resultado = validar(usuario, password)
        if resultado:
            session["usuario"] = resultado["usuario"]
            return redirect(url_for("home"))
        else:
            flash("Usuario o contraseña incorrectos.", "error")

    return render_template("index-sesion.html")


# REGISTRO DE USUARIOS
@app.route("/registro", methods=["GET", "POST"])
def registro():
    if request.method == "POST":
        usuario = request.form["usuario"].strip()
        password = request.form["password"]
        confirmar = request.form["confirmar"]

        if not usuario or not password:
            flash("Completá todos los campos.", "error")
        elif len(password) < 6:
            flash("La contraseña debe tener al menos 6 caracteres.", "error")
        elif password != confirmar:
            flash("Las contraseñas no coinciden.", "error")
        else:
            resultado = guardar(usuario, password)
            if resultado:
                flash("¡Cuenta creada correctamente! Ya podés iniciar sesión.", "exito")
                return redirect(url_for("login"))
            else:
                flash("Ese nombre de usuario ya está registrado.", "error")

    return render_template("registro.html")


# PÁGINA DESPUÉS DE INICIAR SESIÓN
@app.route("/home")
def home():
    if "usuario" not in session:
        return redirect(url_for("login"))

    return render_template(
        "home-sesion.html",
        usuario=session["usuario"]
    )


# CERRAR SESIÓN
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# RUTAS OPCIONALES PARA TUS OTRAS PÁGINAS HTML (si las ponés en templates/)
@app.route("/index.html")
def pagina_inicio():
    return render_template("index.html")


@app.route("/efectos.html")
def pagina_efectos():
    return render_template("efectos.html")


@app.route("/reciclaje.html")
def pagina_reciclaje():
    return render_template("reciclaje.html")


@app.route("/creditos.html")
def pagina_creditos():
    return render_template("creditos.html")


@app.route("/reporte.html", methods=["GET", "POST"])
def reporte():
    if request.method == "POST":
        ubicacion = request.form.get("ubicacion", "")
        residuo = request.form.get("residuo", "")
        gravedad = request.form.get("gravedad", "")
        descripcion = request.form.get("descripcion", "").strip()

        if ubicacion not in UBICACIONES_REPORTE:
            return redirect(url_for("reporte", error="ubicacion"))
        elif residuo not in RESIDUOS_REPORTE:
            return redirect(url_for("reporte", error="residuo"))
        elif gravedad not in {"1", "2", "3", "4", "5"}:
            return redirect(url_for("reporte", error="gravedad"))
        elif not descripcion or len(descripcion) > 2000:
            return redirect(url_for("reporte", error="descripcion"))

        crear_tabla()
        conexion = conectar()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    """INSERT INTO reportes
                    (ubicacion, residuo, gravedad, descripcion)
                    VALUES (%s, %s, %s, %s)""",
                    (ubicacion, residuo, int(gravedad), descripcion)
                )
            conexion.commit()
        finally:
            conexion.close()

        return redirect(url_for("reporte", enviado="1"))

    return render_template("reporte.html")


# EJECUTAR APLICACIÓN
if __name__ == "__main__":
    crear_tabla()
    app.run(debug=True)