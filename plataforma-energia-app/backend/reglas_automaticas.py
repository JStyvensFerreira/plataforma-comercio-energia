"""
Plataforma de Comercio de Energía — reglas automáticas del hogar en un
mini-lenguaje (patrón Interpreter). Consumido por plataforma.py
(agregar_regla_hogar, evaluar_reglas_hogar, coordinar_hogar).

Gramática:
    regla       := ACCION 'si' expresion
    expresion   := termino ('o' termino)*
    termino     := factor ('y' factor)*
    factor      := 'no' factor | '(' expresion ')' | comparacion
    comparacion := VARIABLE OPERADOR NUMERO

El Parser convierte el texto en un árbol de expresiones; cada nodo sabe
interpretarse sobre el contexto del hogar (precio, bateria, generacion,
consumo, excedente, hora).
"""

from __future__ import annotations

import re
from abc import ABC, abstractmethod
from dataclasses import dataclass

VARIABLES = {
    "precio": "precio promedio del mercado ($/kWh)",
    "bateria": "nivel de la batería del hogar (%)",
    "generacion": "última generación de los paneles (kWh)",
    "consumo": "último consumo de los medidores (kWh)",
    "excedente": "generación − consumo (kWh)",
    "hora": "hora actual (0-23)",
}
ACCIONES = ("vender", "comprar", "cargar", "esperar")
OPERADORES = {
    ">": lambda a, b: a > b,
    "<": lambda a, b: a < b,
    ">=": lambda a, b: a >= b,
    "<=": lambda a, b: a <= b,
    "=": lambda a, b: a == b,
}
LIMITE_REGLAS = 10


class ErrorSintaxis(ValueError):
    """El texto de la regla no respeta la gramática."""


# ---------------------------------------------------------------------------
# ABSTRACT EXPRESSION
# ---------------------------------------------------------------------------
class Expresion(ABC):
    @abstractmethod
    def interpretar(self, contexto: dict): ...

    @abstractmethod
    def texto(self) -> str: ...

    @abstractmethod
    def arbol(self) -> dict:
        """Representación del nodo para mostrar el árbol sintáctico en el frontend."""


# ---------------------------------------------------------------------------
# TERMINAL EXPRESSIONS
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Numero(Expresion):
    valor: float

    def interpretar(self, contexto):
        return self.valor

    def texto(self):
        return f"{self.valor:g}"

    def arbol(self):
        return {"nodo": "Numero", "valor": self.valor}


@dataclass(frozen=True)
class Variable(Expresion):
    nombre: str

    def interpretar(self, contexto):
        valor = contexto.get(self.nombre)
        if valor is None:
            raise KeyError(f"Sin dato para '{self.nombre}'")
        return valor

    def texto(self):
        return self.nombre

    def arbol(self):
        return {"nodo": "Variable", "nombre": self.nombre}


# ---------------------------------------------------------------------------
# NONTERMINAL EXPRESSIONS
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Comparacion(Expresion):
    izquierda: Expresion
    operador: str
    derecha: Expresion

    def interpretar(self, contexto):
        return OPERADORES[self.operador](self.izquierda.interpretar(contexto), self.derecha.interpretar(contexto))

    def texto(self):
        return f"{self.izquierda.texto()} {self.operador} {self.derecha.texto()}"

    def arbol(self):
        return {"nodo": "Comparacion", "operador": self.operador,
                "hijos": [self.izquierda.arbol(), self.derecha.arbol()]}


@dataclass(frozen=True)
class Y(Expresion):
    izquierda: Expresion
    derecha: Expresion

    def interpretar(self, contexto):
        return self.izquierda.interpretar(contexto) and self.derecha.interpretar(contexto)

    def texto(self):
        return f"({self.izquierda.texto()} y {self.derecha.texto()})"

    def arbol(self):
        return {"nodo": "Y", "hijos": [self.izquierda.arbol(), self.derecha.arbol()]}


@dataclass(frozen=True)
class O(Expresion):
    izquierda: Expresion
    derecha: Expresion

    def interpretar(self, contexto):
        return self.izquierda.interpretar(contexto) or self.derecha.interpretar(contexto)

    def texto(self):
        return f"({self.izquierda.texto()} o {self.derecha.texto()})"

    def arbol(self):
        return {"nodo": "O", "hijos": [self.izquierda.arbol(), self.derecha.arbol()]}


