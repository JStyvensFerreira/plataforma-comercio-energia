"""
API REST para la Plataforma de Comercio de Energía.
Expone el Singleton `PlataformaEnergia` al frontend Vue.

Ejecutar con:
    uvicorn main:app --reload --port 8000
"""

import os
import re
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel

from analisis_comunidad import VISITANTES_DISPONIBLES
from configuracion_hogar import SinVersiones
from datos_demo import cargar_datos_demo
from estados_orden import TransicionInvalida
from estrategias_precio import ESTRATEGIAS_DISPONIBLES
from factory_method import TIPOS_DISPONIBLES
from liquidaciones import LIQUIDACIONES_DISPONIBLES
from notificaciones import CANALES_DISPONIBLES
from onboarding import OnboardingDispositivo
from operaciones_mercado import COMANDOS_DISPONIBLES, OperacionInvalida
from pagos import PASARELAS_DISPONIBLES
from persistencia import TABLAS, BaseDatosVoltia
from plataforma import PlataformaEnergia
from precios import AJUSTES_DISPONIBLES, obtener_ajuste
from reportes import FORMATOS_DISPONIBLES
from reglas_automaticas import ACCIONES, OPERADORES, VARIABLES
from reportes_proxy import GeneradorReportesReal, ReporteProxy
from sincronizacion import PROTOCOLOS_DISPONIBLES
from validacion_ordenes import OrdenRechazada

app = FastAPI(title="Plataforma de Comercio de Energía", version="1.0.0")

# ---------- Autenticación (JWT sobre el estado en memoria del Singleton) ----------
SECRET_KEY = os.environ.get("SECRET_KEY", "clave-secreta-dev-cambiar-en-produccion")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

# auto_error=False para poder devolver un 401 con mensaje propio en vez del genérico de FastAPI
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login", auto_error=False)

# Permite que el frontend (Vue, servido en otro puerto/archivo) consuma la API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Siempre la MISMA instancia (Singleton), sin importar cuántas veces se llame
plataforma = PlataformaEnergia()

# Fachada (patrón Facade): coordina conectar_dispositivo + simular_lecturas +
# generar_reporte en una sola llamada para el alta rápida de un dispositivo.
onboarding = OnboardingDispositivo(plataforma)

# Proxy (patrón Proxy): protege, cachea y audita el acceso a generar_reporte
# sin modificar PlataformaEnergia ni el Builder que arma el reporte.
reportes_proxy = ReporteProxy(real=GeneradorReportesReal(plataforma))

# Base de datos SQLite: al arrancar se recuperan los registros guardados y,
# después de cada petición que modifica datos, se vuelve a guardar el estado.
# VOLTIA_SIN_BD=1 desactiva la persistencia (todo queda solo en memoria).
bd = None if os.environ.get("VOLTIA_SIN_BD") else BaseDatosVoltia()
if bd is not None and not plataforma.usuarios:
    bd.cargar(plataforma)


@app.middleware("http")
async def guardar_en_bd(request: Request, call_next):
    respuesta = await call_next(request)
    if bd is not None and request.method in ("POST", "PUT", "DELETE") and respuesta.status_code < 500:
        bd.guardar(plataforma)
    return respuesta


# ---------- Esquemas de entrada ----------
class RegistroIn(BaseModel):
    id: str
    nombre: str
    password: str
    canal_notificacion: str = "email"  # "email" | "sms" | "push"
    email: str = ""
    telefono: str = ""
    pasarela_pago: str = "stripe"  # "stripe" | "payu"


class LoginIn(BaseModel):
    id: str
    password: str


class OrdenIn(BaseModel):
    cantidad_kwh: float
    precio_kwh: float


class DispositivoIn(BaseModel):
    id: str
    tipo: str
    umbral_min: float | None = None
    umbral_max: float | None = None


class ClonarDispositivoIn(BaseModel):
    nuevo_id: str
    umbral_min: float | None = None
    umbral_max: float | None = None


class OnboardingIn(BaseModel):
    id: str
    tipo: str
    umbral_min: float | None = None
    umbral_max: float | None = None
    n_lecturas: int = 3


class LecturaIn(BaseModel):
    valor_kwh: float


class CanalIn(BaseModel):
    canal: str


