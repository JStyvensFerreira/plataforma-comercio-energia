"""
Pruebas funcionales de punta a punta: se usa la API igual que el frontend
(registro, login, mercado, IoT, hogar, operaciones) y se comprueba que los
registros quedan en la base de datos SQLite y sobreviven a un reinicio.
"""

import os
import sqlite3


def contar(servidor, tabla):
    with sqlite3.connect(servidor.ruta_bd) as cx:
        return cx.execute(f"SELECT COUNT(*) FROM {tabla}").fetchone()[0]


# ---------------------------------------------------------------------------
# 1. Autenticación
# ---------------------------------------------------------------------------
class TestAutenticacion:
    def test_registro_y_login(self, servidor):
        servidor.registrar("ana")
        assert servidor.entrar("ana")

    def test_clave_incorrecta_y_usuario_repetido(self, servidor):
        servidor.registrar("ana")
        c = servidor.cliente
        assert c.post("/auth/login", json={"id": "ana", "password": "otra"}).status_code == 401
        assert c.post("/auth/registro", json={"id": "ana", "nombre": "Ana", "password": "x"}).status_code == 400

    def test_endpoint_protegido_sin_token(self, servidor):
        assert servidor.cliente.post("/ordenes/venta", json={"cantidad_kwh": 1, "precio_kwh": 0.15}).status_code == 401

    def test_el_usuario_queda_en_la_bd_sin_exponer_la_clave(self, servidor):
        servidor.registrar("ana")
        assert contar(servidor, "usuarios") == 1
        fila = servidor.cliente.get("/bd/tablas/usuarios").json()["registros"][0]
        assert fila["id"] == "ana" and "password_hash" not in fila


# ---------------------------------------------------------------------------
# 2. Mercado: publicar, validar, subastar, cobrar y avisar
# ---------------------------------------------------------------------------
class TestMercado:
    def test_flujo_completo_de_una_compraventa(self, servidor):
        ana = servidor.registrar("ana", canal_notificacion="push")
        luis = servidor.registrar("luis", canal_notificacion="sms", pasarela_pago="payu")
        c = servidor.cliente
        assert c.post("/ordenes/venta", json={"cantidad_kwh": 4, "precio_kwh": 0.14}, headers=ana).status_code == 200
        assert c.post("/ordenes/compra", json={"cantidad_kwh": 4, "precio_kwh": 0.18}, headers=luis).status_code == 200
        txs = c.post("/subasta/ejecutar").json()
        assert len(txs) == 1 and txs[0]["precio_kwh"] == 0.14  # estrategia por defecto: precio del vendedor
        assert txs[0]["pago"]["pasarela"] == "payu"  # Adapter: la pasarela del comprador
        assert any(n["asunto"] for n in c.get("/notificaciones", headers=ana).json())
        assert contar(servidor, "transacciones") == 1
        assert contar(servidor, "pagos") == 1

    def test_la_cadena_rechaza_una_orden_invalida(self, servidor):
        ana = servidor.registrar("ana")
        r = servidor.cliente.post("/ordenes/venta", json={"cantidad_kwh": -1, "precio_kwh": 0.15}, headers=ana)
        assert r.status_code == 400 and "datos_basicos" in r.json()["detail"]
        assert contar(servidor, "ordenes") == 0

    def test_cambiar_la_estrategia_cambia_el_precio_de_cierre(self, servidor):
        ana, luis = servidor.registrar("ana"), servidor.registrar("luis")
        c = servidor.cliente
        c.put("/subasta/estrategia", json={"estrategia": "punto_medio"}, headers=ana)
        c.post("/ordenes/venta", json={"cantidad_kwh": 1, "precio_kwh": 0.14}, headers=ana)
        c.post("/ordenes/compra", json={"cantidad_kwh": 1, "precio_kwh": 0.20}, headers=luis)
        assert c.post("/subasta/ejecutar").json()[0]["precio_kwh"] == 0.17

    def test_cancelar_una_orden_y_estado_final(self, servidor):
        ana = servidor.registrar("ana")
        c = servidor.cliente
        orden = c.post("/ordenes/venta", json={"cantidad_kwh": 2, "precio_kwh": 0.15}, headers=ana).json()
        assert c.post(f"/ordenes/{orden['id']}/cancelar", headers=ana).json()["estado"] == "cancelada"
        assert c.post(f"/ordenes/{orden['id']}/cancelar", headers=ana).status_code == 409


