"""
Plataforma de Comercio de Energía — datos de demostración.

Arma un escenario completo usando los mismos métodos de la plataforma que usa
la API, de modo que cada registro pasa por sus patrones (Factory Method al
conectar dispositivos, Chain of Responsibility al publicar órdenes, Strategy
y Decorator en la subasta, Adapter en el cobro, Abstract Factory en los
avisos, Observer en las alertas, State en las órdenes, Interpreter en las
reglas, Memento en la configuración, Mediator en la central del hogar).

Usuarios creados (contraseña de los tres: demo1234):
    ana   — prosumidora con panel solar, batería y medidor; avisos push; paga con Stripe
    luis  — consumidor con medidor; avisos por SMS; paga con PayU
    marta — prosumidora con panel solar; avisos por email; paga con Stripe
"""

from __future__ import annotations

from typing import Callable

CLAVE_DEMO = "demo1234"

USUARIOS = (
    ("ana", "Ana Gómez", "push", "ana@voltia.co", "3001112233", "stripe"),
    ("luis", "Luis Pérez", "sms", "luis@voltia.co", "3104445566", "payu"),
    ("marta", "Marta Ruiz", "email", "marta@voltia.co", "3207778899", "stripe"),
)
DISPOSITIVOS = (
    ("ana-panel", "ana", "panel_solar", [3.2, 3.8, 4.1, 3.9]),
    ("ana-bateria", "ana", "bateria", [1.5, 1.8]),
    ("ana-medidor", "ana", "medidor", [-1.2, -1.6, -1.4]),
    ("luis-medidor", "luis", "medidor", [-2.5, -3.1, -2.8]),
    ("marta-panel", "marta", "panel_solar", [2.1, 2.6, 2.4]),
)


def cargar_datos_demo(plataforma, cifrar: Callable[[str], str]) -> dict:
    """Crea el escenario si no existe. Devuelve qué se creó."""
    if any(u[0] in plataforma.usuarios for u in USUARIOS):
        raise ValueError("Los usuarios de demostración ya existen; vacía la base de datos para volver a cargarlos")

    for id_, nombre, canal, email, telefono, pasarela in USUARIOS:
        plataforma.registrar_usuario(id_, nombre, cifrar(CLAVE_DEMO), canal, email, telefono, pasarela)
    for id_, usuario, tipo, lecturas in DISPOSITIVOS:
        plataforma.conectar_dispositivo(id_, usuario, tipo)
        for valor in lecturas:
            plataforma.enviar_lectura_iot(id_, valor)

    # Mercado: alerta de Luis (Observer), órdenes validadas por la cadena (Chain), subasta (Strategy + Decorator + Adapter).
    plataforma.suscribir_alerta_precio("luis", 0.16)
    plataforma.publicar_venta("ana", 4, 0.14)
    plataforma.publicar_venta("marta", 3, 0.15)
    plataforma.publicar_compra("luis", 5, 0.18)
    primera = plataforma.ejecutar_subasta()

    plataforma.cambiar_estrategia_precio("punto_medio")
    plataforma.publicar_venta("marta", 2, 0.16)
    plataforma.publicar_compra("ana", 1.5, 0.20)
    segunda = plataforma.ejecutar_subasta()

    # Una orden que queda abierta y otra cancelada (State).
    plataforma.publicar_venta("ana", 2, 0.19)
    cancelada = plataforma.publicar_compra("luis", 1, 0.12)
    plataforma.cancelar_orden("luis", cancelada.id)

    # Hogar de Ana: reglas (Memento), reglas automáticas (Interpreter) y un intervalo de la central (Mediator).
    plataforma.cambiar_configuracion_hogar("ana", "reserva para la noche", reserva_minima_pct=30)
    plataforma.agregar_regla_hogar("ana", "vender si precio > 0.15 y bateria > 40")
    plataforma.agregar_regla_hogar("ana", "cargar si excedente > 2 o hora < 6")
    plataforma.coordinar_hogar("ana", 5.0, 1.5)

    return {
        "usuarios": [u[0] for u in USUARIOS],
        "clave": CLAVE_DEMO,
        "dispositivos": len(DISPOSITIVOS),
        "transacciones": len(primera) + len(segunda),
        "ordenes": len(plataforma.ordenes_venta) + len(plataforma.ordenes_compra) + len(plataforma.ordenes_cerradas),
    }