class PasarelaIn(BaseModel):
    pasarela: str


class ContactoIn(BaseModel):
    email: str | None = None
    telefono: str | None = None


class AlertaPrecioIn(BaseModel):
    precio_max: float


class CoordinarHogarIn(BaseModel):
    generacion_kwh: float | None = None
    consumo_kwh: float | None = None


class ConfiguracionHogarIn(BaseModel):
    etiqueta: str = ""
    reserva_minima_pct: float | None = None
    precio_venta_kwh: float | None = None
    precio_compra_max_kwh: float | None = None
    vender_excedente: bool | None = None


class ValidarOrdenIn(BaseModel):
    tipo: str  # "compra" | "venta"
    cantidad_kwh: float
    precio_kwh: float


class ReglaIn(BaseModel):
    texto: str  # p. ej. "vender si precio > 0.18 y bateria > 60"


class EstrategiaPrecioIn(BaseModel):
    estrategia: str  # "vendedor" | "comprador" | "punto_medio"


class OperacionIn(BaseModel):
    tipo: str  # "publicar_venta" | "publicar_compra" | "cancelar_orden"
    cantidad_kwh: float | None = None
    precio_kwh: float | None = None
    orden_id: int | None = None


class CotizacionIn(BaseModel):
    cantidad_kwh: float
    precio_kwh: float
    ajustes: list[str] = []  # en el orden en que se aplican


# ---------- Validación de datos de contacto ----------
_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validar_contacto(email: str | None, telefono: str | None) -> tuple[str | None, str | None]:
    """Normaliza y valida correo/teléfono. Cadena vacía = borrar el dato."""
    if email:
        email = email.strip()
        if not _EMAIL_RE.match(email):
            raise HTTPException(400, f"Correo inválido: {email}")
    if telefono:
        telefono = telefono.strip()
        solo_digitos = re.sub(r"[\s()+-]", "", telefono)
        if not solo_digitos.isdigit() or not 7 <= len(solo_digitos) <= 15:
            raise HTTPException(400, f"Teléfono inválido: {telefono}")
    return email, telefono


# ---------- Autenticación ----------
def crear_token(usuario_id: str) -> str:
    expira = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    return jwt.encode({"sub": usuario_id, "exp": expira}, SECRET_KEY, algorithm=ALGORITHM)


def usuario_actual(token: str | None = Depends(oauth2_scheme)) -> str:
    if not token:
        raise HTTPException(401, "No autenticado")
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.PyJWTError:
        raise HTTPException(401, "Token inválido o expirado")
    usuario_id = payload.get("sub")
    if usuario_id not in plataforma.usuarios:
        raise HTTPException(401, "Usuario no encontrado")
    return usuario_id


@app.post("/auth/registro")
def registro(datos: RegistroIn):
    if datos.id in plataforma.usuarios:
        raise HTTPException(400, "El usuario ya existe")
    if datos.canal_notificacion not in CANALES_DISPONIBLES:
        raise HTTPException(400, f"Canal inválido. Disponibles: {', '.join(CANALES_DISPONIBLES)}")
    if datos.pasarela_pago not in PASARELAS_DISPONIBLES:
        raise HTTPException(400, f"Pasarela inválida. Disponibles: {', '.join(PASARELAS_DISPONIBLES)}")
    email, telefono = validar_contacto(datos.email, datos.telefono)
    password_hash = bcrypt.hashpw(datos.password.encode(), bcrypt.gensalt()).decode()
    usuario = plataforma.registrar_usuario(
        datos.id, datos.nombre, password_hash, datos.canal_notificacion,
        email or "", telefono or "", datos.pasarela_pago,
    )
    return {"access_token": crear_token(usuario.id), "token_type": "bearer", "usuario": usuario.to_dict()}


@app.post("/auth/login")
def login(datos: LoginIn):
    usuario = plataforma.usuarios.get(datos.id)
    if not usuario or not usuario.password_hash or not bcrypt.checkpw(
        datos.password.encode(), usuario.password_hash.encode()
    ):
        raise HTTPException(401, "Credenciales inválidas")
    return {"access_token": crear_token(usuario.id), "token_type": "bearer", "usuario": usuario.to_dict()}


