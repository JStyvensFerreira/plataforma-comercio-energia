"""
Pruebas funcionales de la app (API FastAPI + base de datos SQLite).

Cada prueba arranca la API desde cero con una base de datos temporal propia.
`reiniciar()` simula apagar y volver a encender el servidor: crea un
Singleton nuevo y vuelve a cargar la app, que recupera los datos desde la BD.

Ejecutar desde la raíz del repositorio:
    python -m pytest plataforma-energia-app/tests -v
"""

import importlib
import os
import sys

import pytest

BACKEND = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "backend")
if BACKEND not in sys.path:
    sys.path.insert(0, BACKEND)


class Servidor:
    """Arranca (y reinicia) la API sobre un archivo de base de datos dado."""

    def __init__(self, ruta_bd: str) -> None:
        self.ruta_bd = ruta_bd
        self.cliente = None
        self.main = None
        self.reiniciar()

    def reiniciar(self):
        from fastapi.testclient import TestClient
        import plataforma

        plataforma.SingletonMeta._instances.clear()  # "apagar" el servidor
        os.environ["VOLTIA_DB"] = self.ruta_bd
        os.environ.pop("VOLTIA_SIN_BD", None)
        self.main = importlib.reload(importlib.import_module("main"))  # "encenderlo": vuelve a cargar desde la BD
        self.cliente = TestClient(self.main.app)
        return self.cliente

    # atajos
    def registrar(self, id_, clave="clave123", **extra):
        r = self.cliente.post("/auth/registro", json={"id": id_, "nombre": id_.title(), "password": clave, **extra})
        assert r.status_code == 200, r.text
        return {"Authorization": f"Bearer {r.json()['access_token']}"}

    def entrar(self, id_, clave="clave123"):
        r = self.cliente.post("/auth/login", json={"id": id_, "password": clave})
        assert r.status_code == 200, r.text
        return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture
def servidor(tmp_path):
    srv = Servidor(str(tmp_path / "voltia_prueba.db"))
    yield srv
    import plataforma

    plataforma.SingletonMeta._instances.clear()
    os.environ.pop("VOLTIA_DB", None)
