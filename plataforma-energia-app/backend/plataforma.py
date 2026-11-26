"""
Plataforma de Comercio de Energía — lógica de dominio (patrón Singleton).
Este módulo es consumido por main.py (API FastAPI).
"""

from __future__ import annotations
from dataclasses import dataclass, field, asdict, replace
from datetime import datetime
from statistics import mean
from threading import Lock
from typing import Optional
import copy
import itertools
import random

from analisis_comunidad import crear_visitante
from catalogo_dispositivos import fabrica_fichas
from configuracion_hogar import ConfiguracionHogar, HistorialConfiguracion
from coordinacion_hogar import (
    CAPACIDAD_POR_BATERIA_KWH,
    Bateria,
    CentralEnergiaHogar,
    Medidor,
    PanelSolar,
    PuntoMercado,
)
from estados_orden import ABIERTA, EstadoOrden
from estrategias_precio import EstrategiaPrecio, PrecioVendedor, crear_estrategia
from eventos_mercado import (
    ORDEN_CANCELADA,
    ORDEN_PUBLICADA,
    TRANSACCION_EJECUTADA,
    AlertaPrecio,
    EstadisticasMercado,
    MercadoEventos,
)
from factory_method import DispositivoIoT, crear_dispositivo
from jerarquia import DispositivoHoja, GrupoEnergetico
from liquidaciones import crear_liquidacion
from notificaciones import Mensaje, crear_servicio, obtener_canal
from operaciones_mercado import GestorOperaciones, crear_comando
from pagos import obtener_pasarela
from precios import CostoBase, CostoEnergia, aplicar_ajustes
from recorrido_ordenes import COMPRA, VENTA, LibroOrdenes
from reglas_automaticas import LIMITE_REGLAS, Regla, evaluar_reglas, interpretar_regla
from reportes import DatosReporte, DirectorReportes, crear_builder
from sincronizacion import SincronizadorConReintentos, SincronizadorDispositivo, obtener_protocolo
from validacion_ordenes import SolicitudOrden, ValidadorOrden, armar_cadena

# Política de precios (patrón Decorator): franja de hora pico y número de
# compras previas a partir del cual un comprador se considera frecuente.
HORA_PICO = range(18, 21)  # 18:00 a 20:59
COMPRAS_COMPRADOR_FRECUENTE = 3


class SingletonMeta(type):
    """Metaclase que garantiza una única instancia, segura ante concurrencia."""
    _instances: dict[type, object] = {}
    _lock: Lock = Lock()

    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            with cls._lock:
                if cls not in cls._instances:
                    cls._instances[cls] = super().__call__(*args, **kwargs)
        return cls._instances[cls]


@dataclass
class Usuario:
    id: str
    nombre: str
    password_hash: str = ""
    balance_kwh: float = 0.0
    canal_notificacion: str = "email"  # "email" | "sms" | "push"
    email: str = ""
    telefono: str = ""
    pasarela_pago: str = "stripe"  # "stripe" | "payu"

    def to_dict(self):
        return {
            "id": self.id,
            "nombre": self.nombre,
            "balance_kwh": self.balance_kwh,
            "canal_notificacion": self.canal_notificacion,
            "email": self.email,
            "telefono": self.telefono,
            "pasarela_pago": self.pasarela_pago,
        }

    def destino_para(self, canal: str) -> str:
        """Dirección concreta a la que sale una notificación por ese canal."""
        if canal == "email":
            return self.email
        if canal == "sms":
            return self.telefono
        return self.id  # push: token/identificador del dispositivo


@dataclass
class Orden:
    """
    Context del patrón State: `ejecutar` y `cancelar` se delegan en el estado
    actual (estados_orden.py), que decide si la operación está permitida y a
    qué estado se pasa. La orden nunca cambia de estado por su cuenta.
    """

    id: int
    usuario_id: str
    tipo: str
    cantidad_kwh: float  # pendiente por ejecutar
    precio_kwh: float
    timestamp: datetime = field(default_factory=datetime.now)
    cantidad_inicial: float = field(init=False)
    estado: EstadoOrden = field(default=ABIERTA, init=False)
    historial_estados: list[str] = field(init=False)

    def __post_init__(self):
        self.cantidad_inicial = self.cantidad_kwh
        self.historial_estados = [self.estado.nombre]

    def cambiar_estado(self, nuevo: EstadoOrden) -> None:
        self.estado = nuevo
        self.historial_estados.append(nuevo.nombre)

    def ejecutar(self, cantidad_kwh: float) -> None:
        self.estado.ejecutar(self, cantidad_kwh)

    def cancelar(self) -> None:
        self.estado.cancelar(self)

    def puede_negociar(self) -> bool:
        return self.estado.puede_negociar()

    def to_dict(self):
        return {
            "id": self.id,
            "usuario_id": self.usuario_id,
            "tipo": self.tipo,
            "cantidad_kwh": self.cantidad_kwh,
            "cantidad_inicial": self.cantidad_inicial,
            "precio_kwh": self.precio_kwh,
            "timestamp": self.timestamp.isoformat(),
            "estado": self.estado.nombre,
            "historial_estados": list(self.historial_estados),
        }