# ---------- Endpoints ----------
@app.get("/")
def raiz():
    return {"mensaje": "API de la Plataforma de Comercio de Energía activa"}


@app.get("/usuarios")
def listar_usuarios():
    return [u.to_dict() for u in plataforma.usuarios.values()]


@app.post("/ordenes/venta")
def crear_venta(o: OrdenIn, usuario_id: str = Depends(usuario_actual)):
    try:
        return plataforma.publicar_venta(usuario_id, o.cantidad_kwh, o.precio_kwh).to_dict()
    except OrdenRechazada as e:
        raise HTTPException(400, str(e))


@app.post("/ordenes/compra")
def crear_compra(o: OrdenIn, usuario_id: str = Depends(usuario_actual)):
    try:
        return plataforma.publicar_compra(usuario_id, o.cantidad_kwh, o.precio_kwh).to_dict()
    except OrdenRechazada as e:
        raise HTTPException(400, str(e))


# ---------- Validación de órdenes (patrón Chain of Responsibility) ----------
@app.get("/ordenes/validacion")
def cadena_validacion():
    """Eslabones de la cadena, en el orden en que revisan cada orden antes de publicarla."""
    return {"eslabones": plataforma.cadena_validacion().eslabones()}


@app.post("/ordenes/validar")
def validar_orden(datos: ValidarOrdenIn, usuario_id: str = Depends(usuario_actual)):
    """Pasa la orden por la cadena SIN publicarla: dice qué eslabones la aprobaron o cuál la rechazó."""
    try:
        solicitud = plataforma.validar_orden(usuario_id, datos.tipo, datos.cantidad_kwh, datos.precio_kwh)
        return {"aprobada": True, "revisada_por": solicitud.revisada_por}
    except OrdenRechazada as e:
        return {"aprobada": False, "eslabon": e.eslabon, "motivo": e.motivo}


@app.get("/ordenes")
def listar_ordenes(recorrido: str = "llegada", usuario: str | None = None):
    """
    Libro de órdenes recorrido con el iterador pedido (patrón Iterator):
    `llegada` (orden de publicación) o `prioridad` (precio-tiempo, el mismo
    que usa la subasta); `usuario` filtra sin que el cliente toque las listas.
    """
    try:
        return plataforma.listar_ordenes(recorrido, usuario)
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.post("/subasta/ejecutar")
def ejecutar_subasta():
    return plataforma.ejecutar_subasta()


# ---------- Precio de cierre de la subasta (patrón Strategy) ----------
@app.get("/subasta/estrategia")
def ver_estrategia_precio():
    """Regla activa y las disponibles (una estrategia concreta por regla)."""
    return {
        "actual": plataforma.estrategia_precio.to_dict(),
        "disponibles": [e().to_dict() for e in ESTRATEGIAS_DISPONIBLES.values()],
    }


@app.put("/subasta/estrategia")
def cambiar_estrategia_precio(datos: EstrategiaPrecioIn, usuario_id: str = Depends(usuario_actual)):
    """Cambia la regla en caliente: la próxima subasta ya cierra con ella."""
    try:
        return {"actual": plataforma.cambiar_estrategia_precio(datos.estrategia).to_dict()}
    except ValueError as e:
        raise HTTPException(400, str(e))


# ---------- Liquidación del periodo (patrón Template Method) ----------
@app.get("/liquidacion")
def mi_liquidacion(rol: str = "comprador", periodo: str | None = None, usuario_id: str = Depends(usuario_actual)):
    """
    Liquida el periodo (AAAA-MM, por defecto el actual) con el método
    plantilla: mismos pasos para `comprador` y `vendedor`, cada rol completa
    qué transacciones son suyas y qué cargos aplican.
    """
    try:
        return plataforma.liquidar_periodo(usuario_id, rol, periodo)
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.get("/liquidacion/roles")
def roles_liquidacion():
    return {"roles": list(LIQUIDACIONES_DISPONIBLES)}


# ---------- Operaciones programadas y reversibles (patrón Command) ----------
@app.get("/operaciones")
def mis_operaciones(usuario_id: str = Depends(usuario_actual)):
    return {**plataforma.gestor_operaciones(usuario_id).to_dict(), "tipos": list(COMANDOS_DISPONIBLES)}


