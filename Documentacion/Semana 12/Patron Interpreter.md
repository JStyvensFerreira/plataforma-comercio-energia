# Patrón Interpreter — Plataforma de Comercio de Energía

Implementación del patrón **Interpreter** sobre las **reglas automáticas
del hogar**: el usuario escribe reglas en un mini-lenguaje
(`vender si precio > 0.18 y bateria > 60`), la plataforma las convierte en
un árbol sintáctico y las evalúa con los datos reales de su hogar.

- Código del patrón (con demo y docstring explicativo): [`interpreter.py`](interpreter.py)
- Pruebas del patrón: [`test_interpreter.py`](test_interpreter.py)
- Documento de casos de prueba: [`Documentacion/README.md`](../README.md#casos-de-prueba--interpreter)
- Uso real en la aplicación: [`plataforma-energia-app/backend/reglas_automaticas.py`](../../plataforma-energia-app/backend/reglas_automaticas.py) — usado por `agregar_regla_hogar`, `eliminar_regla_hogar`, `evaluar_reglas_hogar` y `coordinar_hogar` en [`plataforma.py`](../../plataforma-energia-app/backend/plataforma.py), expuesto en [`main.py`](../../plataforma-energia-app/backend/main.py) (`GET`/`POST /hogar/reglas`, `DELETE /hogar/reglas/{n}`, `GET /hogar/reglas/evaluar`)

## Por qué este patrón aquí

Cada prosumidor quiere que su hogar actúe según condiciones propias:
vender cuando el precio sube y la batería está llena, cargar de madrugada,
comprar si la batería baja de cierto nivel. Las combinaciones son
infinitas, así que no caben en un formulario con opciones fijas, y escribir
un `if` por cada regla posible en el código es inviable. La salida es un
lenguaje pequeño, con una gramática clara, que el usuario escribe y la
plataforma interpreta.

## Cómo funciona

- **Gramática** (de menor a mayor precedencia):

```
regla       := ACCION 'si' expresion            ACCION ∈ vender, comprar, cargar, esperar
expresion   := termino ('o' termino)*
termino     := factor ('y' factor)*
factor      := 'no' factor | '(' expresion ')' | comparacion
comparacion := VARIABLE OPERADOR NUMERO          VARIABLE ∈ precio, bateria, generacion,
                                                            consumo, excedente, hora
                                                 OPERADOR ∈ >  <  >=  <=  =
```

- **AbstractExpression `Expresion`:** `interpretar(contexto)` y `texto()`.
- **TerminalExpressions:** `Numero` (valor literal) y `Variable` (lee el
  contexto).
- **NonterminalExpressions:** `Comparacion`, `Y`, `O` y `No`; una clase por
  regla de la gramática, que interpreta a sus hijos y combina el resultado.
- **Context:** diccionario con las variables del hogar. En la app:
  precio promedio del mercado (Observer), nivel de la batería (Mediator),
  última generación y consumo de los dispositivos IoT, excedente y hora.
- **Client `Parser`:** parser descendente recursivo que convierte el texto
  en el árbol (una sola vez, al guardar la regla); después `Regla.evaluar`
  solo recorre ese árbol. Un texto que no respeta la gramática lanza
  `ErrorSintaxis` con un mensaje claro.
- **Uso real:** cada usuario guarda hasta 10 reglas (400 si hay error de
  sintaxis). `GET /hogar/reglas/evaluar` las interpreta con los datos
  actuales; si falta un dato (por ejemplo, no hay batería), la regla no se
  cumple y se explica por qué. La central de energía (Mediator) devuelve en
  cada intervalo qué reglas se cumplen. En el frontend: pestaña «Mi hogar»,
  tarjeta «Reglas automáticas».

```python
regla = interpretar_regla("vender si precio > 450 y bateria > 60")
regla.condicion   # Y(Comparacion(precio > 450), Comparacion(bateria > 60))
regla.evaluar({"precio": 470, "bateria": 75, ...})   # True
```

## Qué le aporta a la plataforma

- **Flexibilidad para el usuario:** cualquier combinación de condiciones sin
  cambiar el código.
- **Gramática = clases:** cada regla gramatical es una clase pequeña; agregar
  un operador o un conector nuevo es agregar una clase.
- **Se interpreta una vez:** el árbol se arma al guardar la regla y luego se
  evalúa muchas veces con contextos distintos.
- **Errores claros:** el parser dice qué esperaba y qué encontró.
- **Desventaja:** el patrón escala mal con gramáticas grandes (una clase por
  regla); si el lenguaje creciera mucho convendría un generador de parsers.

## Diagrama

```
                    «abstract» Expresion
                    + interpretar(contexto)
                    + texto()
                           ▲
       ┌─────────┬─────────┼──────────┬──────┬──────┐
     Numero   Variable  Comparacion   Y      O      No
     (terminal)         izq op der   izq der izq der operando
                           │ contiene Expresion (árbol)

   Parser (Client) ── "vender si precio > 450 y bateria > 60" ──▶ Regla(accion, condicion)
                                                                    + evaluar(contexto)

   Árbol:            Y
                   /   \
       Comparacion(>)   Comparacion(>)
        /      \          /       \
   Variable  Numero   Variable   Numero
   (precio)  (450)    (bateria)  (60)
```

## Validación del patrón

```bash
# desde la raíz del repositorio
python -m pytest "Documentacion/Semana 12/test_interpreter.py" -v   # 30 casos
python "Documentacion/Semana 12/interpreter.py"                     # demo por consola
```
