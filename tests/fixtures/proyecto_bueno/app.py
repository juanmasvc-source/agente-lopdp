import os

import bcrypt

CLAVE_BD = os.environ["CLAVE_BD"]
API_PAGOS = "https://pagos.ejemplo-tienda.ec/cobrar"


def registrar(nombre, email, password):
    hash_clave = bcrypt.hashpw(password.encode(), bcrypt.gensalt())
    return {"nombre": nombre, "email": email, "clave": hash_clave}


def eliminar_cuenta(usuario_id):
    """Borra todos los datos de la persona."""


def exportar_datos(usuario_id):
    """Entrega los datos de la persona en JSON (portabilidad)."""