@app.post("/operaciones")
def programar_operacion(datos: OperacionIn, usuario_id: str = Depends(usuario_actual)):
    """Guarda la operación como comando pendiente; no toca el mercado todavía."""
    try:
        return plataforma.programar_operacion(usuario_id, datos.tipo, **datos.model_dump(exclude={"tipo"}, exclude_none=True))
    except OperacionInvalida as e:
        raise HTTPException(400, str(e))


@app.post("/operaciones/ejecutar")
def ejecutar_operaciones(usuario_id: str = Depends(usuario_actual)):
    """Ejecuta la cola en orden; las que fallan se informan y no detienen al resto."""
    return plataforma.ejecutar_operaciones(usuario_id)


@app.post("/operaciones/deshacer")
def deshacer_operacion(usuario_id: str = Depends(usuario_actual)):
    try:
        return plataforma.deshacer_operacion(usuario_id)
    except OperacionInvalida as e:
        raise HTTPException(409, str(e))


@app.delete("/operaciones/pendientes")
def descartar_operaciones(usuario_id: str = Depends(usuario_actual)):
    return plataforma.descartar_operaciones(usuario_id)


# ---------- Ciclo de vida de la orden (patrón State) ----------
@app.post("/ordenes/{orden_id}/cancelar")
def cancelar_orden(orden_id: int, usuario_id: str = Depends(usuario_actual)):
    """
    Retira una orden propia del mercado. Si se puede cancelar lo decide su
    estado: abierta/parcial sí; completada/cancelada responde 409.
    """
    try:
        return plataforma.cancelar_orden(usuario_id, orden_id).to_dict()
    except LookupError as e:
        raise HTTPException(404, str(e))
    except PermissionError as e:
        raise HTTPException(403, str(e))
    except TransicionInvalida as e:
        raise HTTPException(409, str(e))


@app.get("/ordenes/historial")
def historial_ordenes():
    """Órdenes que ya no negocian (completadas o canceladas) con su historial de estados."""
    return [o.to_dict() for o in plataforma.ordenes_cerradas]


# ---------- Eventos del mercado (patrón Observer) ----------
@app.get("/mercado/estadisticas")
def estadisticas_mercado():
    """Lo que acumula el observador EstadisticasMercado, suscrito desde el arranque."""
    datos = plataforma.estadisticas_mercado.to_dict()
    datos["observadores_suscritos"] = len(plataforma.mercado.observadores)
    return datos


@app.get("/mercado/alertas")
def mi_alerta_precio(usuario_id: str = Depends(usuario_actual)):
    alerta = plataforma.alertas_precio.get(usuario_id)
    return {"alerta": alerta.to_dict() if alerta else None}


@app.post("/mercado/alertas")
def suscribir_alerta(datos: AlertaPrecioIn, usuario_id: str = Depends(usuario_actual)):
    """
    Suscribe al usuario como observador del mercado: cada venta de otro
    usuario a <= precio_max deja un aviso en su bandeja, por su canal.
    """
    try:
        return plataforma.suscribir_alerta_precio(usuario_id, datos.precio_max).to_dict()
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.delete("/mercado/alertas")
def desuscribir_alerta(usuario_id: str = Depends(usuario_actual)):
    return {"desuscrito": plataforma.desuscribir_alerta_precio(usuario_id)}


@app.get("/transacciones")
def listar_transacciones():
    return plataforma.historial_transacciones


@app.get("/iot/tipos")
def listar_tipos_dispositivo():
    """Tipos de dispositivo IoT soportados (una fábrica concreta por tipo)."""
    return {"tipos": list(TIPOS_DISPONIBLES)}


# ---------- Catálogo de tipos de dispositivo (patrón Flyweight) ----------
@app.get("/iot/catalogo")
def catalogo_dispositivos():
    """
    Ficha técnica compartida por tipo (nombre, categoría, umbrales): se
    calcula una sola vez por tipo y se reutiliza para cualquier cantidad de
    dispositivos, sin duplicarla dentro de cada uno (patrón Flyweight).
    """
    return {"catalogo": plataforma.catalogo_dispositivos()}


