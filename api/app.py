import os
import socket
import psycopg2
from flask import Flask, jsonify
from psycopg2.extras import RealDictCursor

app = Flask(__name__)


def conectar_db():
    return psycopg2.connect(
        host=os.environ["DB_HOST"],
        database=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        port=5432
    )


@app.route("/")
def inicio():
    return jsonify({
        "aplicacion": "Biblioteca Digital",
        "servicio": "API",
        "estado": "funcionando"
    })


@app.route("/health")
def health():
    return jsonify({"status": "ok"}), 200


@app.route("/api/instancia")
def instancia():
    return jsonify({
        "servicio": "API",
        "instancia": socket.gethostname()
    })


@app.route("/api/libros")
def obtener_libros():
    try:
        with conectar_db() as conexion:
            with conexion.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    "SELECT id, titulo, autor, anio FROM libros ORDER BY id"
                )
                libros = cursor.fetchall()

        return jsonify(libros)

    except Exception:
        app.logger.exception("Error al consultar PostgreSQL")
        return jsonify({
            "error": "No se pudo consultar la base de datos"
        }), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
