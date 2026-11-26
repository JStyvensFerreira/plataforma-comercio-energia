"""
Patrón Interpreter — reglas automáticas del hogar escritas en un mini-lenguaje.

Problema: cada prosumidor quiere que su hogar actúe solo según condiciones
propias: «vender si precio > 450 y bateria > 60», «cargar si excedente > 2
o hora < 6», «comprar si no bateria > 20». Las combinaciones son infinitas,
así que no se pueden ofrecer como opciones fijas en un formulario, y
escribir un if por cada regla posible en el código de la plataforma es
inviable. Hace falta que el usuario escriba la regla y que la plataforma la
evalúe en cada intervalo con los datos reales de su hogar.

Solución (Interpreter):

    - Gramática (de menor a mayor precedencia):
          regla       := ACCION 'si' expresion
          expresion   := termino ('o' termino)*
          termino     := factor ('y' factor)*
          factor      := 'no' factor | '(' expresion ')' | comparacion
          comparacion := VARIABLE OPERADOR NUMERO      (NUMERO admite signo y decimales)
    - AbstractExpression `Expresion`: `interpretar(contexto) -> bool|float`.
    - TerminalExpressions `Numero` y `Variable`: valores que se leen del
      texto o del contexto.
    - NonterminalExpressions `Comparacion`, `Y`, `O` y `No`: una clase por
      regla de la gramática; interpretan a sus hijos y combinan el resultado.
    - Context: diccionario con las variables del hogar (precio, bateria,
      generacion, consumo, excedente, hora).
    - Client `Parser`: convierte el texto en el árbol sintáctico (AST);
      luego `Regla.evaluar(contexto)` solo recorre ese árbol.

Ejecutar este archivo directamente corre una demo por consola:
    python "Documentacion/Semana 12/interpreter.py"
"""

from __future__ import annotations

import re
from abc import ABC, abstractmethod
from dataclasses import dataclass

VARIABLES = ("precio", "bateria", "generacion", "consumo", "excedente", "hora")
ACCIONES = ("vender", "comprar", "cargar", "esperar")
OPERADORES = {
    ">": lambda a, b: a > b,
    "<": lambda a, b: a < b,
    ">=": lambda a, b: a >= b,
    "<=": lambda a, b: a <= b,
    "=": lambda a, b: a == b,
}


class ErrorSintaxis(ValueError):
    """El texto de la regla no respeta la gramática."""


# ===========================================================================
# ABSTRACT EXPRESSION
# ===========================================================================
class Expresion(ABC):
    @abstractmethod
    def interpretar(self, contexto: dict[str, float]): ...

    @abstractmethod
    def texto(self) -> str:
        """Vuelve a escribir la expresión (útil para mostrar el árbol)."""


# ===========================================================================
# TERMINAL EXPRESSIONS
# ===========================================================================
@dataclass(frozen=True)
class Numero(Expresion):
    valor: float

    def interpretar(self, contexto):
        return self.valor

    def texto(self):
        return f"{self.valor:g}"


@dataclass(frozen=True)
class Variable(Expresion):
    nombre: str

    def interpretar(self, contexto):
        if self.nombre not in contexto:
            raise KeyError(f"El contexto no tiene la variable '{self.nombre}'")
        return contexto[self.nombre]

    def texto(self):
        return self.nombre


# ===========================================================================
# NONTERMINAL EXPRESSIONS — una clase por regla de la gramática
# ===========================================================================
@dataclass(frozen=True)
class Comparacion(Expresion):
    izquierda: Expresion
    operador: str
    derecha: Expresion

    def interpretar(self, contexto):
        return OPERADORES[self.operador](self.izquierda.interpretar(contexto), self.derecha.interpretar(contexto))

    def texto(self):
        return f"{self.izquierda.texto()} {self.operador} {self.derecha.texto()}"


@dataclass(frozen=True)
class Y(Expresion):
    izquierda: Expresion
    derecha: Expresion

    def interpretar(self, contexto):
        return self.izquierda.interpretar(contexto) and self.derecha.interpretar(contexto)

    def texto(self):
        return f"({self.izquierda.texto()} y {self.derecha.texto()})"


@dataclass(frozen=True)
class O(Expresion):
    izquierda: Expresion
    derecha: Expresion

    def interpretar(self, contexto):
        return self.izquierda.interpretar(contexto) or self.derecha.interpretar(contexto)

    def texto(self):
        return f"({self.izquierda.texto()} o {self.derecha.texto()})"