@app.get("/iot/dispositivos/{dispositivo_id}/ficha")
def ficha_de_dispositivo(dispositivo_id: str):
    dispositivo = plataforma.dispositivos.get(dispositivo_id)
    if dispositivo is None:
        raise HTTPException(404, f"Dispositivo {dispositivo_id} no está registrado")
    return plataforma.ficha_tecnica(dispositivo.tipo)


@app.post("/iot/dispositivos")
def crear_dispositivo(d: DispositivoIn, usuario_id: str = Depends(usuario_actual)):
    """Da de alta un dispositivo IoT resolviendo su fábrica por tipo (patrón Factory Method)."""
    try:
        return plataforma.conectar_dispositivo(
            d.id, usuario_id, d.tipo, d.umbral_min, d.umbral_max
        ).to_dict()
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.get("/iot/dispositivos")
def listar_dispositivos():
    return [d.to_dict() for d in plataforma.dispositivos.values()]


# ---------- Alta rápida (patrón Facade) ----------
@app.post("/onboarding/dispositivo")
def onboarding_dispositivo(datos: OnboardingIn, usuario_id: str = Depends(usuario_actual)):
    """
    Da de alta un dispositivo y lo deja listo para operar en una sola
    llamada: lo conecta (Factory Method), simula sus primeras lecturas y
    genera + envía un reporte de bienvenida (Builder + Abstract Factory).
    """
    try:
        return onboarding.conectar_y_activar(
            usuario_id, datos.id, datos.tipo, datos.umbral_min, datos.umbral_max, datos.n_lecturas
        )
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.post("/iot/dispositivos/{dispositivo_id}/clonar")
def clonar_dispositivo(
    dispositivo_id: str, datos: ClonarDispositivoIn, usuario_id: str = Depends(usuario_actual)
):
    """
    Da de alta un dispositivo nuevo clonando uno ya calibrado (patrón
    Prototype) en vez de crearlo desde cero con los umbrales por defecto
    del tipo. Solo se puede ajustar el umbral; el dispositivo clonado
    siempre queda a nombre del usuario autenticado.
    """
    try:
        return plataforma.clonar_dispositivo(
            dispositivo_id, datos.nuevo_id, usuario_id, datos.umbral_min, datos.umbral_max
        ).to_dict()
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.post("/iot/dispositivos/{dispositivo_id}/lecturas")
def enviar_lectura(dispositivo_id: str, lectura: LecturaIn):
    try:
        plataforma.enviar_lectura_iot(dispositivo_id, lectura.valor_kwh)
    except ValueError as e:
        raise HTTPException(404, str(e))
    return {"ok": True, "lecturas": plataforma.lecturas_iot[dispositivo_id]}


@app.post("/iot/dispositivos/{dispositivo_id}/simular")
def simular(dispositivo_id: str, n: int = 5):
    if dispositivo_id not in plataforma.dispositivos:
        raise HTTPException(404, "Dispositivo no encontrado")
    plataforma.simular_lecturas(dispositivo_id, n)
    return {"lecturas": plataforma.lecturas_iot[dispositivo_id]}


# ---------- Sincronización por protocolo (patrón Bridge) ----------
@app.get("/iot/protocolos")
def listar_protocolos():
    """Protocolos de lectura soportados (un Implementor concreto por protocolo)."""
    return {"protocolos": list(PROTOCOLOS_DISPONIBLES)}


@app.post("/iot/dispositivos/{dispositivo_id}/sincronizar")
def sincronizar(dispositivo_id: str, protocolo: str = "simulado", con_reintentos: bool = False):
    """
    Obtiene una lectura nueva por el protocolo elegido (Bridge: la
    plataforma no conoce la clase concreta del protocolo) y la registra
    igual que cualquier otra lectura.
    """
    try:
        valor = plataforma.sincronizar_dispositivo(dispositivo_id, protocolo, con_reintentos)
    except ValueError as e:
        raise HTTPException(404, str(e))
    except ConnectionError as e:
        raise HTTPException(502, str(e))
    return {"valor_kwh": valor, "protocolo": protocolo, "lecturas": plataforma.lecturas_iot[dispositivo_id]}


