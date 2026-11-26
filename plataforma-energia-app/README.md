# Voltia — Plataforma de Comercio de Energía (Backend + Frontend)

Implementación full-stack del proyecto #16. Usa varios patrones de diseño de forma
real:

- **Singleton** (`plataforma.py`) — estado único compartido por todas las peticiones.
- **Abstract Factory** (`notificaciones.py`) — un canal de notificación (email /
  SMS / push) es una fábrica que crea la familia completa de avisos de ese canal.
- **Builder** (`reportes.py`) — el reporte energético se construye paso a paso, y
  el mismo proceso produce distintas representaciones (dict, objeto, texto).
- **Composite** (`jerarquia.py`) — árbol Comunidad → Hogar → Dispositivo; cada
  nivel calcula producción, consumo y balance con la misma operación recursiva.
- **Decorator** (`precios.py`) — el precio final de una transacción es el costo
  base envuelto por capas de ajuste (descuentos, recargos, cargo fijo, comisión).
- **Observer** (`eventos_mercado.py`) — el mercado avisa a sus observadores
  (estadísticas del mercado, alertas de precio de cada usuario) cada vez que se
  publica, ejecuta o cancela una orden.
- **State** (`estados_orden.py`) — cada orden delega `ejecutar`/`cancelar` en su
  estado (abierta → parcial → completada, o cancelada).
- **Visitor** (`analisis_comunidad.py`) — análisis sobre el árbol del Composite
  (huella de carbono, diagnóstico, exportar CSV) sin agregarle métodos.
- **Chain of Responsibility** (`validacion_ordenes.py`) — antes de publicarse,
  cada orden recorre una cadena de validadores (usuario, datos, precio
  razonable, límite de órdenes abiertas); el primero que no se cumple la rechaza.
- **Interpreter** (`reglas_automaticas.py`) — el usuario escribe reglas del hogar
  en un mini-lenguaje (`vender si precio > 0.18 y bateria > 60`) que se
  interpretan con los datos reales.
- **Iterator** (`recorrido_ordenes.py`) — el libro de órdenes entrega iteradores
  (por llegada, prioridad precio-tiempo, filtrado por usuario) sin exponer sus
  listas; la subasta recorre el de prioridad.
- **Mediator** (`coordinacion_hogar.py`) — la central de energía del hogar
  coordina panel solar, medidor, batería y mercado, que no se conocen entre sí.
- **Memento** (`configuracion_hogar.py`) — la configuración del hogar guarda
  instantáneas inmutables para deshacer y rehacer cambios.
- **Strategy** (`estrategias_precio.py`) — la regla de precio de cierre de la
  subasta (vendedor, comprador o punto medio) es una estrategia intercambiable
  en caliente.
- **Template Method** (`liquidaciones.py`) — la liquidación del periodo sigue el
  mismo algoritmo para comprador y vendedor; cada rol completa sus pasos.
- **Command** (`operaciones_mercado.py`) — publicar venta, publicar compra y
  cancelar orden son comandos que se programan, se ejecutan en lote y se deshacen.

## Estructura

```
plataforma-energia-app/
├── backend/
│   ├── plataforma.py       # Lógica de dominio (Singleton PlataformaEnergia)
│   ├── notificaciones.py    # Canales de notificación (Abstract Factory)
│   ├── reportes.py          # Construcción del reporte energético (Builder)
│   ├── jerarquia.py         # Árbol energético de la comunidad (Composite)
│   ├── precios.py           # Ajustes al precio de una transacción (Decorator)
│   ├── eventos_mercado.py   # Eventos del mercado y alertas de precio (Observer)
│   ├── estados_orden.py     # Ciclo de vida de una orden (State)
│   ├── analisis_comunidad.py # Análisis sobre el árbol energético (Visitor)
│   ├── validacion_ordenes.py # Validación previa de órdenes (Chain of Responsibility)
│   ├── reglas_automaticas.py # Reglas del hogar en un mini-lenguaje (Interpreter)
│   ├── recorrido_ordenes.py # Recorridos del libro de órdenes (Iterator)
│   ├── coordinacion_hogar.py # Central de energía del hogar (Mediator)
│   ├── configuracion_hogar.py # Reglas del hogar con deshacer/rehacer (Memento)
│   ├── estrategias_precio.py # Regla de precio de cierre de la subasta (Strategy)
│   ├── liquidaciones.py     # Liquidación del periodo por rol (Template Method)
│   ├── operaciones_mercado.py # Operaciones programadas y reversibles (Command)
│   ├── persistencia.py      # Base de datos SQLite: guarda y recupera los registros
│   ├── datos_demo.py        # Escenario de demostración (ana, luis, marta)
│   ├── main.py              # API FastAPI que expone los patrones
│   └── requirements.txt
├── frontend/
│   └── index.html           # Dashboard en Vue 3 (sin build, vía CDN)
└── tests/
    ├── conftest.py          # arranca/reinicia la API sobre una BD temporal
    └── test_funcionales.py  # pruebas de punta a punta por HTTP
```