@dataclass(frozen=True)
class No(Expresion):
    operando: Expresion

    def interpretar(self, contexto):
        return not self.operando.interpretar(contexto)

    def texto(self):
        return f"no {self.operando.texto()}"


@dataclass(frozen=True)
class Regla:
    accion: str
    condicion: Expresion
    fuente: str = ""

    def evaluar(self, contexto: dict[str, float]) -> bool:
        return bool(self.condicion.interpretar(contexto))

    def texto(self) -> str:
        return f"{self.accion} si {self.condicion.texto()}"


# ===========================================================================
# CLIENT — el parser arma el árbol sintáctico a partir del texto
# ===========================================================================
_TOKEN = re.compile(r"\s*(>=|<=|[<>=()]|-?\d+(?:[.,]\d+)?|[a-záéíóúñ_]+)", re.IGNORECASE)


class Parser:
    def __init__(self, texto: str) -> None:
        self._fuente = texto
        self._tokens = self._tokenizar(texto)
        self._pos = 0

    @staticmethod
    def _tokenizar(texto: str) -> list[str]:
        tokens, pos = [], 0
        texto = texto.strip()
        while pos < len(texto):
            m = _TOKEN.match(texto, pos)
            if not m:
                while texto[pos].isspace():
                    pos += 1
                raise ErrorSintaxis(f"Carácter inesperado en la posición {pos + 1}: '{texto[pos]}'")
            tokens.append(m.group(1).lower())
            pos = m.end()
        return tokens

    def _ver(self) -> str | None:
        return self._tokens[self._pos] if self._pos < len(self._tokens) else None

    def _tomar(self, esperado: str | None = None) -> str:
        token = self._ver()
        if token is None:
            raise ErrorSintaxis("La regla terminó antes de tiempo")
        if esperado is not None and token != esperado:
            raise ErrorSintaxis(f"Se esperaba '{esperado}' y llegó '{token}'")
        self._pos += 1
        return token

    def regla(self) -> Regla:
        accion = self._tomar()
        if accion not in ACCIONES:
            raise ErrorSintaxis(f"Acción desconocida '{accion}'. Válidas: {', '.join(ACCIONES)}")
        self._tomar("si")
        condicion = self.expresion()
        if self._ver() is not None:
            raise ErrorSintaxis(f"Sobra texto al final: '{self._ver()}'")
        return Regla(accion, condicion, self._fuente.strip())

    def expresion(self) -> Expresion:
        nodo = self._termino()
        while self._ver() == "o":
            self._tomar()
            nodo = O(nodo, self._termino())
        return nodo

    def _termino(self) -> Expresion:
        nodo = self._factor()
        while self._ver() == "y":
            self._tomar()
            nodo = Y(nodo, self._factor())
        return nodo

    def _factor(self) -> Expresion:
        if self._ver() == "no":
            self._tomar()
            return No(self._factor())
        if self._ver() == "(":
            self._tomar()
            nodo = self.expresion()
            self._tomar(")")
            return nodo
        return self._comparacion()

    def _comparacion(self) -> Expresion:
        variable = self._tomar()
        if variable not in VARIABLES:
            raise ErrorSintaxis(f"Variable desconocida '{variable}'. Válidas: {', '.join(VARIABLES)}")
        operador = self._tomar()
        if operador not in OPERADORES:
            raise ErrorSintaxis(f"Operador desconocido '{operador}'")
        numero = self._tomar()
        try:
            valor = float(numero.replace(",", "."))
        except ValueError:
            raise ErrorSintaxis(f"Se esperaba un número y llegó '{numero}'") from None
        return Comparacion(Variable(variable), operador, Numero(valor))


def interpretar_regla(texto: str) -> Regla:
    return Parser(texto).regla()


if __name__ == "__main__":
    contexto = {"precio": 470, "bateria": 75, "generacion": 6, "consumo": 2, "excedente": 4, "hora": 14}
    print(f"Contexto del hogar: {contexto}\n")
    for fuente in (
        "vender si precio > 450 y bateria > 60",
        "cargar si excedente > 2 o hora < 6",
        "comprar si no bateria > 20",
        "esperar si (precio < 400 o consumo > 5) y no hora >= 18",
        "vender si precio >> 450",
    ):
        try:
            regla = interpretar_regla(fuente)
            print(f"{'SE CUMPLE ' if regla.evaluar(contexto) else 'no aplica '} {fuente}")
            print(f"           árbol: {regla.texto()}")
        except ErrorSintaxis as exc:
            print(f"ERROR      {fuente}  -> {exc}")
