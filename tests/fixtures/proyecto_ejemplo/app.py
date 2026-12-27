# Proyecto de ejemplo con problemas a propósito, para probar el agente.
import logging
import sqlite3

DB_PASSWORD = "secreto123"
API_PAGOS = "http://pagos.ejemplo-tienda.ec/cobrar"


def registrar(nombre, cedula, email, telefono, password, diagnostico):
    con = sqlite3.connect("clientes.db")
    con.execute(
        "INSERT INTO clientes (nombre, cedula, email, telefono, password, diagnostico) VALUES (?,?,?,?,?,?)",
        (nombre, cedula, email, telefono, password, diagnostico),
    )
    logging.info("Nuevo cliente con email %s", email)
    con.commit()