## Base de datos (SQLite)

Los registros ya no se pierden al cerrar el servidor. `persistencia.py` guarda
el estado de la plataforma en `backend/voltia.db` (junto al `.exe` si se usa el
ejecutable) después de cada petición que modifica datos, y lo recupera al
arrancar. SQLite viene incluido con Python: no hay que instalar nada.

| Tabla | Qué guarda |
|---|---|
| `usuarios` | id, nombre, hash bcrypt de la contraseña, canal de aviso, contacto y pasarela de pago |
| `dispositivos`, `lecturas_iot` | dispositivos IoT con sus umbrales y todas sus lecturas |
| `ordenes` | cada orden con su cantidad inicial y pendiente, precio, estado e historial de estados (State) |
| `transacciones` | compraventas cerradas: partes, kWh, precio, subtotal, total con ajustes (Decorator) y estrategia (Strategy) |
| `notificaciones`, `pagos` | avisos enviados por cada canal (Abstract Factory) y cobros por pasarela (Adapter) |
| `hogares`, `reglas_hogar` | reglas del hogar (Memento), batería (Mediator) y reglas automáticas (Interpreter) |
| `alertas_precio`, `ajustes` | alertas de precio (Observer) y la estrategia de precio activa |

- `GET /bd/resumen` (registros por tabla), `GET /bd/tablas/{tabla}` (últimos
  registros; nunca devuelve contraseñas), `POST /bd/demo` (carga el escenario de
  demostración) y `POST /bd/vaciar` (borra todo para empezar de cero).
- En el frontend: botón «Cargar datos de demostración» en la pantalla de inicio
  de sesión (usuarios `ana`, `luis`, `marta`, contraseña `demo1234`) y tarjeta
  «Base de datos» en la pestaña Historial, donde se ve el contenido de cada tabla.
- El archivo `voltia.db` se puede abrir con cualquier visor de SQLite (por
  ejemplo, DB Browser for SQLite) para mostrar los registros.
- No se guardan: el historial de deshacer/rehacer (Memento), la cola de
  operaciones programadas (Command) ni la caché del reporte protegido (Proxy).
- `VOLTIA_DB=ruta.db` cambia el archivo; `VOLTIA_SIN_BD=1` desactiva la base.

## Pruebas funcionales

Además de las pruebas de cada patrón (`Documentacion/`), la app tiene pruebas de
punta a punta que usan la API igual que el frontend y simulan reinicios del
servidor para comprobar que los registros persisten:

```bash
# desde la raíz del repositorio
python -m pytest plataforma-energia-app/tests -v   # 18 casos
```

## 0. Ejecutable sin instalar nada (Windows)

En [`Ejecutables/`](../Ejecutables/) está `Voltia-windows.exe`: al abrirlo levanta
la API y abre el dashboard en el navegador (`http://127.0.0.1:8000/app/`), sin
Python ni dependencias. Se genera con `python plataforma-energia-app/ejecutable/construir.py`
(ver [`Ejecutables/README.md`](../Ejecutables/README.md)).

## 1. Levantar el backend (FastAPI)

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

Verifica que quedó activo entrando a: http://localhost:8000
(deberías ver `{"mensaje": "API de la Plataforma de Comercio de Energía activa"}`)

Documentación interactiva automática (Swagger): http://localhost:8000/docs