# ---------------------------------------------------------------------------
# 3. IoT y hogar
# ---------------------------------------------------------------------------
class TestHogar:
    def test_dispositivo_lecturas_y_prediccion(self, servidor):
        ana = servidor.registrar("ana")
        c = servidor.cliente
        c.post("/iot/dispositivos", json={"id": "p1", "tipo": "panel_solar"}, headers=ana)
        for valor in (2.0, 3.0, 4.0):
            c.post("/iot/dispositivos/p1/lecturas", json={"valor_kwh": valor})
        assert c.get("/iot/dispositivos/p1/prediccion").json()["prediccion_kwh"] == 3.0
        assert contar(servidor, "lecturas_iot") == 3

    def test_configuracion_reglas_y_central(self, servidor):
        ana = servidor.registrar("ana")
        c = servidor.cliente
        c.post("/iot/dispositivos", json={"id": "b1", "tipo": "bateria"}, headers=ana)
        c.put("/hogar/configuracion", json={"etiqueta": "reserva", "reserva_minima_pct": 40}, headers=ana)
        assert c.post("/hogar/reglas", json={"texto": "vender si bateria > 50"}, headers=ana).status_code == 200
        assert c.post("/hogar/reglas", json={"texto": "vender si bateria >> 50"}, headers=ana).status_code == 400
        resultado = c.post("/hogar/coordinar", json={"generacion_kwh": 5, "consumo_kwh": 1}, headers=ana).json()
        assert resultado["bateria"]["carga_kwh"] == 9.0
        assert resultado["reglas_automaticas"][0]["cumple"] is True
        assert c.post("/hogar/configuracion/deshacer", headers=ana).json()["configuracion"]["reserva_minima_pct"] == 20

    def test_operaciones_programadas_y_deshacer(self, servidor):
        ana = servidor.registrar("ana")
        c = servidor.cliente
        c.post("/operaciones", json={"tipo": "publicar_venta", "cantidad_kwh": 2, "precio_kwh": 0.15}, headers=ana)
        c.post("/operaciones", json={"tipo": "publicar_compra", "cantidad_kwh": 1, "precio_kwh": 0.12}, headers=ana)
        assert len(c.post("/operaciones/ejecutar", headers=ana).json()["lote"]["ejecutados"]) == 2
        c.post("/operaciones/deshacer", headers=ana)
        assert len(c.get("/ordenes").json()["compras"]) == 0


