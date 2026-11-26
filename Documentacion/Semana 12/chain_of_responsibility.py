"""
Patrón Chain of Responsibility — validación de una orden antes de publicarla en el mercado.

Problema: antes de que una orden de compra o de venta entre al libro hay que
revisar varias cosas, cada una con su propia lógica: que el usuario exista,
que la cantidad y el precio tengan sentido, que el precio no se aleje de
forma sospechosa del precio de referencia del mercado y que el usuario no
inunde el libro con demasiadas órdenes abiertas. Si todo eso se escribe como
un bloque de if dentro de `publicar_orden`, el método crece con cada regla
nueva, el orden de las revisiones queda escondido y no se puede quitar,
agregar o reordenar una revisión sin tocar el código que publica.

Solución (Chain of Responsibility):

    - Handler `ValidadorOrden`: interfaz común `validar(solicitud)` y una
      referencia al siguiente eslabón (`enlazar` devuelve el siguiente, para
      armar la cadena en una sola línea).
    - Concrete Handlers `UsuarioRegistrado`, `DatosBasicos`, `PrecioRazonable`
      y `LimiteOrdenesAbiertas`: cada uno revisa UNA cosa. Si la solicitud no
      la cumple, la rechaza (`OrdenRechazada`) y la cadena se detiene; si la
      cumple, se la pasa al siguiente.
    - Client `Mercado.publicar`: solo conoce el primer eslabón. No sabe
      cuántos validadores hay ni en qué orden.

Ejecutar este archivo directamente corre una demo por consola:
    python "Documentacion/Semana 12/chain_of_responsibility.py"
"""

from __future__ import annotations

from abc import ABC
from dataclasses import dataclass, field


class OrdenRechazada(ValueError):
    """Un eslabón de la cadena rechazó la solicitud."""

    def __init__(self, eslabon: str, motivo: str) -> None:
        super().__init__(f"{eslabon}: {motivo}")
        self.eslabon = eslabon
        self.motivo = motivo


@dataclass
class SolicitudOrden:
    usuario: str
    tipo: str  # "compra" | "venta"
    cantidad_kwh: float
    precio_kwh: float
    revisada_por: list[str] = field(default_factory=list)


# ===========================================================================
# HANDLER — interfaz común y enlace al siguiente eslabón
# ===========================================================================
class ValidadorOrden(ABC):
    nombre: str = ""

    def __init__(self) -> None:
        self._siguiente: ValidadorOrden | None = None

    def enlazar(self, siguiente: ValidadorOrden) -> ValidadorOrden:
        """Encadena y devuelve el siguiente: a.enlazar(b).enlazar(c)."""
        self._siguiente = siguiente
        return siguiente

    def validar(self, solicitud: SolicitudOrden) -> SolicitudOrden:
        self._revisar(solicitud)  # lanza OrdenRechazada si no cumple
        solicitud.revisada_por.append(self.nombre)
        if self._siguiente is not None:
            return self._siguiente.validar(solicitud)
        return solicitud

    def _revisar(self, solicitud: SolicitudOrden) -> None:
        """Por defecto no revisa nada: solo deja pasar."""

    def _rechazar(self, motivo: str) -> None:
        raise OrdenRechazada(self.nombre, motivo)

    def eslabones(self) -> list[str]:
        nombres, actual = [], self
        while actual is not None:
            nombres.append(actual.nombre)
            actual = actual._siguiente
        return nombres


# ===========================================================================
# CONCRETE HANDLERS — cada eslabón revisa una sola cosa
# ===========================================================================
class UsuarioRegistrado(ValidadorOrden):
    nombre = "usuario_registrado"

    def __init__(self, usuarios: set[str]) -> None:
        super().__init__()
        self._usuarios = usuarios

    def _revisar(self, solicitud):
        if solicitud.usuario not in self._usuarios:
            self._rechazar(f"el usuario '{solicitud.usuario}' no está registrado")


class DatosBasicos(ValidadorOrden):
    nombre = "datos_basicos"

    def _revisar(self, solicitud):
        if solicitud.tipo not in ("compra", "venta"):
            self._rechazar("el tipo debe ser 'compra' o 'venta'")
        if solicitud.cantidad_kwh <= 0:
            self._rechazar("la cantidad debe ser positiva")
        if solicitud.precio_kwh <= 0:
            self._rechazar("el precio debe ser positivo")


class PrecioRazonable(ValidadorOrden):
    """Rechaza precios que se alejan más de `factor` veces del precio de referencia."""

    nombre = "precio_razonable"

    def __init__(self, precio_referencia: float | None, factor: float = 3.0) -> None:
        super().__init__()
        self._referencia = precio_referencia
        self._factor = factor

    def _revisar(self, solicitud):
        if not self._referencia:
            return  # sin historial de precios no hay contra qué comparar
        minimo, maximo = self._referencia / self._factor, self._referencia * self._factor
        if not minimo <= solicitud.precio_kwh <= maximo:
            self._rechazar(
                f"el precio {solicitud.precio_kwh} está fuera del rango razonable "
                f"[{round(minimo, 4)}, {round(maximo, 4)}]"
            )


class LimiteOrdenesAbiertas(ValidadorOrden):
    nombre = "limite_ordenes_abiertas"

    def __init__(self, abiertas_por_usuario: dict[str, int], limite: int = 5) -> None:
        super().__init__()
        self._abiertas = abiertas_por_usuario
        self._limite = limite

    def _revisar(self, solicitud):
        if self._abiertas.get(solicitud.usuario, 0) >= self._limite:
            self._rechazar(f"ya tiene {self._limite} órdenes abiertas")


# ===========================================================================
# CLIENT — solo conoce el primer eslabón
# ===========================================================================
class Mercado:
    def __init__(self, usuarios: set[str], precio_referencia: float | None = None, limite_abiertas: int = 5):
        self.usuarios = usuarios
        self.ordenes: list[SolicitudOrden] = []
        self.abiertas: dict[str, int] = {}
        self.cadena = UsuarioRegistrado(usuarios)
        (self.cadena
            .enlazar(DatosBasicos())
            .enlazar(PrecioRazonable(precio_referencia))
            .enlazar(LimiteOrdenesAbiertas(self.abiertas, limite_abiertas)))

    def publicar(self, usuario: str, tipo: str, cantidad_kwh: float, precio_kwh: float) -> SolicitudOrden:
        solicitud = self.cadena.validar(SolicitudOrden(usuario, tipo, cantidad_kwh, precio_kwh))
        self.ordenes.append(solicitud)
        self.abiertas[usuario] = self.abiertas.get(usuario, 0) + 1
        return solicitud


if __name__ == "__main__":
    mercado = Mercado({"ana", "luis"}, precio_referencia=450, limite_abiertas=2)
    print(f"Cadena: {' -> '.join(mercado.cadena.eslabones())}\n")
    intentos = [
        ("ana", "venta", 5, 440),
        ("pedro", "venta", 5, 440),
        ("luis", "compra", -2, 460),
        ("luis", "compra", 2, 5000),
        ("ana", "venta", 3, 470),
        ("ana", "venta", 1, 455),
    ]
    for usuario, tipo, cantidad, precio in intentos:
        try:
            orden = mercado.publicar(usuario, tipo, cantidad, precio)
            print(f"PUBLICADA  {usuario} {tipo} {cantidad} kWh a {precio}  (revisada por {len(orden.revisada_por)} eslabones)")
        except OrdenRechazada as exc:
            print(f"RECHAZADA  {usuario} {tipo} {cantidad} kWh a {precio}  -> {exc}")
