"""
Pruebas del patrón CHAIN OF RESPONSIBILITY — `chain_of_responsibility`.

Objetivo: verificar que la solicitud recorre los eslabones en el orden en que
se enlazaron; que cada eslabón revisa una sola cosa y, si la solicitud no la
cumple, la rechaza deteniendo la cadena; que una solicitud válida llega al
final revisada por todos; y que la cadena se puede armar, acortar o
reordenar sin tocar al cliente que publica.
"""

import pytest

from chain_of_responsibility import (
    DatosBasicos,
    LimiteOrdenesAbiertas,
    Mercado,
    OrdenRechazada,
    PrecioRazonable,
    SolicitudOrden,
    UsuarioRegistrado,
    ValidadorOrden,
)

ORDEN = ("ana", "venta", 5, 440)


@pytest.fixture
def mercado():
    return Mercado({"ana", "luis"}, precio_referencia=450, limite_abiertas=2)


def solicitud(usuario="ana", tipo="venta", cantidad=5, precio=440):
    return SolicitudOrden(usuario, tipo, cantidad, precio)


# ---------------------------------------------------------------------------
# 1. Eslabones concretos
# ---------------------------------------------------------------------------
class TestEslabones:
    def test_usuario_registrado_deja_pasar(self):
        assert UsuarioRegistrado({"ana"}).validar(solicitud()).revisada_por == ["usuario_registrado"]

    def test_usuario_no_registrado_se_rechaza(self):
        with pytest.raises(OrdenRechazada, match="no está registrado") as exc:
            UsuarioRegistrado({"ana"}).validar(solicitud(usuario="pedro"))
        assert exc.value.eslabon == "usuario_registrado"

    @pytest.mark.parametrize("tipo, cantidad, precio, motivo", [
        ("trueque", 5, 440, "tipo"), ("venta", 0, 440, "cantidad"), ("compra", 5, -1, "precio"),
    ])
    def test_datos_basicos_invalidos(self, tipo, cantidad, precio, motivo):
        with pytest.raises(OrdenRechazada, match=motivo):
            DatosBasicos().validar(solicitud(tipo=tipo, cantidad=cantidad, precio=precio))

    @pytest.mark.parametrize("precio", [150, 450, 1350])
    def test_precio_dentro_del_rango_pasa(self, precio):
        PrecioRazonable(450).validar(solicitud(precio=precio))

    @pytest.mark.parametrize("precio", [149, 1351])
    def test_precio_fuera_del_rango_se_rechaza(self, precio):
        with pytest.raises(OrdenRechazada, match="fuera del rango"):
            PrecioRazonable(450).validar(solicitud(precio=precio))

    def test_sin_precio_de_referencia_no_limita(self):
        PrecioRazonable(None).validar(solicitud(precio=99999))

    def test_limite_de_ordenes_abiertas(self):
        eslabon = LimiteOrdenesAbiertas({"ana": 3}, limite=3)
        with pytest.raises(OrdenRechazada, match="3 órdenes abiertas"):
            eslabon.validar(solicitud())
        eslabon.validar(solicitud(usuario="luis"))

    def test_rechazo_es_value_error(self):
        assert issubclass(OrdenRechazada, ValueError)


# ---------------------------------------------------------------------------
# 2. La cadena
# ---------------------------------------------------------------------------
class TestCadena:
    def test_enlazar_devuelve_el_siguiente(self):
        a, b = DatosBasicos(), PrecioRazonable(450)
        assert a.enlazar(b) is b

    def test_orden_de_los_eslabones(self, mercado):
        assert mercado.cadena.eslabones() == [
            "usuario_registrado", "datos_basicos", "precio_razonable", "limite_ordenes_abiertas",
        ]

    def test_una_orden_valida_recorre_todos_en_orden(self, mercado):
        orden = mercado.publicar(*ORDEN)
        assert orden.revisada_por == mercado.cadena.eslabones()
        assert mercado.ordenes == [orden]

    def test_el_rechazo_detiene_la_cadena(self):
        llamados = []

        class Espia(ValidadorOrden):
            nombre = "espia"

            def _revisar(self, s):
                llamados.append(s)

        cadena = DatosBasicos()
        cadena.enlazar(Espia())
        with pytest.raises(OrdenRechazada):
            cadena.validar(solicitud(cantidad=-1))
        assert llamados == []

    def test_el_primer_eslabon_que_falla_es_el_que_responde(self, mercado):
        with pytest.raises(OrdenRechazada) as exc:
            mercado.publicar("pedro", "venta", -1, 99999)  # falla en varios; responde el primero
        assert exc.value.eslabon == "usuario_registrado"

    def test_una_orden_rechazada_no_se_publica(self, mercado):
        with pytest.raises(OrdenRechazada):
            mercado.publicar("luis", "compra", 2, 5000)
        assert mercado.ordenes == []

    def test_el_limite_cuenta_las_ordenes_publicadas(self, mercado):
        mercado.publicar(*ORDEN)
        mercado.publicar(*ORDEN)
        with pytest.raises(OrdenRechazada) as exc:
            mercado.publicar(*ORDEN)
        assert exc.value.eslabon == "limite_ordenes_abiertas"
        mercado.publicar("luis", "compra", 1, 460)  # a otro usuario no le afecta

    def test_reordenar_la_cadena_cambia_quien_responde(self):
        cadena = PrecioRazonable(450)
        cadena.enlazar(UsuarioRegistrado({"ana"}))
        with pytest.raises(OrdenRechazada) as exc:
            cadena.validar(solicitud(usuario="pedro", precio=99999))
        assert exc.value.eslabon == "precio_razonable"

    def test_un_eslabon_nuevo_se_agrega_sin_tocar_los_demas(self):
        class SoloVentas(ValidadorOrden):
            nombre = "solo_ventas"

            def _revisar(self, s):
                if s.tipo != "venta":
                    self._rechazar("este mercado solo acepta ventas")

        cadena = DatosBasicos()
        cadena.enlazar(SoloVentas())
        cadena.validar(solicitud())
        with pytest.raises(OrdenRechazada, match="solo acepta ventas"):
            cadena.validar(solicitud(tipo="compra"))

    def test_eslabon_base_sin_revision_solo_deja_pasar(self):
        class Paso(ValidadorOrden):
            nombre = "paso"

        assert Paso().validar(solicitud()).revisada_por == ["paso"]