class PlataformaEnergia(metaclass=SingletonMeta):
    """Punto único de acceso al sistema de comercio de energía."""

    def __init__(self):
        self.usuarios: dict[str, Usuario] = {}
        self.dispositivos: dict[str, DispositivoIoT] = {}
        self.ordenes_venta: list[Orden] = []
        self.ordenes_compra: list[Orden] = []
        self.historial_transacciones: list[dict] = []
        self.lecturas_iot: dict[str, list[float]] = {}
        # Bandeja de notificaciones por usuario (patrón Abstract Factory).
        self.notificaciones: dict[str, list[dict]] = {}
        # Bandeja de pagos por usuario (patrón Adapter).
        self.pagos: dict[str, list[dict]] = {}
        # Órdenes completadas o canceladas (patrón State): ya no negocian.
        self.ordenes_cerradas: list[Orden] = []
        # Eventos del mercado (patrón Observer): las estadísticas siempre
        # escuchan; las alertas de precio se suscriben por usuario.
        self.mercado = MercadoEventos()
        self.estadisticas_mercado = EstadisticasMercado()
        self.mercado.suscribir(self.estadisticas_mercado)
        self.alertas_precio: dict[str, AlertaPrecio] = {}
        # Hogar de cada usuario: batería que coordina la central (Mediator) y
        # configuración versionada con deshacer/rehacer (Memento).
        self.baterias_hogar: dict[str, Bateria] = {}
        self.configuraciones_hogar: dict[str, ConfiguracionHogar] = {}
        self.historiales_configuracion: dict[str, HistorialConfiguracion] = {}
        # Regla de precio de cierre de la subasta (patrón Strategy): por
        # defecto se paga lo que pide el vendedor, como antes.
        self.estrategia_precio: EstrategiaPrecio = PrecioVendedor()
        # Operaciones programadas y reversibles de cada usuario (patrón Command).
        self.gestores_operaciones: dict[str, GestorOperaciones] = {}
        # Reglas automáticas escritas por cada usuario (patrón Interpreter).
        self.reglas_hogar: dict[str, list[Regla]] = {}
        self._contador_ordenes = itertools.count(1)

    def registrar_usuario(
        self,
        id_: str,
        nombre: str,
        password_hash: str = "",
        canal_notificacion: str = "email",
        email: str = "",
        telefono: str = "",
        pasarela_pago: str = "stripe",
    ) -> Usuario:
        obtener_canal(canal_notificacion)  # valida el canal antes de crear el usuario
        obtener_pasarela(pasarela_pago)  # valida la pasarela antes de crear el usuario
        return self.usuarios.setdefault(
            id_,
            Usuario(
                id_,
                nombre,
                password_hash,
                canal_notificacion=canal_notificacion,
                email=email,
                telefono=telefono,
                pasarela_pago=pasarela_pago,
            ),
        )

    def actualizar_contacto(
        self, usuario_id: str, email: Optional[str] = None, telefono: Optional[str] = None
    ) -> Usuario:
        usuario = self.usuarios[usuario_id]
        if email is not None:
            usuario.email = email
        if telefono is not None:
            usuario.telefono = telefono
        return usuario

    # ---------- Notificaciones (patrón Abstract Factory) ----------
    def _servicio_notificaciones(self, usuario_id: str):
        """
        Construye el servicio de notificaciones para un usuario ELIGIENDO la
        fábrica abstracta según su canal preferido. El resto de la plataforma
        no conoce ninguna clase concreta de notificador.
        """
        usuario = self.usuarios.get(usuario_id)
        canal = usuario.canal_notificacion if usuario else "email"
        return crear_servicio(canal)

    def _guardar_notificacion(self, usuario_id: str, mensaje: Mensaje) -> dict:
        usuario = self.usuarios.get(usuario_id)
        if usuario is not None and not mensaje.destino:
            mensaje = replace(mensaje, destino=usuario.destino_para(mensaje.canal))
        registro = mensaje.to_dict()
        registro["timestamp"] = datetime.now().isoformat()
        self.notificaciones.setdefault(usuario_id, []).append(registro)
        return registro

    def cambiar_canal_notificacion(self, usuario_id: str, canal: str) -> Usuario:
        obtener_canal(canal)  # ValueError si no existe
        usuario = self.usuarios[usuario_id]
        usuario.canal_notificacion = canal
        return usuario

    def bandeja_notificaciones(self, usuario_id: str) -> list[dict]:
        return list(self.notificaciones.get(usuario_id, []))

    # ---------- Cobro de transacciones (patrón Adapter) ----------
    def cambiar_pasarela_pago(self, usuario_id: str, pasarela: str) -> Usuario:
        obtener_pasarela(pasarela)  # ValueError si no existe
        usuario = self.usuarios[usuario_id]
        usuario.pasarela_pago = pasarela
        return usuario

    def _cobrar_transaccion(self, tx: dict) -> dict:
        """
        Cobra el total de la transacción al comprador usando SU pasarela de
        pago preferida (patrón Adapter): la plataforma solo conoce la
        interfaz PasarelaPago, nunca el SDK concreto de Stripe ni de PayU.
        """
        comprador = self.usuarios.get(tx["comprador"])
        nombre_pasarela = comprador.pasarela_pago if comprador else "stripe"
        resultado = obtener_pasarela(nombre_pasarela).procesar_pago(
            tx["comprador"], tx["total"], f"Compra de {tx['cantidad_kwh']} kWh"
        )
        registro = asdict(resultado)
        self.pagos.setdefault(tx["comprador"], []).append(registro)
        return registro

    def bandeja_pagos(self, usuario_id: str) -> list[dict]:
        return list(self.pagos.get(usuario_id, []))

    # ---------- Precio final de la transacción (patrón Decorator) ----------
    def _ajustes_para(self, comprador: str, vendedor: str, momento: datetime) -> list[str]:
        """
        Decide QUÉ capas aplicar a una transacción y en qué orden: primero
        los descuentos, luego los recargos, luego el cargo fijo y al final la
        comisión de la plataforma. Cómo se calcula cada capa lo resuelve su
        decorador en precios.py.
        """
        ajustes = []
        if any(d.usuario_id == vendedor and d.tipo == "panel_solar" for d in self.dispositivos.values()):
            ajustes.append("renovable")
        compras_previas = sum(1 for tx in self.historial_transacciones if tx["comprador"] == comprador)
        if compras_previas >= COMPRAS_COMPRADOR_FRECUENTE:
            ajustes.append("frecuente")
        if momento.hour in HORA_PICO:
            ajustes.append("hora_pico")
        ajustes += ["uso_red", "comision"]
        return ajustes

    def _calcular_costo(
        self, cantidad_kwh: float, precio_kwh: float, comprador: str, vendedor: str, momento: datetime
    ) -> CostoEnergia:
        """Envuelve el costo base con las capas que le corresponden (Decorator)."""
        return aplicar_ajustes(
            CostoBase(cantidad_kwh, precio_kwh), self._ajustes_para(comprador, vendedor, momento)
        )

    def cotizar(self, cantidad_kwh: float, precio_kwh: float, ajustes: list[str]) -> dict:
        """Simula el precio con los ajustes elegidos, en el orden elegido."""
        base = CostoBase(cantidad_kwh, precio_kwh)
        costo = aplicar_ajustes(base, ajustes)
        return {"subtotal": base.total(), "total": costo.total(), "desglose": costo.desglose()}

    # ---------- Árbol energético de la comunidad (patrón Composite) ----------
    def arbol_energetico(self) -> GrupoEnergetico:
        """
        Arma el árbol Comunidad → Hogar (un usuario) → Dispositivo (hoja) con el
        estado actual del Singleton. Producción, consumo y balance de cualquier
        nivel se obtienen con la misma llamada: cada grupo delega en sus hijos.
        """
        comunidad = GrupoEnergetico("Comunidad Voltia", "comunidad")
        hogares: dict[str, GrupoEnergetico] = {}
        for usuario in self.usuarios.values():
            hogares[usuario.id] = GrupoEnergetico(f"Hogar de {usuario.nombre}", "hogar")
            comunidad.agregar(hogares[usuario.id])
        for disp in self.dispositivos.values():
            hogar = hogares.get(disp.usuario_id)
            if hogar is not None:
                hogar.agregar(DispositivoHoja(disp.id, disp.tipo, self.lecturas_iot.get(disp.id, [])))
        return comunidad

    # ---------- Análisis sobre el árbol (patrón Visitor) ----------
    def analizar_comunidad(self, analisis: str) -> dict:
        """
        Recorre el árbol del Composite con el visitante pedido. Cada análisis
        nuevo es una clase en analisis_comunidad.py; jerarquia.py no cambia.
        """
        visitante = crear_visitante(analisis)
        self.arbol_energetico().aceptar(visitante)
        return {"analisis": analisis, "resultado": visitante.resultado()}

    # ---------- Reporte energético (patrón Builder) ----------
    def _recolectar_datos_reporte(self, usuario_id: str) -> DatosReporte:
        """
        Reúne la materia prima del reporte desde el estado del Singleton. El
        builder solo le da forma; aquí no se decide ni el formato ni las
        secciones.
        """
        produccion = consumo = 0.0
        lecturas_por_dispositivo: dict[str, list[float]] = {}
        prediccion_por_dispositivo: dict[str, float | None] = {}
        for disp in self.dispositivos.values():
            if disp.usuario_id != usuario_id:
                continue
            lecturas = list(self.lecturas_iot.get(disp.id, []))
            lecturas_por_dispositivo[disp.id] = lecturas
            prediccion_por_dispositivo[disp.id] = self.predecir_siguiente_valor(disp.id)
            for lectura in lecturas:
                if lectura >= 0:
                    produccion += lectura
                else:
                    consumo += -lectura
        transacciones = [
            tx
            for tx in self.historial_transacciones
            if usuario_id in (tx["comprador"], tx["vendedor"])
        ]
        return DatosReporte(
            usuario=usuario_id,
            periodo=datetime.now().strftime("%Y-%m"),
            produccion_kwh=round(produccion, 2),
            consumo_kwh=round(consumo, 2),
            lecturas_por_dispositivo=lecturas_por_dispositivo,
            transacciones=transacciones,
            prediccion_por_dispositivo=prediccion_por_dispositivo,
        )

    def generar_reporte(self, usuario_id: str, formato: str = "detallado") -> dict:
        """
        Construye el reporte energético del usuario PASO A PASO (patrón Builder)
        en el formato pedido, y además deja el resumen en su bandeja por su
        canal (patrón Abstract Factory).
        """
        datos = self._recolectar_datos_reporte(usuario_id)

        # 1) El reporte que se devuelve, en la representación elegida.
        director = DirectorReportes(crear_builder(formato))
        reporte = director.reporte_completo(datos)

        # 2) El aviso por el canal del usuario: el builder "resumen" produce el
        #    dict plano que espera el FormateadorReporte del Abstract Factory.
        director.builder = crear_builder("resumen")
        resumen = director.reporte_ejecutivo(datos)
        mensaje = self._servicio_notificaciones(usuario_id).enviar_reporte(resumen)
        registro = self._guardar_notificacion(usuario_id, mensaje)

        return {
            "formato": formato,
            "reporte": reporte.to_dict() if hasattr(reporte, "to_dict") else reporte,
            "notificacion": registro,
        }

    # ---------- Alertas de precio (patrón Observer) ----------
    def _entregar_alerta_precio(self, usuario_id: str, orden: dict) -> None:
        """Deja el aviso en la bandeja del usuario, por su canal preferido."""
        usuario = self.usuarios.get(usuario_id)
        canal = usuario.canal_notificacion if usuario else "email"
        cuerpo = (
            f"Oferta de {orden['usuario_id']}: {orden['cantidad_kwh']} kWh a "
            f"{orden['precio_kwh']} $/kWh (orden #{orden['id']})"
        )
        self._guardar_notificacion(
            usuario_id, Mensaje(canal=canal, asunto="Alerta de precio", cuerpo=cuerpo, datos=orden)
        )

    def suscribir_alerta_precio(self, usuario_id: str, precio_max: float) -> AlertaPrecio:
        """Un usuario tiene a lo sumo una alerta: suscribir otra reemplaza la anterior."""
        if precio_max <= 0:
            raise ValueError("El precio máximo debe ser positivo")
        self.desuscribir_alerta_precio(usuario_id)
        alerta = AlertaPrecio(usuario_id, precio_max, self._entregar_alerta_precio)
        self.alertas_precio[usuario_id] = alerta
        self.mercado.suscribir(alerta)
        return alerta

    def desuscribir_alerta_precio(self, usuario_id: str) -> bool:
        alerta = self.alertas_precio.pop(usuario_id, None)
        if alerta is None:
            return False
        self.mercado.desuscribir(alerta)
        return True

    # ---------- Validación previa a publicar (patrón Chain of Responsibility) ----------
    def cadena_validacion(self) -> ValidadorOrden:
        """Primer eslabón de la cadena; cada eslabón lee el estado actual del Singleton."""
        return armar_cadena(
            existe=lambda usuario_id: usuario_id in self.usuarios,
            precio_referencia=lambda: self.estadisticas_mercado.precio_promedio,
            abiertas_de=lambda usuario_id: sum(
                1 for o in self.ordenes_venta + self.ordenes_compra if o.usuario_id == usuario_id and o.puede_negociar()
            ),
        )

    def validar_orden(self, usuario_id: str, tipo: str, cantidad_kwh: float, precio_kwh: float) -> SolicitudOrden:
        """Recorre la cadena; lanza OrdenRechazada en el primer eslabón que no se cumple."""
        return self.cadena_validacion().validar(SolicitudOrden(usuario_id, tipo, cantidad_kwh, precio_kwh))

    def publicar_venta(self, usuario_id: str, cantidad_kwh: float, precio_kwh: float) -> Orden:
        self.validar_orden(usuario_id, "venta", cantidad_kwh, precio_kwh)
        orden = Orden(next(self._contador_ordenes), usuario_id, "venta", cantidad_kwh, precio_kwh)
        self.ordenes_venta.append(orden)
        self.mercado.notificar(ORDEN_PUBLICADA, orden.to_dict())
        return orden

    def publicar_compra(self, usuario_id: str, cantidad_kwh: float, precio_kwh: float) -> Orden:
        self.validar_orden(usuario_id, "compra", cantidad_kwh, precio_kwh)
        orden = Orden(next(self._contador_ordenes), usuario_id, "compra", cantidad_kwh, precio_kwh)
        self.ordenes_compra.append(orden)
        self.mercado.notificar(ORDEN_PUBLICADA, orden.to_dict())
        return orden

    # ---------- Ciclo de vida de la orden (patrón State) ----------
    def _archivar_ordenes_cerradas(self) -> None:
        for lista in (self.ordenes_venta, self.ordenes_compra):
            self.ordenes_cerradas += [o for o in lista if not o.puede_negociar()]
        self.ordenes_venta = [o for o in self.ordenes_venta if o.puede_negociar()]
        self.ordenes_compra = [o for o in self.ordenes_compra if o.puede_negociar()]

    def cancelar_orden(self, usuario_id: str, orden_id: int) -> Orden:
        """
        Retira una orden del mercado. Si se puede o no lo decide su estado
        actual: una orden completada o ya cancelada lanza TransicionInvalida.
        """
        orden = next(
            (o for o in self.ordenes_venta + self.ordenes_compra + self.ordenes_cerradas if o.id == orden_id),
            None,
        )
        if orden is None:
            raise LookupError(f"La orden {orden_id} no existe")
        if orden.usuario_id != usuario_id:
            raise PermissionError(f"La orden {orden_id} no pertenece a '{usuario_id}'")
        orden.cancelar()
        self._archivar_ordenes_cerradas()
        self.mercado.notificar(ORDEN_CANCELADA, orden.to_dict())
        return orden

    # ---------- Recorridos del libro de órdenes (patrón Iterator) ----------
    def libro_ordenes(self) -> LibroOrdenes:
        return LibroOrdenes(self.ordenes_venta, self.ordenes_compra)

    def listar_ordenes(self, recorrido: str = "llegada", usuario_id: Optional[str] = None) -> dict:
        """El cliente elige CÓMO recorrer el libro; las listas internas no salen de aquí."""
        libro = self.libro_ordenes()
        return {
            "recorrido": recorrido,
            "ventas": [o.to_dict() for o in libro.recorrer(recorrido, VENTA, usuario_id)],
            "compras": [o.to_dict() for o in libro.recorrer(recorrido, COMPRA, usuario_id)],
        }

    def ejecutar_subasta(self) -> list[dict]:
        # Prioridad precio-tiempo por iteradores (Iterator): ya no se
        # reordenan en sitio las listas que ven los demás clientes.
        libro = self.libro_ordenes()
        transacciones = []
        for compra in libro.negociables(COMPRA):
            for venta in libro.negociables(VENTA):
                if venta.precio_kwh > compra.precio_kwh:
                    break  # las ventas siguientes son aún más caras
                if compra.puede_negociar() and venta.puede_negociar():
                    cantidad = min(compra.cantidad_kwh, venta.cantidad_kwh)
                    # El precio de cierre lo decide la estrategia configurada (Strategy).
                    precio_final = self.estrategia_precio.precio_cierre(compra, venta)
                    # Cada orden pasa a parcial o completada según su estado (State).
                    compra.ejecutar(cantidad)
                    venta.ejecutar(cantidad)

                    # Precio final = costo base + capas de ajuste (Decorator).
                    momento = datetime.now()
                    costo = self._calcular_costo(
                        cantidad, precio_final, compra.usuario_id, venta.usuario_id, momento
                    )
                    tx = {
                        "comprador": compra.usuario_id,
                        "vendedor": venta.usuario_id,
                        "cantidad_kwh": cantidad,
                        "precio_kwh": precio_final,
                        "subtotal": round(cantidad * precio_final, 2),
                        "total": costo.total(),
                        "ajustes": costo.desglose()[1:],
                        "estrategia_precio": self.estrategia_precio.nombre,
                        "timestamp": momento.isoformat(),
                    }
                    transacciones.append(tx)
                    self.historial_transacciones.append(tx)

                    # Cobro al comprador por SU pasarela (Adapter).
                    tx["pago"] = self._cobrar_transaccion(tx)

                    # Aviso a las dos partes por SU canal (Abstract Factory).
                    for usuario_id, rol in ((tx["comprador"], "comprador"), (tx["vendedor"], "vendedor")):
                        mensaje = self._servicio_notificaciones(usuario_id).avisar_puja_ganada(
                            tx, destinatario=usuario_id, rol=rol
                        )
                        self._guardar_notificacion(usuario_id, mensaje)

                    # Aviso a quien esté escuchando el mercado (Observer).
                    self.mercado.notificar(TRANSACCION_EJECUTADA, tx)

                    if not compra.puede_negociar():
                        break

        self._archivar_ordenes_cerradas()
        return transacciones

    # ---------- Precio de cierre de la subasta (patrón Strategy) ----------
    def cambiar_estrategia_precio(self, nombre: str) -> EstrategiaPrecio:
        """Reemplaza la regla en caliente; la próxima subasta ya la usa."""
        self.estrategia_precio = crear_estrategia(nombre)  # ValueError si no existe
        return self.estrategia_precio

    # ---------- Liquidación del periodo (patrón Template Method) ----------
    def liquidar_periodo(self, usuario_id: str, rol: str, periodo: Optional[str] = None) -> dict:
        """Mismos pasos para comprador y vendedor; cada rol completa los suyos."""
        periodo = periodo or datetime.now().strftime("%Y-%m")
        return crear_liquidacion(rol).liquidar(self.historial_transacciones, usuario_id, periodo)

    # ---------- Operaciones programadas (patrón Command) ----------
    def gestor_operaciones(self, usuario_id: str) -> GestorOperaciones:
        return self.gestores_operaciones.setdefault(usuario_id, GestorOperaciones())

    def programar_operacion(self, usuario_id: str, tipo: str, **datos) -> dict:
        """La plataforma es el Receiver: el comando guarda la solicitud para después."""
        gestor = self.gestor_operaciones(usuario_id)
        gestor.programar(crear_comando(self, usuario_id, tipo, **datos))
        return gestor.to_dict()

    def ejecutar_operaciones(self, usuario_id: str) -> dict:
        gestor = self.gestor_operaciones(usuario_id)
        lote = gestor.ejecutar_pendientes()
        return {"lote": lote, **gestor.to_dict()}

    def deshacer_operacion(self, usuario_id: str) -> dict:
        gestor = self.gestor_operaciones(usuario_id)
        comando = gestor.deshacer()  # OperacionInvalida si no hay o no se puede
        return {"deshecho": comando.descripcion(), **gestor.to_dict()}

    def descartar_operaciones(self, usuario_id: str) -> dict:
        gestor = self.gestor_operaciones(usuario_id)
        return {"descartadas": gestor.descartar_pendientes(), **gestor.to_dict()}

    def conectar_dispositivo(
        self,
        id_dispositivo: str,
        usuario_id: str,
        tipo: str,
        umbral_min: Optional[float] = None,
        umbral_max: Optional[float] = None,
    ) -> DispositivoIoT:
        """
        Da de alta un dispositivo IoT resolviendo su fábrica concreta según
        el tipo (patrón Factory Method): la plataforma nunca decide con un
        if/elif qué clase instanciar ni qué umbrales por defecto aplicar.
        """
        dispositivo = crear_dispositivo(tipo, id_dispositivo, usuario_id, umbral_min, umbral_max)
        self.dispositivos[id_dispositivo] = dispositivo
        self.lecturas_iot.setdefault(id_dispositivo, [])
        return dispositivo

    # ---------- Alta por clonación (patrón Prototype) ----------
    def clonar_dispositivo(
        self,
        dispositivo_id: str,
        nuevo_id: str,
        usuario_id: str,
        umbral_min: Optional[float] = None,
        umbral_max: Optional[float] = None,
    ) -> DispositivoIoT:
        """
        Da de alta un dispositivo nuevo CLONANDO uno ya calibrado, en vez de
        crearlo desde cero con los umbrales por defecto del tipo
        (`UMBRALES_IOT`). Útil para instalaciones con varios dispositivos
        idénticos (mismo tipo y mismos umbrales ajustados en campo): el
        operador no repite esos números a mano en cada alta.
        """
        original = self.dispositivos.get(dispositivo_id)
        if original is None:
            raise ValueError(f"Dispositivo {dispositivo_id} no está registrado")
        if nuevo_id in self.dispositivos:
            raise ValueError(f"Dispositivo {nuevo_id} ya existe")

        clon = copy.deepcopy(original)
        clon.id = nuevo_id
        clon.usuario_id = usuario_id
        if umbral_min is not None:
            clon.umbral_min = umbral_min
        if umbral_max is not None:
            clon.umbral_max = umbral_max

        self.dispositivos[nuevo_id] = clon
        self.lecturas_iot.setdefault(nuevo_id, [])
        return clon

    def enviar_lectura_iot(self, id_dispositivo: str, valor_kwh: float) -> None:
        if id_dispositivo not in self.dispositivos:
            raise ValueError(f"Dispositivo {id_dispositivo} no está registrado")
        self.lecturas_iot[id_dispositivo].append(valor_kwh)

        dispositivo = self.dispositivos[id_dispositivo]
        umbral = dispositivo.fuera_de_rango(valor_kwh)
        if umbral is not None:
            mensaje = self._servicio_notificaciones(dispositivo.usuario_id).avisar_alerta_iot(
                id_dispositivo, dispositivo.tipo, valor_kwh, umbral
            )
            self._guardar_notificacion(dispositivo.usuario_id, mensaje)

    def simular_lecturas(self, id_dispositivo: str, n: int = 5) -> None:
        for _ in range(n):
            self.enviar_lectura_iot(id_dispositivo, round(random.uniform(0.5, 4.0), 2))

    # ---------- Sincronización por protocolo (patrón Bridge) ----------
    def sincronizar_dispositivo(
        self, id_dispositivo: str, protocolo: str = "simulado", con_reintentos: bool = False
    ) -> float:
        """
        Obtiene una lectura nueva usando el protocolo de comunicación
        elegido (simulado/HTTP/MQTT) sin que el resto de la plataforma
        conozca esa clase concreta, y la registra igual que cualquier otra
        lectura (umbrales, alertas). `con_reintentos` envuelve la misma
        Abstraction con la RefinedAbstraction que reintenta ante fallas.
        """
        if id_dispositivo not in self.dispositivos:
            raise ValueError(f"Dispositivo {id_dispositivo} no está registrado")
        dispositivo = self.dispositivos[id_dispositivo]
        ultima = self.lecturas_iot[id_dispositivo][-1] if self.lecturas_iot[id_dispositivo] else None

        impl = obtener_protocolo(protocolo)
        sincronizador = SincronizadorConReintentos(impl) if con_reintentos else SincronizadorDispositivo(impl)
        valor = sincronizador.sincronizar(dispositivo, ultima)

        self.enviar_lectura_iot(id_dispositivo, valor)
        return valor

    def predecir_siguiente_valor(self, id_dispositivo: str, ventana: int = 3) -> Optional[float]:
        lecturas = self.lecturas_iot.get(id_dispositivo, [])
        if not lecturas:
            return None
        return round(mean(lecturas[-ventana:]), 2)

    # ---------- Catálogo de tipos de dispositivo (patrón Flyweight) ----------
    def ficha_tecnica(self, tipo: str) -> dict:
        """Ficha compartida del tipo (no se guarda copiada en cada dispositivo)."""
        return fabrica_fichas.obtener_ficha(tipo).to_dict()

    def catalogo_dispositivos(self) -> list[dict]:
        return [fabrica_fichas.obtener_ficha(t).to_dict() for t in fabrica_fichas.tipos_disponibles]

    # ---------- Configuración del hogar (patrón Memento) ----------
    def _configuracion(self, usuario_id: str) -> tuple[ConfiguracionHogar, HistorialConfiguracion]:
        if usuario_id not in self.configuraciones_hogar:
            config = ConfiguracionHogar()
            self.configuraciones_hogar[usuario_id] = config
            self.historiales_configuracion[usuario_id] = HistorialConfiguracion(config)
        return self.configuraciones_hogar[usuario_id], self.historiales_configuracion[usuario_id]

    def configuracion_hogar(self, usuario_id: str) -> dict:
        config, historial = self._configuracion(usuario_id)
        return {
            "configuracion": config.to_dict(),
            "versiones": historial.versiones(),
            "puede_deshacer": historial.puede_deshacer,
            "puede_rehacer": historial.puede_rehacer,
            "bateria": self._bateria_hogar(usuario_id).to_dict(),
        }

    def cambiar_configuracion_hogar(self, usuario_id: str, etiqueta: str, **cambios) -> dict:
        """El Caretaker respalda la versión actual antes de aplicar el cambio."""
        _, historial = self._configuracion(usuario_id)
        historial.cambiar(etiqueta or "cambio sin nombre", **cambios)
        return self.configuracion_hogar(usuario_id)

    def deshacer_configuracion_hogar(self, usuario_id: str) -> dict:
        memento = self._configuracion(usuario_id)[1].deshacer()  # SinVersiones si no hay
        return {**self.configuracion_hogar(usuario_id), "deshecho": memento.etiqueta}

    def rehacer_configuracion_hogar(self, usuario_id: str) -> dict:
        memento = self._configuracion(usuario_id)[1].rehacer()
        return {**self.configuracion_hogar(usuario_id), "rehecho": memento.etiqueta}

    # ---------- Central de energía del hogar (patrón Mediator) ----------
    def _dispositivos_de(self, usuario_id: str, tipo: str) -> list[DispositivoIoT]:
        return [d for d in self.dispositivos.values() if d.usuario_id == usuario_id and d.tipo == tipo]

    def _bateria_hogar(self, usuario_id: str) -> Bateria:
        """Capacidad = 10 kWh por cada batería conectada; arranca a media carga."""
        capacidad = CAPACIDAD_POR_BATERIA_KWH * len(self._dispositivos_de(usuario_id, "bateria"))
        bateria = self.baterias_hogar.get(usuario_id)
        if bateria is None:
            bateria = Bateria("batería", capacidad, capacidad / 2)
            self.baterias_hogar[usuario_id] = bateria
        elif bateria.capacidad_kwh != capacidad:
            bateria.ajustar_capacidad(capacidad)
        return bateria

    def _ultima_lectura_total(self, usuario_id: str, tipo: str) -> Optional[float]:
        lecturas = [
            abs(self.lecturas_iot[d.id][-1])
            for d in self._dispositivos_de(usuario_id, tipo)
            if self.lecturas_iot.get(d.id)
        ]
        return round(sum(lecturas), 6) if lecturas else None

    def coordinar_hogar(
        self, usuario_id: str, generacion_kwh: Optional[float] = None, consumo_kwh: Optional[float] = None
    ) -> dict:
        """
        Un intervalo de la central: panel, medidor, batería y mercado solo
        hablan con CentralEnergiaHogar. Si no se indican los kWh, se toma la
        última lectura de los paneles y medidores del usuario.
        """
        if generacion_kwh is None:
            generacion_kwh = self._ultima_lectura_total(usuario_id, "panel_solar")
        if consumo_kwh is None:
            consumo_kwh = self._ultima_lectura_total(usuario_id, "medidor")
        if generacion_kwh is None or consumo_kwh is None:
            raise ValueError(
                "Faltan datos: indica generación y consumo, o conecta un panel solar y un medidor con lecturas"
            )

        config, _ = self._configuracion(usuario_id)
        mercado = PuntoMercado(
            lambda kwh, precio: self.publicar_venta(usuario_id, kwh, precio).to_dict(),
            lambda kwh, precio: self.publicar_compra(usuario_id, kwh, precio).to_dict(),
        )
        panel, medidor = PanelSolar("panel solar"), Medidor("medidor")
        central = CentralEnergiaHogar(panel, medidor, self._bateria_hogar(usuario_id), mercado, config)

        panel.reportar_generacion(generacion_kwh)
        medidor.reportar_consumo(consumo_kwh)
        contexto = self._contexto_hogar(usuario_id, generacion_kwh, consumo_kwh)
        return {
            "generacion_kwh": generacion_kwh,
            "consumo_kwh": consumo_kwh,
            "registro": central.registro,
            "ordenes_publicadas": mercado.ordenes,
            "bateria": central.bateria.to_dict(),
            "reglas": config.to_dict(),
            # Reglas automáticas del usuario evaluadas con los datos del intervalo (Interpreter).
            "reglas_automaticas": evaluar_reglas(self.reglas_hogar.get(usuario_id, []), contexto),
        }

    # ---------- Reglas automáticas del hogar (patrón Interpreter) ----------
    def _contexto_hogar(
        self, usuario_id: str, generacion_kwh: Optional[float] = None, consumo_kwh: Optional[float] = None
    ) -> dict:
        """Variables que pueden usar las reglas; si falta un dato queda en None."""
        if generacion_kwh is None:
            generacion_kwh = self._ultima_lectura_total(usuario_id, "panel_solar")
        if consumo_kwh is None:
            consumo_kwh = self._ultima_lectura_total(usuario_id, "medidor")
        # Sin baterías conectadas no se crea ninguna (crearla vacía cambiaría su carga inicial).
        bateria = self._bateria_hogar(usuario_id) if self._dispositivos_de(usuario_id, "bateria") else None
        return {
            "precio": self.estadisticas_mercado.precio_promedio or None,
            "bateria": bateria.nivel_pct if bateria else None,
            "generacion": generacion_kwh,
            "consumo": consumo_kwh,
            "excedente": None if generacion_kwh is None or consumo_kwh is None else round(generacion_kwh - consumo_kwh, 6),
            "hora": datetime.now().hour,
        }

    def reglas_de(self, usuario_id: str) -> list[dict]:
        return [r.to_dict() for r in self.reglas_hogar.get(usuario_id, [])]

    def agregar_regla_hogar(self, usuario_id: str, texto: str) -> dict:
        """El texto se interpreta UNA vez (árbol sintáctico); ErrorSintaxis si no respeta la gramática."""
        reglas = self.reglas_hogar.setdefault(usuario_id, [])
        if len(reglas) >= LIMITE_REGLAS:
            raise ValueError(f"Máximo {LIMITE_REGLAS} reglas por hogar")
        regla = interpretar_regla(texto)
        reglas.append(regla)
        return regla.to_dict()

    def eliminar_regla_hogar(self, usuario_id: str, indice: int) -> dict:
        reglas = self.reglas_hogar.get(usuario_id, [])
        if not 0 <= indice < len(reglas):
            raise LookupError(f"No existe la regla {indice + 1}")
        return reglas.pop(indice).to_dict()

    def evaluar_reglas_hogar(self, usuario_id: str) -> dict:
        contexto = self._contexto_hogar(usuario_id)
        return {"contexto": contexto, "reglas": evaluar_reglas(self.reglas_hogar.get(usuario_id, []), contexto)}
