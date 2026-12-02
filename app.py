import sqlite3
from pathlib import Path

from flask import Flask, jsonify, send_from_directory


BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "creditos.db"
app = Flask(__name__)


def get_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    with get_connection() as connection:
        connection.executescript((BASE_DIR / "database.sql").read_text(encoding="utf-8"))


@app.get("/api/creditos")
def obtener_creditos():
    with get_connection() as connection:
        datos = connection.execute(
            """
            SELECT c.email, c.curso, i.nombre
            FROM creditos AS c
            LEFT JOIN integrantes AS i ON i.credito_id = c.id
            ORDER BY i.orden
            """
        ).fetchall()

    if not datos:
        return jsonify({"error": "No hay créditos registrados."}), 404

    return jsonify(
        {
            "email": datos[0]["email"],
            "curso": datos[0]["curso"],
            "integrantes": [fila["nombre"] for fila in datos if fila["nombre"]],
        }
    )


@app.get("/")
def inicio():
    return send_from_directory(BASE_DIR, "index.html")


@app.get("/<path:archivo>")
def archivos_del_sitio(archivo):
    return send_from_directory(BASE_DIR, archivo)


if __name__ == "__main__":
    initialize_database()
    app.run(debug=True)