## 2. Abrir el frontend (Vue)

No necesita build ni `npm install`: es un solo archivo HTML que carga Vue 3
desde un CDN. Simplemente:

- Haz doble clic en `frontend/index.html`, o
- Sírvelo con un servidor simple: `python -m http.server 5500` dentro de `frontend/`

Al abrirlo, confirma que el campo de la API (arriba a la derecha) diga
`http://localhost:8000` y que el punto de estado esté en verde.

## 3. Flujo de prueba sugerido

1. **Login** → regístrate como `u1` / Ana eligiendo canal **push**, luego cierra sesión y regístrate como `u2` / Luis con canal **sms**
2. **Mercado** → con la sesión de Ana publica una venta (10 kWh a $0.15); cambia de sesión a Luis y publica una compra (6 kWh a $0.18)
3. Haz clic en **"Ejecutar subasta"** → se genera una transacción
4. **Notificaciones** → cada usuario ve el aviso de la operación **con el formato de su canal** (Ana un push con payload, Luis un SMS ≤ 160). Cambia tu canal y genera un reporte para verlo.
5. **IoT & Predicción** → conecta un panel solar, simula lecturas; si alguna cae fuera del rango normal del dispositivo, llega una **alerta IoT** por tu canal.
6. **Historial** → revisa las transacciones cerradas: cada una muestra el subtotal, las capas de ajuste aplicadas (Decorator) y el total cobrado
7. **Comunidad** → mira el árbol Comunidad → Hogar → Dispositivo con la producción, el consumo y el balance de cada nivel (Composite)
8. **Mercado → Cotizador** → marca ajustes en distinto orden y compara el total (Decorator)
9. **Mercado → Alerta de precio** → con Luis suscríbete con máximo $0.16; con Ana publica una venta a $0.15: a Luis le llega «Alerta de precio» en Notificaciones (Observer). Las estadísticas del mercado se actualizan solas.
10. **Mercado → Libro de órdenes** → cada orden muestra su estado; tras una subasta parcial queda `parcial`, y «Cancelar» la pasa a `cancelada` (un segundo intento responde 409). La tabla «Órdenes cerradas» muestra las transiciones (State)
11. **Comunidad → Análisis** → elige huella de carbono, diagnóstico o exportar CSV (Visitor)
12. **Mercado → Libro de órdenes → Recorrido** → cambia entre «Por llegada» y «Prioridad de subasta», y marca «Solo mis órdenes» (Iterator)
13. **IoT** → conecta un dispositivo `bateria`; luego **Mi hogar → Central de energía** → coordina un intervalo con generación 9 y consumo 2: la batería se carga y lo que no cabe se publica como venta en el libro (Mediator)
14. **Mi hogar → Reglas del hogar** → cambia el precio de venta o desactiva «Vender excedente», guarda, y usa Deshacer/Rehacer; la próxima coordinación usa la versión vigente (Memento)
15. **Mercado → Libro de órdenes → Precio de cierre** → elige «Punto medio», publica una venta a $0.14 y una compra a $0.20 y ejecuta la subasta: cierra a $0.17 y la transacción guarda la estrategia usada (Strategy)
16. **Operaciones → Liquidación del periodo** → cambia entre Comprador y Vendedor: el mismo algoritmo da el total a pagar (con contribución del 2 %) o a recibir (descontando comisión 3 % y retención 1 %) (Template Method)
17. **Operaciones → Operaciones programadas** → agrega a la cola una venta, una compra y la cancelación de una orden tuya; «Ejecutar pendientes» las aplica en orden y «Deshacer última» revierte de la más reciente hacia atrás (Command)
18. **Mercado → Validación previa de órdenes** → pon una cantidad negativa o, tras alguna subasta, un precio 10 veces mayor al promedio y pulsa «Validar … sin publicar»: se marca en rojo el eslabón que la rechaza; al publicar, el error dice qué eslabón falló (Chain of Responsibility)
19. **Mi hogar → Reglas automáticas** → agrega `vender si precio > 0.1 y bateria > 40` y `cargar si excedente > 2 o hora < 6`, pulsa «Evaluar ahora» y luego coordina un intervalo: la central muestra qué reglas se cumplen. Prueba una regla mal escrita (`vender si precio >> 1`) para ver el error de sintaxis (Interpreter)

