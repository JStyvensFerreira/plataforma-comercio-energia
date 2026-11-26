"""
Pruebas del patrón INTERPRETER — `interpreter`.

Objetivo: verificar que cada expresión de la gramática (número, variable,
comparación, y, o, no) se interpreta sobre el contexto del hogar; que el
parser respeta la precedencia (no > y > o) y los paréntesis al armar el
árbol sintáctico; que una regla escrita como texto se evalúa con los datos
reales; y que un texto que no respeta la gramática se rechaza con un error
de sintaxis claro.
"""

import pytest

from interpreter import (
    ACCIONES,
    Comparacion,
    ErrorSintaxis,
    Expresion,
    No,
    Numero,
    O,
    Variable,
    Y,
    interpretar_regla,
)

CONTEXTO = {"precio": 470, "bateria": 75, "generacion": 6, "consumo": 2, "excedente": 4, "hora": 14}


def comparar(variable, op, valor):
    return Comparacion(Variable(variable), op, Numero(valor))


# ---------------------------------------------------------------------------
# 1. Expresiones terminales y no terminales
# ---------------------------------------------------------------------------
class TestExpresiones:
    def test_numero_y_variable(self):
        assert Numero(3).interpretar(CONTEXTO) == 3
        assert Variable("bateria").interpretar(CONTEXTO) == 75

    def test_variable_ausente_en_el_contexto(self):
        with pytest.raises(KeyError, match="hora"):
            Variable("hora").interpretar({})

    @pytest.mark.parametrize("op, valor, esperado", [
        (">", 450, True), ("<", 450, False), (">=", 470, True), ("<=", 469, False), ("=", 470, True),
    ])
    def test_comparaciones(self, op, valor, esperado):
        assert comparar("precio", op, valor).interpretar(CONTEXTO) is esperado

    def test_y_o_no(self):
        verdad, falso = comparar("precio", ">", 0), comparar("precio", "<", 0)
        assert Y(verdad, falso).interpretar(CONTEXTO) is False
        assert O(verdad, falso).interpretar(CONTEXTO) is True
        assert No(falso).interpretar(CONTEXTO) is True

    def test_la_expresion_abstracta_no_se_instancia(self):
        with pytest.raises(TypeError):
            Expresion()

    def test_el_arbol_se_puede_armar_a_mano(self):
        arbol = O(Y(comparar("precio", ">", 450), comparar("bateria", ">", 60)), No(comparar("hora", "<", 6)))
        assert arbol.interpretar(CONTEXTO) is True
        assert arbol.texto() == "((precio > 450 y bateria > 60) o no hora < 6)"


# ---------------------------------------------------------------------------
# 2. Parser: del texto al árbol sintáctico
# ---------------------------------------------------------------------------
class TestParser:
    def test_regla_simple(self):
        regla = interpretar_regla("vender si precio > 450")
        assert regla.accion == "vender"
        assert regla.condicion == comparar("precio", ">", 450)

    def test_y_tiene_mas_precedencia_que_o(self):
        regla = interpretar_regla("cargar si hora < 6 o excedente > 2 y bateria < 90")
        assert isinstance(regla.condicion, O)
        assert isinstance(regla.condicion.derecha, Y)

    def test_los_parentesis_cambian_la_precedencia(self):
        regla = interpretar_regla("cargar si (hora < 6 o excedente > 2) y bateria < 90")
        assert isinstance(regla.condicion, Y)
        assert isinstance(regla.condicion.izquierda, O)

    def test_no_se_aplica_al_factor_siguiente(self):
        regla = interpretar_regla("comprar si no bateria > 20 y precio < 500")
        assert isinstance(regla.condicion, Y)
        assert isinstance(regla.condicion.izquierda, No)

    def test_decimales_con_coma_signo_y_mayusculas(self):
        regla = interpretar_regla("Comprar SI excedente < -1,5")
        assert regla.condicion == comparar("excedente", "<", -1.5)

    def test_texto_reconstruye_la_regla(self):
        assert interpretar_regla("vender si precio>450 y bateria>60").texto() == "vender si (precio > 450 y bateria > 60)"

    @pytest.mark.parametrize("fuente", [
        "vender si precio >> 450",
        "regalar si precio > 450",
        "vender si temperatura > 30",
        "vender precio > 450",
        "vender si precio > 450 y",
        "vender si (precio > 450",
        "vender si precio > 450 bateria",
        "vender si precio # 450",
    ])
    def test_errores_de_sintaxis(self, fuente):
        with pytest.raises(ErrorSintaxis):
            interpretar_regla(fuente)


# ---------------------------------------------------------------------------
# 3. Reglas evaluadas sobre el contexto del hogar
# ---------------------------------------------------------------------------
class TestReglas:
    @pytest.mark.parametrize("fuente, esperado", [
        ("vender si precio > 450 y bateria > 60", True),
        ("cargar si excedente > 2 o hora < 6", True),
        ("comprar si no bateria > 20", False),
        ("esperar si (precio < 400 o consumo > 5) y no hora >= 18", False),
    ])
    def test_evaluar_reglas(self, fuente, esperado):
        assert interpretar_regla(fuente).evaluar(CONTEXTO) is esperado

    def test_la_misma_regla_con_otro_contexto(self):
        regla = interpretar_regla("vender si precio > 450 y bateria > 60")
        assert regla.evaluar({**CONTEXTO, "bateria": 40}) is False

    def test_todas_las_acciones_son_validas(self):
        for accion in ACCIONES:
            assert interpretar_regla(f"{accion} si hora >= 0").accion == accion
