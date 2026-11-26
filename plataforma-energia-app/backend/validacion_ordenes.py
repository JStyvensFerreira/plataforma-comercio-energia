"""
Plataforma de Comercio de Energía — validación de órdenes antes de publicarlas
(patrón Chain of Responsibility). Consumido por plataforma.py
(publicar_venta, publicar_compra, validar_orden).

Cada eslabón revisa UNA cosa; si la orden no la cumple, la rechaza con
`OrdenRechazada` y la cadena se detiene. La plataforma solo conoce el primer
eslabón: agregar, quitar o reordenar revisiones no toca el código que publica.
"""

from __future__ import annotations

from abc import ABC
from dataclasses import dataclass, field
from typing import Callable, Optional

FACTOR_PRECIO_RAZONABLE = 3.0  # precio aceptado: entre referencia/3 y referencia*3
LIMITE_ORDENES_ABIERTAS = 20


class OrdenRechazada(ValueError):
    def __init__(self, eslabon: str, motivo: str) -> None:
        super().__init__(f"{eslabon}: {motivo}")
        self.eslabon = eslabon
        self.motivo = motivo


@dataclass
class SolicitudOrden:
    usuario_id: str
    tipo: str
    cantidad_kwh: float
    precio_kwh: float
    revisada_por: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "usuario_id": self.usuario_id, "tipo": self.tipo, "cantidad_kwh": self.cantidad_kwh,
            "precio_kwh": self.precio_kwh, "revisada_por": list(self.revisada_por),
        }


# ---------------------------------------------------------------------------
# HANDLER
# ---------------------------------------------------------------------------
class ValidadorOrden(ABC):
    nombre: str = ""
    descripcion: str = ""

    def __init__(self) -> None:
        self._siguiente: Optional[ValidadorOrden] = None

    def enlazar(self, siguiente: "ValidadorOrden") -> "ValidadorOrden":
        self._siguiente = siguiente
        return siguiente

    def validar(self, solicitud: SolicitudOrden) -> SolicitudOrden:
        self._revisar(solicitud)
        solicitud.revisada_por.append(self.nombre)
        return self._siguiente.validar(solicitud) if self._siguiente else solicitud

    def _revisar(self, solicitud: SolicitudOrden) -> None:
        """Por defecto no revisa nada."""

    def _rechazar(self, motivo: str) -> None:
        raise OrdenRechazada(self.nombre, motivo)

    def eslabones(self) -> list[dict]:
        salida, actual = [], self
        while actual is not None:
            salida.append({"nombre": actual.nombre, "descripcion": actual.descripcion})
            actual = actual._siguiente
        return salida


# ---------------------------------------------------------------------------
# CONCRETE HANDLERS
# ---------------------------------------------------------------------------
class UsuarioRegistrado(ValidadorOrden):
    nombre = "usuario_registrado"
    descripcion = "El usuario existe en la plataforma"

    def __init__(self, existe: Callable[[str], bool]) -> None:
        super().__init__()
        self._existe = existe

    def _revisar(self, solicitud):
        if not self._existe(solicitud.usuario_id):
            self._rechazar(f"el usuario '{solicitud.usuario_id}' no está registrado")


class DatosBasicos(ValidadorOrden):
    nombre = "datos_basicos"
    descripcion = "Tipo válido, cantidad y precio positivos"

    def _revisar(self, solicitud):
        if solicitud.tipo not in ("compra", "venta"):
            self._rechazar("el tipo debe ser 'compra' o 'venta'")
        if solicitud.cantidad_kwh <= 0:
            self._rechazar("la cantidad debe ser positiva")
        if solicitud.precio_kwh <= 0:
            self._rechazar("el precio debe ser positivo")


class PrecioRazonable(ValidadorOrden):
    nombre = "precio_razonable"
    descripcion = (
        f"El precio no se aleja más de {FACTOR_PRECIO_RAZONABLE:g} veces del promedio del mercado "
        "(sin transacciones aún, no limita)"
    )

    def __init__(self, precio_referencia: Callable[[], float]) -> None:
        super().__init__()
        self._referencia = precio_referencia

    def _revisar(self, solicitud):
        referencia = self._referencia()
        if not referencia:
            return
        minimo, maximo = referencia / FACTOR_PRECIO_RAZONABLE, referencia * FACTOR_PRECIO_RAZONABLE
        if not minimo <= solicitud.precio_kwh <= maximo:
            self._rechazar(
                f"el precio {solicitud.precio_kwh} $/kWh está fuera del rango razonable "
                f"[{round(minimo, 4)}, {round(maximo, 4)}] (promedio del mercado {referencia})"
            )


class LimiteOrdenesAbiertas(ValidadorOrden):
    nombre = "limite_ordenes_abiertas"
    descripcion = f"Cada usuario puede tener como máximo {LIMITE_ORDENES_ABIERTAS} órdenes abiertas"

    def __init__(self, abiertas_de: Callable[[str], int]) -> None:
        super().__init__()
        self._abiertas_de = abiertas_de

    def _revisar(self, solicitud):
        if self._abiertas_de(solicitud.usuario_id) >= LIMITE_ORDENES_ABIERTAS:
            self._rechazar(f"ya tiene {LIMITE_ORDENES_ABIERTAS} órdenes abiertas; cancela alguna antes de publicar")


def armar_cadena(
    existe: Callable[[str], bool], precio_referencia: Callable[[], float], abiertas_de: Callable[[str], int]
) -> ValidadorOrden:
    """Orden de la cadena: de la revisión más barata y general a la más específica."""
    cadena = UsuarioRegistrado(existe)
    (cadena
        .enlazar(DatosBasicos())
        .enlazar(PrecioRazonable(precio_referencia))
        .enlazar(LimiteOrdenesAbiertas(abiertas_de)))
    return cadena