## Por qué el Abstract Factory aquí

La plataforma avisa en tres momentos distintos —cierre de subasta, alerta de una
lectura IoT fuera de rango y reporte periódico— y cada usuario elige su canal
(`canal_notificacion`). En `plataforma.py`, `_servicio_notificaciones(usuario_id)`
llama a `crear_servicio(canal)` (en `notificaciones.py`): esa **fábrica abstracta**
construye la familia completa de notificadores de ese canal, todos coherentes
entre sí (el SMS nunca lleva asunto ni pasa de 160 caracteres; el push siempre
lleva `payload`). El resto del código no conoce ninguna clase concreta de
notificador, y añadir WhatsApp o Telegram sería solo una fábrica más.

Endpoints que lo exponen: `GET /notificaciones`, `GET /notificaciones/canales`,
`PUT /usuarios/me/canal`, `POST /reportes/generar`.

## Por qué el Builder aquí

El reporte energético (`POST /reportes/generar`) es un objeto con varias partes
opcionales —balance, desglose por dispositivo, historial de operaciones,
predicción— y que se necesita en varias representaciones. En `plataforma.py`,
`_recolectar_datos_reporte(usuario_id)` arma un `DatosReporte` con la materia
prima, y `DirectorReportes` (en `reportes.py`) lo construye **paso a paso** con
el builder del formato pedido:

- `formato=resumen` → `dict` plano; es justo el que consume el
  `FormateadorReporte` del Abstract Factory, así que el aviso sigue saliendo por
  el canal del usuario sin código de adaptación.
- `formato=detallado` → objeto con secciones tipadas (lo que muestra el panel).
- `formato=texto` → cadena lista para un correo o un `.txt`.

Agregar un formato (Markdown, PDF) es un builder concreto más, sin tocar el
Director ni los demás. Endpoints: `POST /reportes/generar?formato=…`,
`GET /reportes/formatos`.

## Por qué el Composite aquí

La energía de la plataforma es naturalmente jerárquica: la comunidad tiene
hogares (uno por usuario) y cada hogar tiene sus dispositivos IoT. En
`plataforma.py`, `arbol_energetico()` arma ese árbol con `GrupoEnergetico`
(composite) y `DispositivoHoja` (hoja) desde el estado del Singleton. Producción,
consumo y balance se piden igual a un panel solar que a la comunidad entera: cada
grupo delega en sus hijos. Agregar un nivel nuevo (edificio, barrio) es solo
anidar otro grupo, sin escribir código de suma por nivel.

Endpoint: `GET /comunidad/arbol` (pestaña **Comunidad**).

## Por qué el Decorator aquí

Al cerrar una transacción, el total que se cobra no es solo `cantidad x precio`:
se le aplican capas según el contexto. `_ajustes_para()` decide cuáles y en qué
orden (descuento renovable si el vendedor tiene panel solar, descuento si el
comprador es frecuente, recargo en hora pico 18:00–21:00, cargo por uso de red y
comisión), y `_calcular_costo()` envuelve el `CostoBase` con esos decoradores.
La transacción guarda `subtotal`, `ajustes` y `total`, y ese `total` es el que
cobra la pasarela (Adapter). Con 5 decoradores se cubren las 32 combinaciones
sin una clase por combinación.

Endpoints: `GET /precios/ajustes`, `POST /precios/cotizar` (Cotizador en la
pestaña **Mercado**).

## Por qué el Observer aquí

Cuando aparece una oferta de venta barata, un comprador quiere enterarse sin
refrescar el libro de órdenes, y las estadísticas del mercado deben actualizarse
con cada transacción. `PlataformaEnergia` tiene un `MercadoEventos` (Subject):
`publicar_venta`, `publicar_compra`, `ejecutar_subasta` y `cancelar_orden` solo
llaman `mercado.notificar(...)`, sin saber quién escucha. `EstadisticasMercado`
está suscrito desde el arranque, y cada usuario suscribe su propia `AlertaPrecio`,
que deja el aviso en su bandeja por su canal (Abstract Factory).

