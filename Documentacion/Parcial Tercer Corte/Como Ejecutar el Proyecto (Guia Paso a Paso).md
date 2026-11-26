# Cómo ejecutar el proyecto — Guía paso a paso (Tercer Corte)

Esta guía asume que **no tienes nada instalado todavía**. Está pensada para
Windows, donde se desarrolló el proyecto; al final hay una nota para
Mac/Linux. Solo hay que copiar y pegar los comandos, en orden, en una
terminal.

Contenido de esta carpeta:

| Archivo | Qué es |
|---|---|
| `plataforma-Comercio-Energia.docx` | Documento final con los 23 patrones, la integración, la base de datos y las pruebas |
| `UML_General.png` | Diagrama general de la plataforma con los 23 patrones |
| `pytest_funcionales.png` | Resultado de las pruebas funcionales de la app |
| `plataforma-comercio-energia.zip` | Proyecto completo consolidado (código de los 23 patrones, pruebas y la app) |
| esta guía | Cómo ejecutarlo y qué mostrar |

---

## Opción rápida: el ejecutable (sin instalar nada)

En la carpeta `Ejecutables/` del repositorio está `Voltia-windows.exe`.
Haz doble clic: levanta la API, abre el navegador en la aplicación y crea
la base de datos `voltia.db` junto al `.exe`. Para cerrarla, cierra la
ventana negra que se abre. Si usas esta opción, salta al punto 7.

---

## 0. Lo que vas a necesitar

- **Python 3.10 o superior.** Compruébalo con `python --version`. Si da
  error, instálalo desde <https://www.python.org/downloads/> marcando
  **"Add python.exe to PATH"**, y vuelve a abrir la terminal.
- Una terminal: **PowerShell** o la terminal de VS Code.
- **No hace falta instalar ninguna base de datos**: se usa SQLite, que viene
  incluido con Python.

## 1. Obtener el proyecto

- Desde el ZIP: descomprime `plataforma-comercio-energia.zip`.
- Desde GitHub: `git clone https://github.com/JStyvensFerreira/plataforma-comercio-energia.git`

## 2. Abrir una terminal en la raíz del proyecto

La raíz es la carpeta que contiene `README.md`, `pytest.ini`,
`Documentacion/` y `plataforma-energia-app/`. En el Explorador de Windows,
escribe `powershell` en la barra de direcciones de esa carpeta y presiona
Enter. Comprueba con `dir` que ves esos archivos.

## 3. Instalar las dependencias (solo la primera vez)

```powershell
pip install -r requirements-dev.txt
pip install -r plataforma-energia-app/backend/requirements.txt
```

Si `pip` no se reconoce, usa `python -m pip install ...`.

## 4. Pruebas unitarias de los 23 patrones

```powershell
python -m pytest -q
```

Al final debe decir **`462 passed`**. Cada patrón tiene su archivo de
pruebas en `Documentacion/Semana N/`:

| Semana | Patrones | Pruebas |
|---|---|---|
| 2–6 | Singleton, Factory Method, Abstract Factory, Builder, Prototype | 115 |
| 7–10 | Adapter, Composite, Decorator, Bridge, Facade, Flyweight, Proxy | 113 |
| 12 | Chain of Responsibility, Command, Interpreter | 70 |
| 13 | Iterator, Mediator, Memento | 66 |
| 14 | Observer, State, Visitor | 56 |
| 15 | Strategy, Template Method | 42 |

## 5. Pruebas funcionales de la aplicación (API + base de datos)

```powershell
python -m pytest plataforma-energia-app/tests -v
```

Deben salir **`18 passed`**. Estas pruebas usan la API igual que el
frontend (registro, compraventa, subasta, IoT, hogar, operaciones) y
apagan y encienden el servidor para comprobar que los registros se
recuperan de la base de datos.

## 6. Levantar el backend

```powershell
cd plataforma-energia-app/backend
uvicorn main:app --reload --port 8000
```

Deja esta terminal abierta. Comprueba en el navegador:

- `http://localhost:8000` → `{"mensaje": "API de la Plataforma de Comercio de Energía activa"}`
- `http://localhost:8000/docs` → todos los endpoints (Swagger)
- `http://localhost:8000/bd/resumen` → registros guardados por tabla