@dataclass(frozen=True)
class No(Expresion):
    operando: Expresion

    def interpretar(self, contexto):
        return not self.operando.interpretar(contexto)

    def texto(self):
        return f"no {self.operando.texto()}"

    def arbol(self):
        return {"nodo": "No", "hijos": [self.operando.arbol()]}


@dataclass(frozen=True)
class Regla:
    accion: str
    condicion: Expresion
    fuente: str

    def evaluar(self, contexto: dict) -> dict:
        """Nunca lanza: si falta un dato, la regla no se cumple y se explica por qué."""
        try:
            return {"cumple": bool(self.condicion.interpretar(contexto)), "motivo": ""}
        except KeyError as exc:
            return {"cumple": False, "motivo": exc.args[0]}

    def to_dict(self) -> dict:
        return {"fuente": self.fuente, "accion": self.accion, "interpretacion": f"{self.accion} si {self.condicion.texto()}",
                "arbol": self.condicion.arbol()}


# ---------------------------------------------------------------------------
# CLIENT — parser descendente recursivo
# ---------------------------------------------------------------------------
_TOKEN = re.compile(r"\s*(>=|<=|[<>=()]|-?\d+(?:[.,]\d+)?|[a-záéíóúñ_]+)", re.IGNORECASE)


class Parser:
    def __init__(self, texto: str) -> None:
        self._fuente = texto.strip()
        self._tokens = self._tokenizar(self._fuente)
        self._pos = 0

    @staticmethod
    def _tokenizar(texto: str) -> list[str]:
        tokens, pos = [], 0
        while pos < len(texto):
            m = _TOKEN.match(texto, pos)
            if not m:
                while texto[pos].isspace():
                    pos += 1
                raise ErrorSintaxis(f"Carácter inesperado en la posición {pos + 1}: '{texto[pos]}'")
            tokens.append(m.group(1).lower())
            pos = m.end()
        return tokens

    def _ver(self):
        return self._tokens[self._pos] if self._pos < len(self._tokens) else None

    def _tomar(self, esperado=None) -> str:
        token = self._ver()
        if token is None:
            raise ErrorSintaxis("La regla terminó antes de tiempo")
        if esperado is not None and token != esperado:
            raise ErrorSintaxis(f"Se esperaba '{esperado}' y llegó '{token}'")
        self._pos += 1
        return token

    def regla(self) -> Regla:
        if not self._tokens:
            raise ErrorSintaxis("La regla está vacía")
        accion = self._tomar()
        if accion not in ACCIONES:
            raise ErrorSintaxis(f"Acción desconocida '{accion}'. Válidas: {', '.join(ACCIONES)}")
        self._tomar("si")
        condicion = self._expresion()
        if self._ver() is not None:
            raise ErrorSintaxis(f"Sobra texto al final: '{self._ver()}'")
        return Regla(accion, condicion, self._fuente)

    def _expresion(self):
        nodo = self._termino()
        while self._ver() == "o":
            self._tomar()
            nodo = O(nodo, self._termino())
        return nodo

    def _termino(self):
        nodo = self._factor()
        while self._ver() == "y":
            self._tomar()
            nodo = Y(nodo, self._factor())
        return nodo

    def _factor(self):
        if self._ver() == "no":
            self._tomar()
            return No(self._factor())
        if self._ver() == "(":
            self._tomar()
            nodo = self._expresion()
            self._tomar(")")
            return nodo
        variable = self._tomar()
        if variable not in VARIABLES:
            raise ErrorSintaxis(f"Variable desconocida '{variable}'. Válidas: {', '.join(VARIABLES)}")
        operador = self._tomar()
        if operador not in OPERADORES:
            raise ErrorSintaxis(f"Operador desconocido '{operador}'. Válidos: {', '.join(OPERADORES)}")
        numero = self._tomar()
        try:
            valor = float(numero.replace(",", "."))
        except ValueError:
            raise ErrorSintaxis(f"Se esperaba un número y llegó '{numero}'") from None
        return Comparacion(Variable(variable), operador, Numero(valor))


def interpretar_regla(texto: str) -> Regla:
    return Parser(texto).regla()


def evaluar_reglas(reglas: list[Regla], contexto: dict) -> list[dict]:
    return [{**regla.to_dict(), **regla.evaluar(contexto)} for regla in reglas]