@app.get("/iot/dispositivos/{dispositivo_id}/lecturas")
def obtener_lecturas(dispositivo_id: str):
    if dispositivo_id not in plataforma.dispositivos:
        raise HTTPException(404, "Dispositivo no encontrado")
    return plataforma.lecturas_iot[dispositivo_id]


@app.get("/iot/dispositivos/{dispositivo_id}/prediccion")
def prediccion(dispositivo_id: str, ventana: int = 3):
    if dispositivo_id not in plataforma.dispositivos:
        raise HTTPException(404, "Dispositivo no encontrado")
    valor = plataforma.predecir_siguiente_valor(dispositivo_id, ventana)
    return {"prediccion_kwh": valor}


# ---------- Notificaciones (patrón Abstract Factory) ----------
@app.get("/notificaciones/canales")
def listar_canales():
    """Canales de notificación soportados (una fábrica abstracta por canal)."""
    return {"canales": list(CANALES_DISPONIBLES)}


@app.get("/notificaciones")
def mis_notificaciones(usuario_id: str = Depends(usuario_actual)):
    """Bandeja del usuario autenticado: cada mensaje ya viene con el formato de su canal."""
    return plataforma.bandeja_notificaciones(usuario_id)


@app.put("/usuarios/me/canal")
def cambiar_canal(datos: CanalIn, usuario_id: str = Depends(usuario_actual)):
    if datos.canal not in CANALES_DISPONIBLES:
        raise HTTPException(400, f"Canal inválido. Disponibles: {', '.join(CANALES_DISPONIBLES)}")
    return plataforma.cambiar_canal_notificacion(usuario_id, datos.canal).to_dict()


@app.put("/usuarios/me/contacto")
def actualizar_contacto(datos: ContactoIn, usuario_id: str = Depends(usuario_actual)):
    """Ajusta el correo y/o teléfono a los que salen las notificaciones del usuario."""
    email, telefono = validar_contacto(datos.email, datos.telefono)
    usuario = plataforma.actualizar_contacto(usuario_id, email, telefono)
    return usuario.to_dict()


# ---------- Pagos (patrón Adapter) ----------
@app.get("/pagos/pasarelas")
def listar_pasarelas():
    """Pasarelas de pago soportadas (un adaptador concreto por pasarela)."""
    return {"pasarelas": list(PASARELAS_DISPONIBLES)}


@app.get("/pagos")
def mis_pagos(usuario_id: str = Depends(usuario_actual)):
    """Bandeja de pagos del usuario autenticado, ya en el formato uniforme del Adapter."""
    return plataforma.bandeja_pagos(usuario_id)


@app.put("/usuarios/me/pasarela")
def cambiar_pasarela(datos: PasarelaIn, usuario_id: str = Depends(usuario_actual)):
    if datos.pasarela not in PASARELAS_DISPONIBLES:
        raise HTTPException(400, f"Pasarela inválida. Disponibles: {', '.join(PASARELAS_DISPONIBLES)}")
    return plataforma.cambiar_pasarela_pago(usuario_id, datos.pasarela).to_dict()


# ---------- Precio final (patrón Decorator) ----------
@app.get("/precios/ajustes")
def listar_ajustes():
    """Ajustes de precio disponibles (un decorador concreto por ajuste)."""
    return {
        "ajustes": [
            {"nombre": nombre, "etiqueta": obtener_ajuste(nombre).etiqueta}
            for nombre in AJUSTES_DISPONIBLES
        ]
    }


@app.post("/precios/cotizar")
def cotizar(datos: CotizacionIn):
    """
    Envuelve el costo base con los ajustes elegidos, en el orden recibido
    (patrón Decorator), y devuelve el total con su desglose capa por capa.
    """
    try:
        return plataforma.cotizar(datos.cantidad_kwh, datos.precio_kwh, datos.ajustes)
    except ValueError as e:
        raise HTTPException(400, str(e))


# ---------- Árbol energético (patrón Composite) ----------
@app.get("/comunidad/arbol")
def arbol_comunidad():
    """
    Comunidad → Hogar → Dispositivo: cada nivel expone producción, consumo y
    balance calculados recursivamente con la misma interfaz (patrón Composite).
    """
    arbol = plataforma.arbol_energetico()
    datos = arbol.to_dict()
    datos["promedio_balance_por_dispositivo"] = arbol.promedio_balance_por_dispositivo()
    return datos