Endpoints: `GET/POST/DELETE /mercado/alertas`, `GET /mercado/estadisticas`.

## Por qué el State aquí

Una orden no se comporta igual durante toda su vida: abierta o parcial se puede
ejecutar o cancelar; completada o cancelada ya no. La clase `Orden` delega
`ejecutar`, `cancelar` y `puede_negociar` en su estado (`estados_orden.py`), y es
el estado el que decide la transición. La subasta ya no resta cantidades a mano:
llama `orden.ejecutar(cantidad)`.

Endpoints: `POST /ordenes/{id}/cancelar` (403 si no es tuya, 409 si su estado no
lo permite), `GET /ordenes/historial`.

## Por qué el Visitor aquí

Sobre el árbol del Composite aparecen análisis nuevos (CO₂ evitado por hogar,
hogares en déficit, exportar a CSV). En vez de agregarle un método por análisis a
`DispositivoHoja` y `GrupoEnergetico`, cada nodo implementa `aceptar(visitante)` y
cada análisis es un visitante en `analisis_comunidad.py`.

Endpoints: `GET /comunidad/analisis`, `GET /comunidad/analisis/{analisis}`.

## Por qué el Iterator aquí

La subasta reordenaba en sitio (`sort`) las mismas listas que leían la API y el
frontend. Ahora `LibroOrdenes` (`recorrido_ordenes.py`) envuelve esas listas y
entrega iteradores: `IteradorLlegada`, `IteradorPrioridad` (montículo
precio-tiempo, el que usa la subasta, que además se detiene apenas los precios
dejan de cruzarse) e `IteradorFiltrado` (por usuario o solo negociables).

Endpoint: `GET /ordenes?recorrido=llegada|prioridad&usuario=<id>`.

## Por qué el Mediator aquí

Para vender excedentes hay que coordinar lo que produce el panel, lo que consume
la casa, lo que cabe en la batería y el precio del mercado. En vez de que cada
componente llame a los demás, todos avisan a `CentralEnergiaHogar`
(`coordinacion_hogar.py`), que carga/descarga la batería (10 kWh por cada
dispositivo `bateria` del usuario, sin romper la reserva mínima) y publica la
venta o la compra con las mismas funciones del mercado (así la orden tiene estado
y dispara eventos). Sin kWh en la petición usa la última lectura de los paneles y
medidores del usuario.

Endpoint: `POST /hogar/coordinar`.

## Por qué el Memento aquí

Las reglas que usa la central (reserva mínima, precio de venta, precio máximo de
compra, vender o no) deciden dinero real, así que cada cambio debe poder
deshacerse. `ConfiguracionHogar` crea mementos inmutables de sí misma y
`HistorialConfiguracion` los guarda en pilas de deshacer/rehacer (máximo 10
versiones) sin abrirlos (`configuracion_hogar.py`).

Endpoints: `GET/PUT /hogar/configuracion` (400 si el cambio es inválido o vacío),
`POST /hogar/configuracion/deshacer` y `POST /hogar/configuracion/rehacer` (409 si
no hay versión).

## Por qué el Chain of Responsibility aquí

`publicar_venta` y `publicar_compra` aceptaban cualquier cosa (cantidades
negativas, precios absurdos, cientos de órdenes del mismo usuario). Ahora toda
orden recorre la cadena `usuario_registrado → datos_basicos → precio_razonable →
limite_ordenes_abiertas` (`validacion_ordenes.py`); cada eslabón revisa una sola
cosa y el primero que no se cumple lanza `OrdenRechazada`. Como todas las
publicaciones pasan por ahí, también protege a la central del hogar (Mediator) y a
las operaciones programadas (Command).

Endpoints: `GET /ordenes/validacion` (eslabones), `POST /ordenes/validar` (prueba
sin publicar) y `POST /ordenes/venta|compra` (400 con el eslabón que rechazó).

## Por qué el Interpreter aquí

Las condiciones con las que cada usuario quiere que actúe su hogar son
infinitas. En vez de opciones fijas, el usuario escribe reglas con una gramática
pequeña (`acción si condición`, con `y`, `o`, `no`, paréntesis y las variables
`precio`, `bateria`, `generacion`, `consumo`, `excedente`, `hora`). El parser arma
el árbol sintáctico una vez y cada nodo (`Comparacion`, `Y`, `O`, `No`, `Variable`,
`Numero`) se interpreta sobre el contexto real del hogar (`reglas_automaticas.py`).

