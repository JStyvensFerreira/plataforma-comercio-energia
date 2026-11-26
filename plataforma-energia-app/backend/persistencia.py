"""
Plataforma de Comercio de Energía — base de datos SQLite para guardar los
registros de la plataforma entre reinicios.

El Singleton `PlataformaEnergia` sigue siendo la fuente de verdad mientras la
app corre (todos los patrones trabajan sobre él, en memoria). Esta capa:

    - `cargar(plataforma)`: al arrancar, reconstruye el estado desde la BD
      (usuarios, dispositivos, lecturas, órdenes con su estado, transacciones,
      notificaciones, pagos, configuración y reglas de cada hogar, alertas de
      precio y la estrategia de precio de la subasta).
    - `guardar(plataforma)`: después de cada petición que modifica datos
      (POST/PUT/DELETE), vuelca el estado completo en tablas normales dentro
      de una sola transacción. Si algo falla, la BD queda como estaba.

Las tablas se pueden abrir con cualquier visor de SQLite (por ejemplo
DB Browser for SQLite) para mostrar los registros.

No se guardan (viven solo en memoria): el historial de deshacer/rehacer de la
configuración (Memento), la cola de operaciones programadas (Command) y la
auditoría y caché del reporte protegido (Proxy).
"""

from __future__ import annotations

import itertools
import json
import os
import sqlite3
import sys
from datetime import datetime
from threading import Lock

ESQUEMA = """
CREATE TABLE IF NOT EXISTS usuarios (
    id TEXT PRIMARY KEY, nombre TEXT NOT NULL, password_hash TEXT NOT NULL,
    balance_kwh REAL NOT NULL, canal_notificacion TEXT NOT NULL, email TEXT, telefono TEXT,
    pasarela_pago TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS dispositivos (
    id TEXT PRIMARY KEY, usuario_id TEXT NOT NULL REFERENCES usuarios(id), tipo TEXT NOT NULL,
    umbral_min REAL, umbral_max REAL
);
CREATE TABLE IF NOT EXISTS lecturas_iot (
    dispositivo_id TEXT NOT NULL REFERENCES dispositivos(id), posicion INTEGER NOT NULL, valor_kwh REAL NOT NULL,
    PRIMARY KEY (dispositivo_id, posicion)
);
CREATE TABLE IF NOT EXISTS ordenes (
    id INTEGER PRIMARY KEY, usuario_id TEXT NOT NULL REFERENCES usuarios(id), tipo TEXT NOT NULL,
    cantidad_inicial REAL NOT NULL, cantidad_pendiente REAL NOT NULL, precio_kwh REAL NOT NULL,
    estado TEXT NOT NULL, historial_estados TEXT NOT NULL, creada TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS transacciones (
    id INTEGER PRIMARY KEY, comprador TEXT NOT NULL, vendedor TEXT NOT NULL, cantidad_kwh REAL NOT NULL,
    precio_kwh REAL NOT NULL, subtotal REAL, total REAL NOT NULL, estrategia_precio TEXT, fecha TEXT NOT NULL,
    detalle_json TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS notificaciones (
    id INTEGER PRIMARY KEY, usuario_id TEXT NOT NULL, canal TEXT, asunto TEXT, fecha TEXT, detalle_json TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS pagos (
    id INTEGER PRIMARY KEY, usuario_id TEXT NOT NULL, pasarela TEXT, monto REAL, exitoso INTEGER, detalle_json TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS hogares (
    usuario_id TEXT PRIMARY KEY, reserva_minima_pct REAL, precio_venta_kwh REAL, precio_compra_max_kwh REAL,
    vender_excedente INTEGER, bateria_capacidad_kwh REAL, bateria_carga_kwh REAL
);
CREATE TABLE IF NOT EXISTS reglas_hogar (
    usuario_id TEXT NOT NULL, posicion INTEGER NOT NULL, texto TEXT NOT NULL, PRIMARY KEY (usuario_id, posicion)
);
CREATE TABLE IF NOT EXISTS alertas_precio (usuario_id TEXT PRIMARY KEY, precio_max REAL NOT NULL);
CREATE TABLE IF NOT EXISTS ajustes (clave TEXT PRIMARY KEY, valor TEXT NOT NULL);
"""

TABLAS = ("usuarios", "dispositivos", "lecturas_iot", "ordenes", "transacciones", "notificaciones", "pagos",
          "hogares", "reglas_hogar", "alertas_precio", "ajustes")


def ruta_por_defecto() -> str:
    """VOLTIA_DB manda; si no, junto al ejecutable (.exe) o en la carpeta backend/."""
    if os.environ.get("VOLTIA_DB"):
        return os.environ["VOLTIA_DB"]
    if getattr(sys, "frozen", False):
        return os.path.join(os.path.dirname(sys.executable), "voltia.db")
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "voltia.db")