# ---------- Análisis del árbol (patrón Visitor) ----------
@app.get("/comunidad/analisis")
def listar_analisis():
    """Análisis disponibles sobre el árbol (un visitante concreto por análisis)."""
    return {"analisis": list(VISITANTES_DISPONIBLES)}


@app.get("/comunidad/analisis/{analisis}")
def analizar_comunidad(analisis: str):
    """Recorre el árbol del Composite con el visitante pedido, sin modificar sus clases."""
    try:
        return plataforma.analizar_comunidad(analisis)
    except ValueError as e:
        raise HTTPException(400, str(e))


# ---------- Central de energía del hogar (patrón Mediator) ----------
@app.post("/hogar/coordinar")
def coordinar_hogar(datos: CoordinarHogarIn, usuario_id: str = Depends(usuario_actual)):
    """
    Un intervalo de la central: el panel y el medidor reportan, y la central
    decide cargar/descargar la batería y publicar venta o compra en el mercado.
    Sin kWh en el cuerpo, usa la última lectura de tus paneles y medidores.
    """
    try:
        return plataforma.coordinar_hogar(usuario_id, datos.generacion_kwh, datos.consumo_kwh)
    except ValueError as e:
        raise HTTPException(400, str(e))


# ---------- Reglas automáticas del hogar (patrón Interpreter) ----------
@app.get("/hogar/reglas")
def mis_reglas(usuario_id: str = Depends(usuario_actual)):
    return {
        "reglas": plataforma.reglas_de(usuario_id),
        "gramatica": {"acciones": list(ACCIONES), "variables": VARIABLES, "operadores": list(OPERADORES),
                      "conectores": ["y", "o", "no", "( )"]},
    }


@app.post("/hogar/reglas")
def agregar_regla(datos: ReglaIn, usuario_id: str = Depends(usuario_actual)):
    """Interpreta el texto y guarda su árbol sintáctico (400 con el error si no respeta la gramática)."""
    try:
        return plataforma.agregar_regla_hogar(usuario_id, datos.texto)
    except ValueError as e:  # ErrorSintaxis o límite de reglas
        raise HTTPException(400, str(e))


@app.delete("/hogar/reglas/{numero}")
def eliminar_regla(numero: int, usuario_id: str = Depends(usuario_actual)):
    try:
        return plataforma.eliminar_regla_hogar(usuario_id, numero - 1)
    except LookupError as e:
        raise HTTPException(404, str(e))


@app.get("/hogar/reglas/evaluar")
def evaluar_reglas(usuario_id: str = Depends(usuario_actual)):
    """Interpreta cada regla con los datos actuales del hogar (precio, batería, lecturas, hora)."""
    return plataforma.evaluar_reglas_hogar(usuario_id)


# ---------- Configuración del hogar con deshacer/rehacer (patrón Memento) ----------
@app.get("/hogar/configuracion")
def ver_configuracion_hogar(usuario_id: str = Depends(usuario_actual)):
    return plataforma.configuracion_hogar(usuario_id)


@app.put("/hogar/configuracion")
def cambiar_configuracion_hogar(datos: ConfiguracionHogarIn, usuario_id: str = Depends(usuario_actual)):
    """Guarda un memento de la versión actual y aplica el cambio (inválido → 400, sin respaldo)."""
    cambios = datos.model_dump(exclude_none=True)
    etiqueta = cambios.pop("etiqueta", "")
    if not cambios:
        raise HTTPException(400, "No se indicó ningún cambio")
    try:
        return plataforma.cambiar_configuracion_hogar(usuario_id, etiqueta, **cambios)
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.post("/hogar/configuracion/deshacer")
def deshacer_configuracion_hogar(usuario_id: str = Depends(usuario_actual)):
    try:
        return plataforma.deshacer_configuracion_hogar(usuario_id)
    except SinVersiones as e:
        raise HTTPException(409, str(e))


@app.post("/hogar/configuracion/rehacer")
def rehacer_configuracion_hogar(usuario_id: str = Depends(usuario_actual)):
    try:
        return plataforma.rehacer_configuracion_hogar(usuario_id)
    except SinVersiones as e:
        raise HTTPException(409, str(e))


