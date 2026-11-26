# Patrón Chain of Responsibility — Plataforma de Comercio de Energía

Implementación del patrón **Chain of Responsibility** sobre la **validación
de una orden antes de publicarla**: la orden recorre una cadena de
validadores (usuario registrado → datos básicos → precio razonable → límite
de órdenes abiertas). Cada eslabón revisa una sola cosa; el primero que no
se cumple rechaza la orden y la cadena se detiene.

- Código del patrón (con demo y docstring explicativo): [`chain_of_responsibility.py`](chain_of_responsibility.py)
- Pruebas del patrón: [`test_chain_of_responsibility.py`](test_chain_of_responsibility.py)
- Documento de casos de prueba: [`Documentacion/README.md`](../README.md#casos-de-prueba--chain-of-responsibility)
- Uso real en la aplicación: [`plataforma-energia-app/backend/validacion_ordenes.py`](../../plataforma-energia-app/backend/validacion_ordenes.py) — usado por `cadena_validacion`, `validar_orden`, `publicar_venta` y `publicar_compra` en [`plataforma.py`](../../plataforma-energia-app/backend/plataforma.py), expuesto en [`main.py`](../../plataforma-energia-app/backend/main.py) (`GET /ordenes/validacion`, `POST /ordenes/validar`, y los `POST /ordenes/venta|compra` responden 400 con el eslabón que rechazó)

## Por qué este patrón aquí

Hasta ahora `publicar_venta` y `publicar_compra` aceptaban cualquier cosa:
cantidades negativas, precios absurdos o cientos de órdenes del mismo
usuario. Las revisiones necesarias son varias y cada una tiene su propia
lógica y sus propios datos (los usuarios, el precio promedio del mercado,
las órdenes abiertas). Escribirlas como un bloque de `if` dentro del método
que publica lo haría crecer con cada regla nueva, escondería el orden de las
revisiones y obligaría a tocar el código de publicación para agregar o
reordenar una.

## Cómo funciona

- **Handler `ValidadorOrden`:** `validar(solicitud)` revisa (`_revisar`) y, si
  pasa, delega en el siguiente eslabón; `enlazar(siguiente)` devuelve el
  siguiente para armar la cadena en una sola línea.
- **Concrete Handlers:**

| Eslabón | Revisa | Rechaza si |
|---|---|---|
| `UsuarioRegistrado` | que el usuario exista | no está registrado |
| `DatosBasicos` | tipo, cantidad y precio | tipo inválido o cantidad/precio ≤ 0 |
| `PrecioRazonable` | precio frente al promedio del mercado | se aleja más de 3 veces (sin historial no limita) |
| `LimiteOrdenesAbiertas` | órdenes abiertas del usuario | ya tiene el máximo (5 en el ejemplo, 20 en la app) |

- **Client:** el mercado (en la app, `PlataformaEnergia.publicar_venta` /
  `publicar_compra`) solo conoce el primer eslabón. Como todas las
  publicaciones pasan por ahí, la validación también protege a la central de
  energía (Mediator) y a las operaciones programadas (Command): un rechazo
  llega a la cola del Command como operación fallida.
- **Uso real:** `GET /ordenes/validacion` lista los eslabones; `POST
  /ordenes/validar` pasa una orden por la cadena **sin publicarla** y dice
  quién la aprobó o cuál la rechazó. En el frontend: pestaña «Mercado»,
  tarjeta «Validación previa de órdenes».

```python
cadena = UsuarioRegistrado(usuarios)
cadena.enlazar(DatosBasicos()).enlazar(PrecioRazonable(450)).enlazar(LimiteOrdenesAbiertas(abiertas))
cadena.validar(SolicitudOrden("ana", "venta", 5, 440))   # pasa por los 4
cadena.validar(SolicitudOrden("ana", "venta", -1, 440))  # OrdenRechazada en datos_basicos
```

## Qué le aporta a la plataforma

- **Responsabilidad única:** cada revisión es una clase pequeña que se
  prueba por separado.
- **Abierto/cerrado:** una revisión nueva (por ejemplo, saldo suficiente o
  horario de mercado) es un eslabón más; el código que publica no cambia.
- **Orden explícito:** la cadena se arma en un solo lugar y se ve de un
  vistazo; las revisiones baratas van primero.
- **Mensajes precisos:** el rechazo dice qué eslabón falló y por qué.
- **Desventaja:** si la cadena queda mal armada (un eslabón suelto), una
  revisión puede no ejecutarse sin que nadie lo note; por eso hay pruebas
  que verifican el orden completo de los eslabones.

## Diagrama

```
   Client (Mercado / PlataformaEnergia.publicar_*)
      │ validar(solicitud)
      ▼
   UsuarioRegistrado ──▶ DatosBasicos ──▶ PrecioRazonable ──▶ LimiteOrdenesAbiertas ──▶ (fin: publicar)
        │ ✘                  │ ✘                │ ✘                    │ ✘
        └────────────────────┴──────────────────┴──────────────────────┴──▶ OrdenRechazada(eslabón, motivo)

   «abstract» ValidadorOrden
   - _siguiente : ValidadorOrden
   + enlazar(siguiente) → siguiente
   + validar(solicitud)          # _revisar(); si pasa → _siguiente.validar()
   # _revisar(solicitud)         # cada eslabón concreto lo redefine
```

## Validación del patrón

```bash
# desde la raíz del repositorio
python -m pytest "Documentacion/Semana 12/test_chain_of_responsibility.py" -v   # 23 casos
python "Documentacion/Semana 12/chain_of_responsibility.py"                     # demo por consola
```