La base de datos se crea sola en `plataforma-energia-app/backend/voltia.db`.

## 7. Abrir el frontend

Haz doble clic en `plataforma-energia-app/frontend/index.html` (con el
ejecutable se abre solo). El punto junto a `http://localhost:8000`, arriba
a la derecha, debe estar en **verde**.

## 8. Demostración guiada de los 23 patrones

1. En la pantalla de inicio pulsa **«Cargar datos de demostración»** y luego
   **«Entrar»** (usuario `ana`, contraseña `demo1234`; también existen
   `luis` y `marta`).
2. **Historial → Base de datos:** muestra los registros de cada tabla
   (usuarios, órdenes, transacciones, lecturas...). Detén el backend
   (`Ctrl+C`), vuelve a levantarlo y recarga: los datos siguen ahí.
3. **Mercado:**
   - Publica una venta con cantidad negativa → la rechaza la **cadena de
     validación** (*Chain of Responsibility*); «Validar sin publicar» marca el
     eslabón que falla.
   - «Recorrido» del libro: por llegada o por prioridad (*Iterator*). Cada
     orden muestra su estado (*State*) y se puede cancelar.
   - «Precio de cierre»: vendedor, comprador o punto medio (*Strategy*);
     publica una venta y una compra y pulsa «Ejecutar subasta»: el total
     incluye ajustes (*Decorator*), se cobra por la pasarela del comprador
     (*Adapter*) y se avisa por su canal (*Abstract Factory*).
   - Alerta de precio y estadísticas del mercado (*Observer*); cotizador
     de precio final (*Decorator*).
4. **IoT & Predicción:** conecta dispositivos (*Factory Method*), alta rápida
   (*Facade*), clonar uno calibrado (*Prototype*), sincronizar por HTTP o MQTT
   (*Bridge*), catálogo de fichas (*Flyweight*), predicción por media móvil.
5. **Comunidad:** árbol Comunidad → Hogar → Dispositivo (*Composite*) y
   análisis de huella de carbono, diagnóstico o CSV (*Visitor*).
6. **Mi hogar:** central de energía (*Mediator*), reglas del hogar con
   deshacer/rehacer (*Memento*) y reglas automáticas escritas como
   `vender si precio > 0.15 y bateria > 40` (*Interpreter*).
7. **Operaciones:** cola de operaciones, ejecutar en lote y deshacer
   (*Command*); liquidación del periodo como comprador o vendedor
   (*Template Method*).
8. **Notificaciones:** cambia de canal y genera un reporte paso a paso
   (*Builder*); pide el reporte protegido de otro usuario → 403 y queda en la
   auditoría (*Proxy*).
9. Todo lo anterior trabaja sobre una única instancia de la plataforma
   (*Singleton*); `http://localhost:8000/estado` muestra que siempre es la
   misma.

Para repetir la demostración desde cero: **Historial → Base de datos →
Vaciar**.

## 9. Validación en un solo comando (opcional)

Si tienes la carpeta `Herramientas/` (solo en el equipo de desarrollo):

```powershell
python Herramientas/validar_pruebas.py
```

Muestra un resumen con los 23 patrones y las pruebas funcionales.

---

## Solución de problemas

| Problema | Solución |
|---|---|
| `python` no se reconoce | Reinstala Python marcando «Add python.exe to PATH» |
| `pip` no se reconoce | Usa `python -m pip install ...` |
| `address already in use` | Otro programa usa el puerto 8000: `uvicorn main:app --port 8001` y cambia la URL en el frontend |
| Punto rojo en el frontend | El backend no está corriendo o el puerto no coincide |
| «Los usuarios de demostración ya existen» | Ya están cargados: entra con `ana` / `demo1234`, o vacía la base de datos |
| Quiero empezar sin datos | Borra `plataforma-energia-app/backend/voltia.db` con el backend detenido |
| Falla alguna prueba | Ejecuta `pytest` desde la **raíz** del repositorio |

## Nota para Mac / Linux

Los comandos son los mismos, cambiando `python` por `python3` si hace
falta. El ejecutable `.exe` es solo para Windows; en Mac/Linux usa los
pasos 3 a 7.