Endpoints: `GET/POST /hogar/reglas` (400 con el error de sintaxis), `DELETE
/hogar/reglas/{n}` y `GET /hogar/reglas/evaluar`; `POST /hogar/coordinar` devuelve
además `reglas_automaticas`.

## Por qué el Strategy aquí

La subasta cerraba siempre al precio del vendedor, con la regla escrita dentro de
`ejecutar_subasta`. Ahora el precio de cada cruce lo decide la estrategia que
tenga configurada la plataforma: `PrecioVendedor` (por defecto, el comportamiento
de antes), `PrecioComprador` o `PrecioPuntoMedio` (`estrategias_precio.py`). El
emparejamiento no cambia; cada transacción guarda `estrategia_precio`.

Endpoints: `GET /subasta/estrategia` (actual y disponibles) y `PUT
/subasta/estrategia` (400 si la regla no existe).

## Por qué el Template Method aquí

La liquidación del periodo es el mismo algoritmo para los dos roles: validar el
periodo (AAAA-MM), filtrar sus transacciones, sumar el importe, aplicar cargos y
calcular el neto. `LiquidacionPeriodo.liquidar` fija ese orden y
`LiquidacionComprador` / `LiquidacionVendedor` solo completan los pasos propios
(`liquidaciones.py`): el comprador liquida el `total` que pagó (ya con los ajustes
del Decorator) más una contribución del 2 %; el vendedor, el `subtotal` de su
energía menos comisión (3 %) y retención (1 %).

Endpoint: `GET /liquidacion?rol=comprador|vendedor&periodo=AAAA-MM` (400 si el rol
o el periodo no son válidos).

## Por qué el Command aquí

Cada operación del mercado es un objeto con `ejecutar` y `deshacer`; la
plataforma es el receptor y `GestorOperaciones` (uno por usuario) la cola, el
historial y el registro (`operaciones_mercado.py`). Deshacer respeta el ciclo de
vida de la orden (State): deshacer una publicación la cancela (409 si ya se
completó) y, como una orden cancelada no se reabre, deshacer una cancelación
vuelve a publicar lo pendiente como orden nueva.

Endpoints: `GET/POST /operaciones` (400 si la operación está mal armada), `POST
/operaciones/ejecutar`, `POST /operaciones/deshacer` (409 si no hay o no se
puede) y `DELETE /operaciones/pendientes`.

## Autenticación

Las cuentas y contraseñas también viven en el Singleton `PlataformaEnergia` (se
pierden al reiniciar el backend, igual que el resto del estado). El flujo es:

- `POST /auth/registro` (`id`, `nombre`, `password`) → crea el usuario con la
  contraseña hasheada (`bcrypt`) y devuelve un JWT.
- `POST /auth/login` (`id`, `password`) → verifica el hash y devuelve un JWT.
- Los endpoints que pertenecen a un usuario (`/ordenes/venta`, `/ordenes/compra`,
  `/iot/dispositivos`) requieren `Authorization: Bearer <token>`; el `usuario_id`
  se toma del token, no del cuerpo de la petición, para que nadie pueda publicar
  órdenes en nombre de otro usuario.

Es una autenticación pensada para el prototipo: el secreto (`SECRET_KEY`) tiene
un valor por defecto en `main.py` y se puede sobrescribir con la variable de
entorno `SECRET_KEY`.

## Por qué el Singleton sigue siendo clave aquí

El frontend puede hacer cientos de peticiones concurrentes (varios usuarios
publicando órdenes, IoT enviando lecturas al mismo tiempo). Como
`PlataformaEnergia()` en `main.py` siempre devuelve la **misma instancia**
(gracias a `SingletonMeta` con `Lock`), todas esas peticiones leen y escriben
sobre **un solo estado consistente** — el mismo libro de órdenes, el mismo
historial, las mismas lecturas — sin importar cuántas veces FastAPI reconstruya
el objeto en cada request.