class BaseDatosVoltia:
    def __init__(self, ruta: str | None = None) -> None:
        self.ruta = ruta or ruta_por_defecto()
        self._lock = Lock()
        self.ultimo_guardado: str | None = None
        with self._conectar() as cx:
            cx.executescript(ESQUEMA)

    def _conectar(self) -> sqlite3.Connection:
        cx = sqlite3.connect(self.ruta)
        cx.execute("PRAGMA foreign_keys = ON")
        return cx

    # ------------------------------------------------------------------ guardar
    def guardar(self, plataforma) -> None:
        """Vuelca el estado completo del Singleton en una sola transacción."""
        filas = self._filas(plataforma)
        with self._lock:
            cx = self._conectar()
            try:
                with cx:  # commit al final, rollback si algo falla
                    for tabla in reversed(TABLAS):  # primero las que dependen de otras
                        cx.execute(f"DELETE FROM {tabla}")
                    for tabla in TABLAS:
                        if filas[tabla]:
                            marcas = ", ".join("?" * len(filas[tabla][0]))
                            cx.executemany(f"INSERT INTO {tabla} VALUES ({marcas})", filas[tabla])
            finally:
                cx.close()
            self.ultimo_guardado = datetime.now().isoformat(timespec="seconds")

    @staticmethod
    def _filas(p) -> dict[str, list[tuple]]:
        ordenes = p.ordenes_venta + p.ordenes_compra + p.ordenes_cerradas
        filas: dict[str, list[tuple]] = {
            "usuarios": [(u.id, u.nombre, u.password_hash, u.balance_kwh, u.canal_notificacion, u.email, u.telefono,
                          u.pasarela_pago) for u in p.usuarios.values()],
            "dispositivos": [(d.id, d.usuario_id, d.tipo, d.umbral_min, d.umbral_max) for d in p.dispositivos.values()],
            "lecturas_iot": [(dispositivo, i, valor) for dispositivo, lecturas in p.lecturas_iot.items()
                             if dispositivo in p.dispositivos for i, valor in enumerate(lecturas)],
            "ordenes": [(o.id, o.usuario_id, o.tipo, o.cantidad_inicial, o.cantidad_kwh, o.precio_kwh, o.estado.nombre,
                         json.dumps(o.historial_estados), o.timestamp.isoformat()) for o in sorted(ordenes, key=lambda o: o.id)],
            "transacciones": [(i, tx["comprador"], tx["vendedor"], tx["cantidad_kwh"], tx["precio_kwh"],
                               tx.get("subtotal"), tx["total"], tx.get("estrategia_precio"), tx["timestamp"],
                               json.dumps(tx, ensure_ascii=False)) for i, tx in enumerate(p.historial_transacciones, 1)],
            "notificaciones": [], "pagos": [], "hogares": [], "reglas_hogar": [], "alertas_precio": [],
            "ajustes": [("estrategia_precio", p.estrategia_precio.nombre)],
        }
        for usuario, lista in p.notificaciones.items():
            for n in lista:
                filas["notificaciones"].append((len(filas["notificaciones"]) + 1, usuario, n.get("canal"), n.get("asunto"),
                                                n.get("timestamp"), json.dumps(n, ensure_ascii=False)))
        for usuario, lista in p.pagos.items():
            for pago in lista:
                filas["pagos"].append((len(filas["pagos"]) + 1, usuario, pago.get("pasarela"), pago.get("monto"),
                                       int(bool(pago.get("exitoso"))), json.dumps(pago, ensure_ascii=False)))
        for usuario in set(p.configuraciones_hogar) | set(p.baterias_hogar):
            c = p.configuraciones_hogar.get(usuario)
            b = p.baterias_hogar.get(usuario)
            filas["hogares"].append((
                usuario,
                c.reserva_minima_pct if c else None, c.precio_venta_kwh if c else None,
                c.precio_compra_max_kwh if c else None, int(c.vender_excedente) if c else None,
                b.capacidad_kwh if b else None, b.carga_kwh if b else None,
            ))
        for usuario, reglas in p.reglas_hogar.items():
            filas["reglas_hogar"] += [(usuario, i, r.fuente) for i, r in enumerate(reglas)]
        filas["alertas_precio"] = [(u, a.precio_max) for u, a in p.alertas_precio.items()]
        return filas

    # ------------------------------------------------------------------ cargar
    def cargar(self, plataforma) -> bool:
        """Reconstruye el estado del Singleton desde la BD. Devuelve False si la BD está vacía."""
        from configuracion_hogar import ConfiguracionHogar, HistorialConfiguracion
        from coordinacion_hogar import Bateria
        from estados_orden import ABIERTA, CANCELADA, COMPLETADA, PARCIAL
        from factory_method import crear_dispositivo
        from plataforma import Orden, Usuario
        from reglas_automaticas import interpretar_regla

        with self._lock, self._conectar() as cx:
            cx.row_factory = sqlite3.Row
            datos = {t: cx.execute(f"SELECT * FROM {t}").fetchall() for t in TABLAS}
        if not datos["usuarios"]:
            return False

        p = plataforma
        for r in datos["usuarios"]:
            p.usuarios[r["id"]] = Usuario(r["id"], r["nombre"], r["password_hash"], r["balance_kwh"],
                                          r["canal_notificacion"], r["email"] or "", r["telefono"] or "",
                                          r["pasarela_pago"])
        for r in datos["dispositivos"]:
            p.dispositivos[r["id"]] = crear_dispositivo(r["tipo"], r["id"], r["usuario_id"], r["umbral_min"], r["umbral_max"])
            p.lecturas_iot[r["id"]] = []
        for r in sorted(datos["lecturas_iot"], key=lambda r: (r["dispositivo_id"], r["posicion"])):
            p.lecturas_iot[r["dispositivo_id"]].append(r["valor_kwh"])

        estados = {e.nombre: e for e in (ABIERTA, PARCIAL, COMPLETADA, CANCELADA)}
        for r in datos["ordenes"]:
            orden = Orden(r["id"], r["usuario_id"], r["tipo"], r["cantidad_pendiente"], r["precio_kwh"],
                          datetime.fromisoformat(r["creada"]))
            orden.cantidad_inicial = r["cantidad_inicial"]
            orden.estado = estados[r["estado"]]
            orden.historial_estados = json.loads(r["historial_estados"])
            if not orden.puede_negociar():
                p.ordenes_cerradas.append(orden)
            elif orden.tipo == "venta":
                p.ordenes_venta.append(orden)
            else:
                p.ordenes_compra.append(orden)
        p._contador_ordenes = itertools.count(max((r["id"] for r in datos["ordenes"]), default=0) + 1)

        p.historial_transacciones = [json.loads(r["detalle_json"]) for r in sorted(datos["transacciones"], key=lambda r: r["id"])]
        for r in sorted(datos["notificaciones"], key=lambda r: r["id"]):
            p.notificaciones.setdefault(r["usuario_id"], []).append(json.loads(r["detalle_json"]))
        for r in sorted(datos["pagos"], key=lambda r: r["id"]):
            p.pagos.setdefault(r["usuario_id"], []).append(json.loads(r["detalle_json"]))

        for r in datos["hogares"]:
            if r["reserva_minima_pct"] is not None:
                config = ConfiguracionHogar(r["reserva_minima_pct"], r["precio_venta_kwh"], r["precio_compra_max_kwh"],
                                            bool(r["vender_excedente"]))
                p.configuraciones_hogar[r["usuario_id"]] = config
                p.historiales_configuracion[r["usuario_id"]] = HistorialConfiguracion(config)
            if r["bateria_capacidad_kwh"] is not None:
                p.baterias_hogar[r["usuario_id"]] = Bateria("batería", r["bateria_capacidad_kwh"], r["bateria_carga_kwh"])
        for r in sorted(datos["reglas_hogar"], key=lambda r: (r["usuario_id"], r["posicion"])):
            p.reglas_hogar.setdefault(r["usuario_id"], []).append(interpretar_regla(r["texto"]))
        for r in datos["alertas_precio"]:
            p.suscribir_alerta_precio(r["usuario_id"], r["precio_max"])
        ajustes = {r["clave"]: r["valor"] for r in datos["ajustes"]}
        if "estrategia_precio" in ajustes:
            p.cambiar_estrategia_precio(ajustes["estrategia_precio"])

        # Las estadísticas del mercado (Observer) se recalculan desde los registros.
        est = p.estadisticas_mercado
        est.ordenes_publicadas = len(datos["ordenes"])
        est.ordenes_canceladas = sum(1 for r in datos["ordenes"] if r["estado"] == "cancelada")
        est.transacciones = len(p.historial_transacciones)
        est.volumen_kwh = sum(tx["cantidad_kwh"] for tx in p.historial_transacciones)
        est.monto_total = sum(tx["cantidad_kwh"] * tx["precio_kwh"] for tx in p.historial_transacciones)
        return True

    # ------------------------------------------------------------------ consultas
    def resumen(self) -> dict:
        with self._lock, self._conectar() as cx:
            conteos = {t: cx.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in TABLAS}
        return {"motor": "SQLite", "ruta": os.path.abspath(self.ruta), "tablas": conteos,
                "ultimo_guardado": self.ultimo_guardado}

    def consultar(self, tabla: str, limite: int = 50) -> list[dict]:
        if tabla not in TABLAS:
            raise ValueError(f"Tabla '{tabla}' no existe. Disponibles: {', '.join(TABLAS)}")
        with self._lock, self._conectar() as cx:
            cx.row_factory = sqlite3.Row
            filas = cx.execute(f"SELECT * FROM {tabla} ORDER BY rowid DESC LIMIT ?", (limite,)).fetchall()
        salida = []
        for f in filas:
            fila = dict(f)
            fila.pop("password_hash", None)  # nunca se expone, aunque sea un hash
            if "detalle_json" in fila:
                fila["detalle_json"] = json.loads(fila["detalle_json"])
            salida.append(fila)
        return salida

    def vaciar(self) -> None:
        with self._lock, self._conectar() as cx:
            for tabla in reversed(TABLAS):
                cx.execute(f"DELETE FROM {tabla}")
        self.ultimo_guardado = None
