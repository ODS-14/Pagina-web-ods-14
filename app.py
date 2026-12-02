import os
from pathlib import Path

import mysql.connector
from flask import Flask, redirect, render_template, request, send_from_directory, url_for


BASE_DIR = Path(__file__).resolve().parent
app = Flask(__name__, template_folder=str(BASE_DIR))


def conectar():
    usuario = os.getenv("MYSQL_USER")
    contraseña = os.getenv("MYSQL_PASSWORD")
    if usuario is None or contraseña is None:
        raise RuntimeError(
            "Configura las variables de entorno MYSQL_USER y MYSQL_PASSWORD."
        )

    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "localhost"),
        user=usuario,
        password=contraseña,
        database=os.getenv("MYSQL_DATABASE", "usuarios_app"),
    )


def guardar_comentario(tipo, titulo, comentario, usuario=None):
    conexion = conectar()
    cursor = None
    try:
        cursor = conexion.cursor()
        cursor.execute(
            """
            INSERT INTO feedback (tipo, titulo, descripcion, usuario)
            VALUES (%s, %s, %s, %s)
            """,
            (tipo, titulo, comentario, usuario),
        )
        conexion.commit()
    finally:
        if cursor is not None:
            cursor.close()
        conexion.close()


def obtener_comentarios():
    conexion = conectar()
    cursor = None
    try:
        cursor = conexion.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT id, tipo, titulo, descripcion, usuario, fecha
            FROM feedback
            WHERE tipo IN ('comentario', 'sugerencia')
            ORDER BY fecha DESC, id DESC
            """
        )
        return cursor.fetchall()
    finally:
        if cursor is not None:
            cursor.close()
        conexion.close()


@app.route("/creditos.html", methods=["GET", "POST"])
@app.route("/creditos", methods=["GET", "POST"])
def creditos():
    error = None
    formulario = {
        "tipo": "comentario",
        "titulo": "",
        "comentario": "",
        "usuario": "",
    }

    if request.method == "POST":
        formulario = {
            "tipo": request.form.get("tipo", ""),
            "titulo": request.form.get("titulo", "").strip(),
            "comentario": request.form.get("comentario", "").strip(),
            "usuario": request.form.get("usuario", "").strip(),
        }

        if formulario["tipo"] not in {"comentario", "sugerencia"}:
            error = "Elegí comentario o sugerencia."
        elif not formulario["titulo"] or not formulario["comentario"]:
            error = "Completá el asunto y el comentario o sugerencia."
        elif len(formulario["titulo"]) > 150:
            error = "El asunto no puede superar los 150 caracteres."
        elif len(formulario["usuario"]) > 100:
            error = "El usuario no puede superar los 100 caracteres."
        else:
            guardar_comentario(
                formulario["tipo"],
                formulario["titulo"],
                formulario["comentario"],
                formulario["usuario"] or None,
            )
            return redirect(url_for("creditos") + "#comentarios")

    return render_template(
        "creditos.html",
        registros=obtener_comentarios(),
        error=error,
        formulario=formulario,
    )


@app.get("/feedback")
def feedback():
    return redirect(url_for("creditos") + "#comentarios")


@app.get("/")
def inicio():
    return send_from_directory(BASE_DIR, "index.html")


@app.get("/<path:archivo>")
def archivos_del_sitio(archivo):
    return send_from_directory(BASE_DIR, archivo)


if __name__ == "__main__":
    app.run(debug=True)