# ---------------------------------------------------------------------------
# 4. Persistencia: los registros sobreviven a un reinicio del servidor
# ---------------------------------------------------------------------------
class TestPersistencia:
    def test_todo_se_recupera_tras_reiniciar(self, servidor):
        ana, luis = servidor.registrar("ana"), servidor.registrar("luis")
        c = servidor.cliente
        c.post("/iot/dispositivos", json={"id": "p1", "tipo": "panel_solar"}, headers=ana)
        c.post("/iot/dispositivos/p1/lecturas", json={"valor_kwh": 3.5})
        c.put("/subasta/estrategia", json={"estrategia": "comprador"}, headers=ana)
        c.post("/mercado/alertas", json={"precio_max": 0.16}, headers=luis)
        c.post("/hogar/reglas", json={"texto": "cargar si hora < 6"}, headers=ana)
        c.post("/ordenes/venta", json={"cantidad_kwh": 3, "precio_kwh": 0.14}, headers=ana)
        c.post("/ordenes/compra", json={"cantidad_kwh": 1, "precio_kwh": 0.18}, headers=luis)
        c.post("/subasta/ejecutar")

        c = servidor.reiniciar()  # ---- apagar y encender ----
        ana = servidor.entrar("ana")
        assert c.get("/iot/dispositivos/p1/lecturas").json() == [3.5]
        assert c.get("/subasta/estrategia").json()["actual"]["nombre"] == "comprador"
        assert c.get("/mercado/alertas", headers=servidor.entrar("luis")).json()["alerta"]["precio_max"] == 0.16
        assert [r["fuente"] for r in c.get("/hogar/reglas", headers=ana).json()["reglas"]] == ["cargar si hora < 6"]
        venta = c.get("/ordenes").json()["ventas"][0]
        assert (venta["estado"], venta["cantidad_kwh"], venta["historial_estados"]) == ("parcial", 2, ["abierta", "parcial"])
        tx = c.get("/transacciones").json()
        assert len(tx) == 1 and tx[0]["precio_kwh"] == 0.18
        assert c.get("/mercado/estadisticas").json()["transacciones"] == 1

    def test_los_ids_de_orden_continuan_tras_reiniciar(self, servidor):
        ana = servidor.registrar("ana")
        servidor.cliente.post("/ordenes/venta", json={"cantidad_kwh": 1, "precio_kwh": 0.15}, headers=ana)
        c = servidor.reiniciar()
        nueva = c.post("/ordenes/venta", json={"cantidad_kwh": 1, "precio_kwh": 0.15}, headers=servidor.entrar("ana")).json()
        assert nueva["id"] == 2

    def test_una_peticion_rechazada_no_altera_la_bd(self, servidor):
        ana = servidor.registrar("ana")
        servidor.cliente.post("/ordenes/venta", json={"cantidad_kwh": 1, "precio_kwh": 0.15}, headers=ana)
        servidor.cliente.post("/ordenes/venta", json={"cantidad_kwh": 0, "precio_kwh": 0.15}, headers=ana)
        assert contar(servidor, "ordenes") == 1


# ---------------------------------------------------------------------------
# 5. Datos de demostración y administración de la BD
# ---------------------------------------------------------------------------
class TestBaseDatos:
    def test_cargar_demo_y_sobrevive_al_reinicio(self, servidor):
        r = servidor.cliente.post("/bd/demo")
        assert r.status_code == 200 and r.json()["transacciones"] == 3
        assert servidor.cliente.post("/bd/demo").status_code == 409
        servidor.reiniciar()
        servidor.entrar("marta", "demo1234")
        resumen = servidor.cliente.get("/bd/resumen").json()
        assert resumen["motor"] == "SQLite" and resumen["tablas"]["usuarios"] == 3

    def test_vaciar_borra_memoria_y_bd(self, servidor):
        servidor.cliente.post("/bd/demo")
        r = servidor.cliente.post("/bd/vaciar", headers=servidor.entrar("ana", "demo1234"))
        assert r.json()["vaciada"] is True
        tablas = servidor.cliente.get("/bd/resumen").json()["tablas"]
        assert tablas.pop("ajustes") == 1  # solo queda la estrategia de precio por defecto
        assert all(n == 0 for n in tablas.values())
        servidor.reiniciar()
        assert servidor.cliente.get("/usuarios").json() == []

    def test_tabla_inexistente(self, servidor):
        assert servidor.cliente.get("/bd/tablas/secretos").status_code == 404

    def test_se_puede_desactivar_la_bd(self, servidor):
        os.environ["VOLTIA_SIN_BD"] = "1"
        import importlib
        import plataforma

        from fastapi.testclient import TestClient

        plataforma.SingletonMeta._instances.clear()
        main = importlib.reload(importlib.import_module("main"))
        c = TestClient(main.app)
        assert c.get("/bd/resumen").status_code == 409
        os.environ.pop("VOLTIA_SIN_BD")