# ---------- Reporte energético (patrón Builder) ----------
@app.get("/reportes/formatos")
def listar_formatos_reporte():
    """Formatos de reporte soportados (un builder concreto por formato)."""
    return {"formatos": list(FORMATOS_DISPONIBLES)}


@app.post("/reportes/generar")
def generar_reporte(formato: str = "detallado", usuario_id: str = Depends(usuario_actual)):
    """
    Construye el reporte energético del usuario paso a paso (patrón Builder) en
    el formato pedido y deja el resumen en su bandeja, por su canal.
    """
    if formato not in FORMATOS_DISPONIBLES:
        raise HTTPException(
            400, f"Formato inválido. Disponibles: {', '.join(FORMATOS_DISPONIBLES)}"
        )
    return plataforma.generar_reporte(usuario_id, formato)


# ---------- Acceso protegido al reporte (patrón Proxy) ----------
@app.get("/reportes/seguro/{usuario_id}")
def reporte_seguro(
    usuario_id: str, formato: str = "resumen", solicitante_id: str = Depends(usuario_actual)
):
    """
    Pide el reporte a través de ReporteProxy: solo el propio usuario puede
    obtener su reporte (Protection Proxy), una solicitud repetida dentro de
    los 30s reutiliza la última copia en vez de reconstruirla (Caching
    Proxy), y cada intento queda en la auditoría (Logging Proxy).
    """
    if formato not in FORMATOS_DISPONIBLES:
        raise HTTPException(
            400, f"Formato inválido. Disponibles: {', '.join(FORMATOS_DISPONIBLES)}"
        )
    try:
        return reportes_proxy.generar(solicitante_id, usuario_id, formato)
    except PermissionError as e:
        raise HTTPException(403, str(e))


@app.get("/reportes/auditoria")
def auditoria_reportes(solicitante_id: str = Depends(usuario_actual)):
    """Registro de accesos al reporte protegido: quién pidió qué y con qué resultado."""
    return {"auditoria": reportes_proxy.auditoria}


# ---------- Base de datos (registros persistentes para pruebas y demostración) ----------
def _bd_activa() -> BaseDatosVoltia:
    if bd is None:
        raise HTTPException(409, "La base de datos está desactivada (VOLTIA_SIN_BD)")
    return bd


@app.get("/bd/resumen")
def resumen_bd():
    """Motor, ubicación del archivo y cantidad de registros por tabla."""
    return _bd_activa().resumen()


@app.get("/bd/tablas/{tabla}")
def consultar_tabla(tabla: str, limite: int = 50):
    """Últimos registros de una tabla (las contraseñas nunca se devuelven)."""
    try:
        return {"tabla": tabla, "registros": _bd_activa().consultar(tabla, min(max(limite, 1), 500))}
    except ValueError as e:
        raise HTTPException(404, str(e))


@app.post("/bd/demo")
def cargar_demo():
    """Crea usuarios, dispositivos, lecturas, órdenes y transacciones de ejemplo (clave: demo1234)."""
    try:
        return cargar_datos_demo(plataforma, lambda clave: bcrypt.hashpw(clave.encode(), bcrypt.gensalt()).decode())
    except ValueError as e:
        raise HTTPException(409, str(e))


@app.post("/bd/vaciar")
def vaciar_bd(usuario_id: str = Depends(usuario_actual)):
    """Borra todos los registros (memoria y base de datos) para empezar una demostración desde cero."""
    global reportes_proxy
    base = _bd_activa()
    plataforma.__init__()  # mismo Singleton, estado reiniciado
    reportes_proxy = ReporteProxy(real=GeneradorReportesReal(plataforma))
    base.vaciar()
    return {"vaciada": True, "tablas": list(TABLAS)}


@app.get("/estado")
def estado_singleton():
    """Endpoint de comprobación: demuestra que siempre es la misma instancia."""
    return {
        "id_instancia": id(plataforma),
        "usuarios_registrados": len(plataforma.usuarios),
        "ordenes_venta_activas": len(plataforma.ordenes_venta),
        "ordenes_compra_activas": len(plataforma.ordenes_compra),
        "transacciones_totales": len(plataforma.historial_transacciones),
    }
