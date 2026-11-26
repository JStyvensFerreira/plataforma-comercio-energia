# Documento de Pruebas — Patrones de Diseño

Pruebas automatizadas (pytest) que validan la implementación de cada patrón
de diseño aplicado en la Plataforma de Comercio de Energía.

Los patrones están organizados por semana dentro de `Documentacion/`; los archivos
de cada patrón (explicación, código, pruebas y `conftest.py`) viven directamente en
la carpeta de su semana:

```
Documentacion/
├── Semana 2/                        # Singleton
│   ├── Patron Singleton.md
│   ├── UML_Singleton.png            # diagrama UML de clases
│   ├── plataforma_energia.py
│   ├── test_singleton.py
│   └── conftest.py                  # reinicia el Singleton entre pruebas
├── Semana 3/                        # Factory Method
│   ├── Patron Factory Method.md
│   ├── UML_FactoryMethod.png
│   ├── factory_method.py
│   ├── test_factory_method.py
│   └── conftest.py
├── Semana 4/                        # Abstract Factory
│   ├── Patron Abstract Factory.md
│   ├── UML_AbstractFactory.png
│   ├── abstract_factory.py
│   ├── test_abstract_factory.py
│   └── conftest.py
├── Semana 5/                        # Builder
│   ├── Patron Builder.md
│   ├── UML_Builder.png
│   ├── builder.py
│   ├── test_builder.py
│   └── conftest.py
├── Semana 6/                        # Prototype
│   ├── Patron Prototype.md
│   ├── prototype.py
│   ├── test_prototype.py
│   └── conftest.py
├── Semana 7/                        # Adapter
│   ├── Patron Adapter.md
│   ├── UML_Adapter.png
│   ├── adapter.py
│   ├── test_adapter.py
│   └── conftest.py
├── Semana 8/                        # Composite + Decorator
│   ├── Patron Composite.md
│   ├── Patron Decorator.md
│   ├── UML_Composite.png
│   ├── UML_Decorator.png
│   ├── composite.py
│   ├── decorator.py
│   ├── test_composite.py
│   ├── test_decorator.py
│   └── conftest.py                  # compartido por los dos patrones
├── Semana 9/                        # Bridge + Facade
│   ├── Patron Bridge.md
│   ├── Patron Facade.md
│   ├── UML_Bridge.png
│   ├── UML_Facade.png
│   ├── bridge.py
│   ├── facade.py
│   ├── test_bridge.py
│   ├── test_facade.py
│   └── conftest.py                  # compartido por los dos patrones
├── Semana 10/                       # Flyweight + Proxy
│   ├── Patron Flyweight.md
│   ├── Patron Proxy.md
│   ├── UML_Flyweight.png
│   ├── UML_Proxy.png
│   ├── flyweight.py
│   ├── proxy.py
│   ├── test_flyweight.py
│   ├── test_proxy.py
│   └── conftest.py                  # compartido por los dos patrones
├── Semana 12/                       # Chain of Responsibility + Command + Interpreter (comportamiento)
│   ├── Patron Chain of Responsibility.md
│   ├── Patron Command.md
│   ├── Patron Interpreter.md
│   ├── UML_ChainOfResponsibility.png
│   ├── UML_Command.png
│   ├── UML_Interpreter.png
│   ├── chain_of_responsibility.py
│   ├── command.py
│   ├── interpreter.py
│   ├── test_chain_of_responsibility.py
│   ├── test_command.py
│   ├── test_interpreter.py
│   └── conftest.py                  # compartido por los tres patrones
├── Semana 13/                       # Iterator + Mediator + Memento (comportamiento)
│   ├── Patron Iterator.md
│   ├── Patron Mediator.md
│   ├── Patron Memento.md
│   ├── UML_Iterator.png
│   ├── UML_Mediator.png
│   ├── UML_Memento.png
│   ├── iterator.py
│   ├── mediator.py
│   ├── memento.py
│   ├── test_iterator.py
│   ├── test_mediator.py
│   ├── test_memento.py
│   └── conftest.py                  # compartido por los tres patrones
├── Semana 14/                       # Observer + State + Visitor (comportamiento)
│   ├── Patron Observer.md
│   ├── Patron State.md
│   ├── Patron Visitor.md
│   ├── UML_Observer.png
│   ├── UML_State.png
│   ├── UML_Visitor.png
│   ├── observer.py
│   ├── state.py
│   ├── visitor.py
│   ├── test_observer.py
│   ├── test_state.py
│   ├── test_visitor.py
│   └── conftest.py                  # compartido por los tres patrones
└── Semana 15/                       # Strategy + Template Method (comportamiento)
    ├── Patron Strategy.md
    ├── Patron Template Method.md
    ├── UML_Strategy.png
    ├── UML_TemplateMethod.png
    ├── strategy.py
    ├── template_method.py
    ├── test_strategy.py
    ├── test_template_method.py
    └── conftest.py                  # compartido por los dos patrones
```

Cada carpeta incluye además el **diagrama UML de clases** del patrón (generado a
partir del código real), embebido también en el documento Word (Figuras 16-19)
junto con una sección de evaluación de si el patrón se justifica para el proyecto.

| Patrón | Semana | Explicación | Módulo bajo prueba | Archivo de pruebas | Diagrama UML |
|---|---|---|---|---|---|
| Singleton | 2 | [`Patron Singleton.md`](Semana%202/Patron%20Singleton.md) | [`plataforma_energia.py`](Semana%202/plataforma_energia.py) | [`test_singleton.py`](Semana%202/test_singleton.py) | [`UML_Singleton.png`](Semana%202/UML_Singleton.png) |
| Factory Method | 3 | [`Patron Factory Method.md`](Semana%203/Patron%20Factory%20Method.md) | [`factory_method.py`](Semana%203/factory_method.py) | [`test_factory_method.py`](Semana%203/test_factory_method.py) | [`UML_FactoryMethod.png`](Semana%203/UML_FactoryMethod.png) |
| Abstract Factory | 4 | [`Patron Abstract Factory.md`](Semana%204/Patron%20Abstract%20Factory.md) | [`abstract_factory.py`](Semana%204/abstract_factory.py) | [`test_abstract_factory.py`](Semana%204/test_abstract_factory.py) | [`UML_AbstractFactory.png`](Semana%204/UML_AbstractFactory.png) |
| Builder | 5 | [`Patron Builder.md`](Semana%205/Patron%20Builder.md) | [`builder.py`](Semana%205/builder.py) | [`test_builder.py`](Semana%205/test_builder.py) | [`UML_Builder.png`](Semana%205/UML_Builder.png) |
| Prototype | 6 | [`Patron Prototype.md`](Semana%206/Patron%20Prototype.md) | [`prototype.py`](Semana%206/prototype.py) | [`test_prototype.py`](Semana%206/test_prototype.py) | — |
| Adapter | 7 | [`Patron Adapter.md`](Semana%207/Patron%20Adapter.md) | [`adapter.py`](Semana%207/adapter.py) | [`test_adapter.py`](Semana%207/test_adapter.py) | [`UML_Adapter.png`](Semana%207/UML_Adapter.png) |
| Composite | 8 | [`Patron Composite.md`](Semana%208/Patron%20Composite.md) | [`composite.py`](Semana%208/composite.py) | [`test_composite.py`](Semana%208/test_composite.py) | [`UML_Composite.png`](Semana%208/UML_Composite.png) |
| Decorator | 8 | [`Patron Decorator.md`](Semana%208/Patron%20Decorator.md) | [`decorator.py`](Semana%208/decorator.py) | [`test_decorator.py`](Semana%208/test_decorator.py) | [`UML_Decorator.png`](Semana%208/UML_Decorator.png) |
| Bridge | 9 | [`Patron Bridge.md`](Semana%209/Patron%20Bridge.md) | [`bridge.py`](Semana%209/bridge.py) | [`test_bridge.py`](Semana%209/test_bridge.py) | [`UML_Bridge.png`](Semana%209/UML_Bridge.png) |
| Facade | 9 | [`Patron Facade.md`](Semana%209/Patron%20Facade.md) | [`facade.py`](Semana%209/facade.py) | [`test_facade.py`](Semana%209/test_facade.py) | [`UML_Facade.png`](Semana%209/UML_Facade.png) |
| Flyweight | 10 | [`Patron Flyweight.md`](Semana%2010/Patron%20Flyweight.md) | [`flyweight.py`](Semana%2010/flyweight.py) | [`test_flyweight.py`](Semana%2010/test_flyweight.py) | [`UML_Flyweight.png`](Semana%2010/UML_Flyweight.png) |
| Proxy | 10 | [`Patron Proxy.md`](Semana%2010/Patron%20Proxy.md) | [`proxy.py`](Semana%2010/proxy.py) | [`test_proxy.py`](Semana%2010/test_proxy.py) | [`UML_Proxy.png`](Semana%2010/UML_Proxy.png) |
| Chain of Responsibility | 12 | [`Patron Chain of Responsibility.md`](Semana%2012/Patron%20Chain%20of%20Responsibility.md) | [`chain_of_responsibility.py`](Semana%2012/chain_of_responsibility.py) | [`test_chain_of_responsibility.py`](Semana%2012/test_chain_of_responsibility.py) | [`UML_ChainOfResponsibility.png`](Semana%2012/UML_ChainOfResponsibility.png) |
| Command | 12 | [`Patron Command.md`](Semana%2012/Patron%20Command.md) | [`command.py`](Semana%2012/command.py) | [`test_command.py`](Semana%2012/test_command.py) | [`UML_Command.png`](Semana%2012/UML_Command.png) |
| Interpreter | 12 | [`Patron Interpreter.md`](Semana%2012/Patron%20Interpreter.md) | [`interpreter.py`](Semana%2012/interpreter.py) | [`test_interpreter.py`](Semana%2012/test_interpreter.py) | [`UML_Interpreter.png`](Semana%2012/UML_Interpreter.png) |
| Iterator | 13 | [`Patron Iterator.md`](Semana%2013/Patron%20Iterator.md) | [`iterator.py`](Semana%2013/iterator.py) | [`test_iterator.py`](Semana%2013/test_iterator.py) | [`UML_Iterator.png`](Semana%2013/UML_Iterator.png) |
| Mediator | 13 | [`Patron Mediator.md`](Semana%2013/Patron%20Mediator.md) | [`mediator.py`](Semana%2013/mediator.py) | [`test_mediator.py`](Semana%2013/test_mediator.py) | [`UML_Mediator.png`](Semana%2013/UML_Mediator.png) |
| Memento | 13 | [`Patron Memento.md`](Semana%2013/Patron%20Memento.md) | [`memento.py`](Semana%2013/memento.py) | [`test_memento.py`](Semana%2013/test_memento.py) | [`UML_Memento.png`](Semana%2013/UML_Memento.png) |
| Observer | 14 | [`Patron Observer.md`](Semana%2014/Patron%20Observer.md) | [`observer.py`](Semana%2014/observer.py) | [`test_observer.py`](Semana%2014/test_observer.py) | [`UML_Observer.png`](Semana%2014/UML_Observer.png) |
| State | 14 | [`Patron State.md`](Semana%2014/Patron%20State.md) | [`state.py`](Semana%2014/state.py) | [`test_state.py`](Semana%2014/test_state.py) | [`UML_State.png`](Semana%2014/UML_State.png) |
| Visitor | 14 | [`Patron Visitor.md`](Semana%2014/Patron%20Visitor.md) | [`visitor.py`](Semana%2014/visitor.py) | [`test_visitor.py`](Semana%2014/test_visitor.py) | [`UML_Visitor.png`](Semana%2014/UML_Visitor.png) |
| Strategy | 15 | [`Patron Strategy.md`](Semana%2015/Patron%20Strategy.md) | [`strategy.py`](Semana%2015/strategy.py) | [`test_strategy.py`](Semana%2015/test_strategy.py) | [`UML_Strategy.png`](Semana%2015/UML_Strategy.png) |
| Template Method | 15 | [`Patron Template Method.md`](Semana%2015/Patron%20Template%20Method.md) | [`template_method.py`](Semana%2015/template_method.py) | [`test_template_method.py`](Semana%2015/test_template_method.py) | [`UML_TemplateMethod.png`](Semana%2015/UML_TemplateMethod.png) |

## Cómo ejecutar

```bash
# desde la raíz del repositorio
pip install -r requirements-dev.txt
python -m pytest
```

Opciones útiles:

```bash
python -m pytest "Documentacion/Semana 3"           # solo una semana
python -m pytest -k subasta                         # por palabra clave
python -m pytest -q                                 # salida compacta
python -m pytest -v                                 # detalle por caso (por defecto)
```

- Configuración en [`pytest.ini`](../pytest.ini).
- Cada carpeta de semana tiene su propio `conftest.py`, que añade esa carpeta al
  `sys.path`. El de [`Semana 2/`](Semana%202/conftest.py) además **reinicia el
  Singleton** (`SingletonMeta._instances`) antes y después de cada prueba, para
  que los casos sean independientes.

## Resultado esperado

```
Documentacion\Semana 2\test_singleton.py ..................              [  4%]
Documentacion\Semana 3\test_factory_method.py ................           [  7%]
Documentacion\Semana 4\test_abstract_factory.py ...........................[ 13%]
Documentacion\Semana 5\test_builder.py ..............................    [ 20%]
Documentacion\Semana 6\test_prototype.py ........................        [ 25%]
Documentacion\Semana 7\test_adapter.py .................                 [ 29%]
Documentacion\Semana 8\test_composite.py .....................           [ 33%]
Documentacion\Semana 8\test_decorator.py ........................        [ 38%]
Documentacion\Semana 9\test_bridge.py ..................                 [ 42%]
Documentacion\Semana 9\test_facade.py ............                       [ 45%]
Documentacion\Semana 10\test_flyweight.py .........                      [ 47%]
Documentacion\Semana 10\test_proxy.py ............                       [ 49%]
Documentacion\Semana 12\test_chain_of_responsibility.py .......................[ 54%]
Documentacion\Semana 12\test_command.py .................                [ 58%]
Documentacion\Semana 12\test_interpreter.py ..............................[ 65%]
Documentacion\Semana 13\test_iterator.py ..........................      [ 70%]
Documentacion\Semana 13\test_mediator.py ......................          [ 75%]
Documentacion\Semana 13\test_memento.py ..................               [ 79%]
Documentacion\Semana 14\test_observer.py ..................              [ 83%]
Documentacion\Semana 14\test_state.py .......................            [ 88%]
Documentacion\Semana 14\test_visitor.py ...............                  [ 91%]
Documentacion\Semana 15\test_strategy.py .......................         [ 96%]
Documentacion\Semana 15\test_template_method.py ...................      [100%]

462 passed
```

---

## Casos de prueba — Singleton

Verifica que `PlataformaEnergia` siempre devuelve la misma instancia y opera
sobre un único estado compartido, incluso bajo concurrencia.

| # | Caso | Qué valida |
|---|---|---|
| S-01 | `test_dos_instanciaciones_devuelven_el_mismo_objeto` | `PlataformaEnergia() is PlataformaEnergia()` |
| S-02 | `test_el_id_de_memoria_no_cambia` | Misma dirección de memoria en dos llamadas |
| S-03 | `test_solo_se_registra_una_instancia_en_la_metaclase` | `SingletonMeta._instances` contiene 1 sola entrada |
| S-04 | `test_init_se_ejecuta_una_sola_vez` | Una segunda "creación" no reinicializa el estado |
| S-05 | `test_los_cambios_en_una_referencia_se_ven_en_la_otra` | Estado compartido entre referencias distintas |
| S-06 | `test_registrar_usuario_es_idempotente` | Registrar el mismo id no duplica usuarios |
| S-07 | `test_multiples_hilos_obtienen_la_misma_instancia` | 20 hilos concurrentes → 1 sola instancia (Lock + doble verificación) |
| S-08 | `test_publicar_venta_crea_orden_con_tipo_correcto` | `Orden` de tipo `"venta"` añadida al libro |
| S-09 | `test_ids_de_orden_son_incrementales_y_unicos` | Contador de órdenes 1, 2, 3… sin repetir |
| S-10 | `test_empareja_compra_y_venta_al_precio_del_vendedor` | La subasta cierra al precio pedido por el vendedor |
| S-11 | `test_orden_parcialmente_ejecutada_permanece_con_el_saldo` | El excedente no vendido queda en el libro |
| S-12 | `test_no_hay_cruce_si_el_comprador_paga_menos_que_el_vendedor` | Sin transacción si no hay solape de precios |
| S-13 | `test_la_transaccion_queda_en_el_historial` | La operación cerrada se persiste en el historial |
| S-14 | `test_conectar_dispositivo_lo_registra_y_prepara_sus_lecturas` | Alta de dispositivo IoT + buffer de lecturas |
| S-15 | `test_enviar_lectura_a_dispositivo_no_registrado_lanza_error` | `ValueError` si el dispositivo no existe |
| S-16 | `test_simular_lecturas_agrega_n_valores` | `simular_lecturas(n=5)` añade 5 lecturas |
| S-17 | `test_prediccion_es_media_movil_de_la_ventana` | `predecir_siguiente_valor` = media de la ventana |
| S-18 | `test_prediccion_sin_lecturas_devuelve_none` | Devuelve `None` cuando no hay datos |

## Casos de prueba — Factory Method

Verifica que el código cliente nunca instancia clases concretas de dispositivo:
cada fábrica concreta decide qué producto crear y agregar un tipo nuevo no
obliga a modificar el código existente.

| # | Caso | Qué valida |
|---|---|---|
| F-01 | `test_no_se_puede_instanciar_el_producto_abstracto` | `DispositivoIoT` abstracto → `TypeError` |
| F-02 | `test_no_se_puede_instanciar_el_creador_abstracto` | `DispositivoIoTFactory` abstracto → `TypeError` |
| F-03 | `test_devuelve_la_fabrica_concreta_correcta` (x3) | `obtener_factory(tipo)` retorna la fábrica esperada |
| F-04 | `test_tipo_no_soportado_lanza_value_error_con_los_disponibles` | Tipo desconocido → `ValueError` con la lista de tipos válidos |
| F-05 | `test_crear_dispositivo_devuelve_la_subclase_esperada` (x3) | El Factory Method construye el producto concreto correcto y respeta la interfaz común |
| F-06 | `test_cada_fabrica_concreta_construye_su_propio_producto` | `PanelSolarFactory`→`PanelSolar`, etc. |
| F-07 | `test_registrar_devuelve_el_producto_creado` | `registrar()` retorna el producto del Factory Method |
| F-08 | `test_registrar_emite_traza_del_factory_method` | La lógica común del creador registra la traza `[Factory Method]` |
| F-09 | `test_panel_solar_solo_produce_energia` | Lectura del panel siempre en `[0.5, 4.0]` (producción) |
| F-10 | `test_bateria_puede_cargar_o_descargar` | Lectura de la batería en `[-2.5, 2.5]` (carga/descarga) |
| F-11 | `test_medidor_solo_registra_consumo` | Lectura del medidor siempre `<= 0` (demanda) |
| F-12 | `test_to_dict_incluye_el_tipo_concreto` | La serialización expone el `tipo` del producto concreto |

## Casos de prueba — Abstract Factory

Verifica que el código cliente (`ServicioNotificaciones`) nunca instancia
notificadores concretos: cada fábrica de canal crea la **familia completa** de
notificadores de ese canal (transacción + alerta IoT + reporte), todos coherentes
entre sí, y agregar un canal nuevo no obliga a modificar el código existente.

| # | Caso | Qué valida |
|---|---|---|
| A-01 | `test_no_se_puede_instanciar_la_fabrica_abstracta` | `CanalNotificacionFactory` abstracta → `TypeError` |
| A-02 | `test_no_se_pueden_instanciar_los_productos_abstractos` (x3) | Los tres productos abstractos → `TypeError` |
| A-03 | `test_devuelve_la_fabrica_de_canal_correcta` (x3) | `obtener_canal(nombre)` retorna la fábrica esperada y su `canal` coincide |
| A-04 | `test_canal_no_soportado_lanza_value_error_con_los_disponibles` | Canal desconocido → `ValueError` con la lista de canales válidos |
| A-05 | `test_crea_los_tres_miembros_de_la_familia` (x3) | Cada fábrica construye los tres notificadores con la interfaz común |
| A-06 | `test_los_notificadores_no_son_las_clases_abstractas` (x3) | Los productos devueltos son subclases concretas, no las ABC |
| A-07 | `test_todos_los_mensajes_salen_por_el_mismo_canal` (x3) | Los tres mensajes de un servicio llevan el mismo `canal` |
| A-08 | `test_no_se_pueden_mezclar_canales_en_una_misma_familia` | Un servicio nunca emite un mensaje de un canal ajeno |
| A-09 | `test_email_siempre_lleva_asunto_y_cuerpo_largo` | Toda la familia email lleva asunto y firma, sin `datos` |
| A-10 | `test_sms_no_lleva_asunto_y_respeta_el_limite_de_160` | Toda la familia SMS: sin asunto y `len(cuerpo) <= 160` |
| A-11 | `test_push_lleva_titulo_cuerpo_cortos_y_payload_estructurado` | Toda la familia push: título/cuerpo cortos + `datos["evento"]` |
| A-12 | `test_sms_recorta_los_textos_muy_largos` | El recorte del canal SMS se aplica aunque el texto sea enorme |
| A-13 | `test_construye_la_familia_una_sola_vez` | `ServicioNotificaciones` reutiliza los notificadores entre llamadas |
| A-14 | `test_transaccion_distingue_comprador_de_vendedor` | El notificador redacta según el `rol` del destinatario |
| A-15 | `test_alerta_iot_incluye_el_dispositivo_y_los_valores` | El payload de la alerta lleva `dispositivo_id`, `lectura`, `umbral` |
| A-16 | `test_reporte_expone_el_balance_en_el_payload` | El payload del reporte lleva `balance_kwh` y `transacciones` |
| A-17 | `test_se_puede_agregar_un_canal_sin_modificar_los_existentes` | Un `CanalWebhook` nuevo funciona con `ServicioNotificaciones` sin tocar nada (abierto/cerrado) |

## Casos de prueba — Builder

Verifica que el reporte energético se construye **paso a paso** mediante un
builder, que el mismo proceso de construcción produce **representaciones
distintas** (`dict`, objeto con secciones, `str`), que el `DirectorReportes`
encapsula las recetas sin conocer la representación, y que agregar un formato
nuevo no obliga a modificar el código existente.

| # | Caso | Qué valida |
|---|---|---|
| B-01 | `test_no_se_puede_instanciar_el_builder_abstracto` | `ReporteBuilder` abstracto → `TypeError` |
| B-02 | `test_devuelve_el_builder_del_formato_correcto` (x3) | `crear_builder(formato)` retorna el builder esperado y su `formato` coincide |
| B-03 | `test_registro_y_formatos_disponibles_coinciden` | `FORMATOS_DISPONIBLES` refleja el registro de builders |
| B-04 | `test_formato_no_soportado_lanza_value_error_con_los_disponibles` | Formato desconocido → `ValueError` con la lista de formatos válidos |
| B-05 | `test_reporte_completo_llama_todos_los_pasos_en_orden` | El Director llama `reiniciar` + los 6 pasos en el orden de la receta |
| B-06 | `test_reporte_ejecutivo_omite_desglose_y_prediccion` | La receta ejecutiva no invoca `desglose_dispositivos` ni `prediccion_consumo` |
| B-07 | `test_el_director_reinicia_el_builder_al_empezar_cada_receta` | Cada receta arranca con `reiniciar()`; dos recetas seguidas → 2 `reiniciar` |
| B-08 | `test_obtener_reporte_devuelve_el_tipo_propio_del_builder` (x3) | `resumen`→`dict`, `detallado`→`ReporteEnergetico`, `texto`→`str` |
| B-09 | `test_resumen_es_un_dict_plano_con_el_contrato_de_notificacion` | El `dict` del resumen expone `CLAVES_CONTRATO_NOTIFICACION` con tipos numéricos |
| B-10 | `test_detallado_es_un_objeto_con_secciones_tipadas` | `ReporteEnergetico` con secciones tituladas y sello `generado_en` |
| B-11 | `test_texto_es_una_cadena_no_vacia_con_los_datos_clave` | El `str` incluye el usuario y el balance calculado |
| B-12 | `test_dos_reportes_seguidos_no_se_contaminan` | `reiniciar` aísla dos reportes consecutivos del mismo builder |
| B-13 | `test_reiniciar_explicito_vacia_el_reporte_en_construccion` | `reiniciar()` deja el builder sin secciones ni encabezado |
| B-14 | `test_reporte_completo_incluye_las_secciones_en_orden` | Orden: Balance → Desglose → Historial → Predicción |
| B-15 | `test_reporte_ejecutivo_no_incluye_desglose_ni_prediccion` | Ejecutivo = Balance + Historial únicamente |
| B-16 | `test_reporte_para_factura_lleva_historial_y_balance_sin_prediccion` | Factura = Historial + Balance |
| B-17 | `test_una_misma_receta_sirve_para_todas_las_representaciones` (x3) | `reporte_para_factura` funciona con los tres builders |
| B-18 | `test_el_balance_es_produccion_menos_consumo` | `balance_kwh == produccion - consumo` en el resumen y en la sección detallada |
| B-19 | `test_el_resumen_cuenta_las_operaciones` | `transacciones` = número de filas del historial |
| B-20 | `test_el_desglose_separa_produccion_y_consumo_por_dispositivo` | El desglose separa kWh producidos y consumidos por dispositivo |
| B-21 | `test_los_datos_vacios_no_rompen_ningun_builder` | Un `DatosReporte` vacío se construye en los tres formatos sin error |
| B-22 | `test_cada_paso_devuelve_el_builder_para_encadenar` | Cada paso devuelve `self` (interfaz fluida) |
| B-23 | `test_encadenado_a_mano_equivale_a_la_receta_del_director` | Encadenar los pasos a mano == `DirectorReportes.reporte_ejecutivo` |
| B-24 | `test_se_puede_agregar_un_builder_sin_modificar_los_existentes` | Un `ReporteMarkdownBuilder` nuevo funciona con el `DirectorReportes` sin tocar nada (abierto/cerrado) |

## Casos de prueba — Prototype

Verifica que clonar un dispositivo IoT ya calibrado preserva su configuración
(tipo, umbrales, notas) mediante copia PROFUNDA (sin compartir estado mutable con
el original ni entre clones), que se pueden ajustar campos puntuales al clonar, y
que el `RegistroPlantillas` resuelve plantillas por nombre con el mismo contrato
que las demás fábricas del proyecto.

| # | Caso | Qué valida |
|---|---|---|
| P-01 | `test_dispositivo_implementa_la_interfaz_prototipo` | `DispositivoIoT` implementa `PrototipoDispositivo` |
| P-02 | `test_el_clon_es_un_objeto_distinto_del_original` | `clonar()` devuelve una instancia nueva, no la misma referencia |
| P-03 | `test_el_clon_tiene_el_id_nuevo` / `test_el_original_conserva_su_id` | El `id` cambia en el clon y no se altera en el original |
| P-04 | `test_sin_nuevo_usuario_el_clon_hereda_el_usuario_del_original` / `test_con_nuevo_usuario_el_clon_queda_a_nombre_de_ese_usuario` | `usuario_id` es opcional al clonar |
| P-05 | `test_el_clon_conserva_el_tipo` | El tipo de dispositivo se preserva |
| P-06 | `test_el_clon_conserva_los_umbrales_calibrados` | `umbral_min`/`umbral_max` calibrados se preservan |
| P-07 | `test_el_clon_conserva_las_notas_de_calibracion` | Las notas de calibración se preservan |
| P-08 | `test_las_notas_del_clon_no_son_el_mismo_objeto_lista` | La lista de notas del clon es un objeto distinto (copia profunda) |
| P-09 | `test_modificar_las_notas_del_clon_no_afecta_al_original` | Cambios en el clon no se filtran al original |
| P-10 | `test_dos_clones_del_mismo_original_no_comparten_las_notas` | Dos clones del mismo original no comparten la lista de notas |
| P-11 | `test_modificar_un_umbral_del_clon_no_afecta_al_original` | Los campos escalares también son independientes tras clonar |
| P-12 | `test_se_puede_ajustar_un_umbral_al_clonar` / `test_el_override_no_afecta_al_original` | `clonar(**cambios)` sobreescribe campos puntuales sin tocar el original |
| P-13 | `test_los_campos_no_sobrescritos_mantienen_el_valor_clonado` | Un override parcial no borra el resto de la configuración clonada |
| P-14 | `test_override_de_un_campo_inexistente_lanza_value_error` | Un campo inválido en `**cambios` lanza `ValueError` |
| P-15 | `test_plantilla_registrada_aparece_en_las_disponibles` | `RegistroPlantillas.plantillas_disponibles` refleja lo registrado |
| P-16 | `test_crear_desde_plantilla_devuelve_un_clon_configurado` | `crear_desde_plantilla` clona con la configuración de la plantilla |
| P-17 | `test_crear_desde_plantilla_admite_overrides` | `crear_desde_plantilla` acepta `**cambios` igual que `clonar()` |
| P-18 | `test_plantilla_inexistente_lanza_value_error_con_las_disponibles` | Plantilla desconocida → `ValueError` con las disponibles |
| P-19 | `test_registrar_una_plantilla_guarda_una_copia_no_la_referencia` | Modificar el original tras registrarlo no altera la plantilla guardada |
| P-20 | `test_dos_plantillas_distintas_producen_clones_independientes` | Dos plantillas registradas producen clones del tipo correcto cada una |

## Casos de prueba — Adapter

Verifica que la plataforma puede cobrar con distintas pasarelas externas de
interfaz incompatible (Stripe, PayU) programando solo contra `PasarelaPago`,
que cada adaptador traduce correctamente la llamada al SDK concreto y su
respuesta al contrato uniforme `ResultadoPago`, y que el registro de
pasarelas resuelve por nombre con el mismo contrato que las demás fábricas
del proyecto.

| # | Caso | Qué valida |
|---|---|---|
| AD-01 | `test_adaptador_stripe_implementa_pasarela_pago` / `test_adaptador_payu_implementa_pasarela_pago` | Ambos adaptadores implementan la interfaz `PasarelaPago` |
| AD-02 | `test_no_se_puede_instanciar_la_interfaz_abstracta` | `PasarelaPago` abstracta → `TypeError` |
| AD-03 | `test_ambos_adaptadores_devuelven_resultadopago` | Los dos adaptadores devuelven el mismo objeto de valor `ResultadoPago` |
| AD-04 | `test_convierte_el_monto_a_centavos_para_el_sdk` | `AdaptadorStripe` traduce el monto a centavos antes de llamar al SDK |
| AD-05 | `test_marca_exitoso_cuando_el_sdk_confirma_el_cargo` | El resultado queda `exitoso=True` cuando Stripe confirma el cargo |
| AD-06 | `test_expone_el_id_de_transaccion_del_sdk` | El `id_transaccion_externa` viene del `StripeCharge` real (`ch_...`) |
| AD-07 | `test_identifica_la_pasarela_como_stripe` | El resultado indica `pasarela="stripe"` |
| AD-08 | `test_envia_el_monto_en_pesos_sin_convertir` | `AdaptadorPayU` no convierte el monto (a diferencia de Stripe) |
| AD-09 | `test_marca_exitoso_cuando_el_sdk_aprueba` | El resultado queda `exitoso=True` cuando PayU aprueba |
| AD-10 | `test_expone_el_id_de_orden_del_sdk` | El `id_transaccion_externa` viene del `ordenId` de PayU (`PAYU-...`) |
| AD-11 | `test_identifica_la_pasarela_como_payu` | El resultado indica `pasarela="payu"` |
| AD-12 | `test_marca_no_exitoso_si_el_sdk_rechaza` | Un estado distinto de `APPROVED` en PayU se traduce a `exitoso=False` |
| AD-13 | `test_devuelve_el_adaptador_correcto_por_nombre` | `obtener_pasarela(nombre)` retorna el adaptador esperado |
| AD-14 | `test_pasarela_no_soportada_lanza_value_error_con_las_disponibles` | Pasarela desconocida → `ValueError` con las disponibles |
| AD-15 | `test_pasarelas_disponibles_coincide_con_el_registro` | `PASARELAS_DISPONIBLES` refleja el registro de adaptadores |
| AD-16 | `test_se_puede_agregar_una_pasarela_sin_modificar_las_existentes` | Un `AdaptadorFalso` nuevo funciona con la interfaz `PasarelaPago` sin tocar nada (abierto/cerrado) |

## Casos de prueba — Composite

Verifica que hojas (dispositivos) y grupos (hogar, edificio, comunidad)
comparten la interfaz `NodoEnergetico`, que cada grupo resuelve
producción/consumo/balance delegando recursivamente en sus hijos a cualquier
profundidad, que el cliente puede tratar igual a una hoja y a un grupo, y que
la estructura se protege de ciclos y de hijos duplicados.

| # | Caso | Qué valida |
|---|---|---|
| CO-01 | `test_no_se_puede_instanciar_el_componente_abstracto` | `NodoEnergetico` abstracto → `TypeError` |
| CO-02 | `test_hoja_y_grupo_implementan_nodo_energetico` | `DispositivoHoja` y `GrupoEnergetico` implementan la interfaz común |
| CO-03 | `test_el_cliente_trata_igual_a_una_hoja_y_a_un_grupo` | La misma función cliente funciona sobre una hoja y sobre un grupo |
| CO-04 | `test_produccion_suma_solo_lecturas_positivas` | La hoja cuenta como producción solo las lecturas positivas |
| CO-05 | `test_consumo_suma_el_valor_absoluto_de_las_negativas` | La hoja cuenta como consumo el valor absoluto de las negativas |
| CO-06 | `test_hoja_sin_lecturas_tiene_todo_en_cero` | Una hoja sin lecturas da `0.0` en todo |
| CO-07 | `test_una_hoja_cuenta_como_un_dispositivo` | `cantidad_dispositivos()` de una hoja = 1 |
| CO-08 | `test_una_hoja_no_admite_operaciones_de_hijos` | `agregar`/`eliminar`/`obtener_hijo` en una hoja → `TypeError` (variante transparente) |
| CO-09 | `test_grupo_vacio_tiene_todo_en_cero` | Un grupo sin hijos da `0.0` y 0 dispositivos |
| CO-10 | `test_el_grupo_suma_a_sus_hijos_directos` | El grupo suma la producción/consumo de sus hijos |
| CO-11 | `test_la_recursion_llega_a_cualquier_profundidad` | Comunidad → Edificio → Apto → hojas + Comunidad → Casa → hoja (profundidad variable) |
| CO-12 | `test_cantidad_de_dispositivos_cuenta_solo_las_hojas` | Los grupos no cuentan como dispositivos |
| CO-13 | `test_eliminar_un_hijo_actualiza_los_totales_de_los_ancestros` | Quitar una hoja se refleja en todos los niveles superiores |
| CO-14 | `test_eliminar_un_nodo_ajeno_lanza_value_error` | Eliminar un nodo que no es hijo → `ValueError` |
| CO-15 | `test_obtener_hijo_devuelve_el_hijo_por_indice` | `obtener_hijo(i)` devuelve el hijo correcto |
| CO-16 | `test_promedio_se_calcula_con_los_totales_no_promediando_promedios` | Promedio = balance total / dispositivos totales |
| CO-17 | `test_to_dict_refleja_el_arbol_anidado` | La serialización conserva el árbol completo |
| CO-18 | `test_un_grupo_no_puede_agregarse_a_si_mismo` | Autorreferencia → `ValueError` (ciclo) |
| CO-19 | `test_no_se_puede_agregar_un_ancestro_como_hijo` | Agregar un ancestro → `ValueError` (ciclo) |
| CO-20 | `test_no_se_puede_agregar_dos_veces_el_mismo_hijo` | Hijo duplicado → `ValueError` |
| CO-21 | `test_se_puede_agregar_un_tipo_de_hoja_sin_modificar_el_composite` | Una `EstacionCarga` nueva funciona dentro de un grupo sin tocar nada (abierto/cerrado) |

## Casos de prueba — Decorator

Verifica que cada ajuste de precio envuelve a otro `CostoEnergia` compartiendo
su interfaz, que delega en el componente y añade su propia capa, que los
ajustes se apilan en tiempo de ejecución en cualquier combinación sin modificar
el objeto base, que el orden de aplicación importa, y que el registro resuelve
los ajustes por nombre con el mismo contrato que las demás fábricas del proyecto.

| # | Caso | Qué valida |
|---|---|---|
| D-01 | `test_no_se_puede_instanciar_el_componente_abstracto` | `CostoEnergia` abstracto → `TypeError` |
| D-02 | `test_base_y_decoradores_implementan_costo_energia` | Base y decoradores comparten la interfaz |
| D-03 | `test_el_decorador_base_solo_delega` | `AjusteCosto` sin capa propia devuelve el mismo total |
| D-04 | `test_total_es_cantidad_por_precio` | `CostoBase` = `cantidad_kwh x precio_kwh` |
| D-05 | `test_desglose_tiene_una_sola_linea` | El costo base tiene una sola línea de desglose |
| D-06 | `test_cada_ajuste_modifica_el_total` (x5) | Cada decorador concreto aplica su valor sobre $2.00 |
| D-07 | `test_cada_ajuste_agrega_una_linea_al_desglose` | Cada capa agrega su línea al desglose |
| D-08 | `test_los_ajustes_se_apilan` | Renovable → hora pico → comisión: 2.00 → 1.80 → 2.07 → 2.17 |
| D-09 | `test_el_desglose_sigue_el_orden_de_envoltura` | Las líneas salen en el orden en que se envolvió |
| D-10 | `test_el_ultimo_acumulado_coincide_con_el_total` | El acumulado final del desglose = `total()` |
| D-11 | `test_decorar_no_modifica_el_objeto_base` | El `CostoBase` no cambia al ser decorado |
| D-12 | `test_el_mismo_ajuste_se_puede_aplicar_dos_veces` | Un decorador puede repetirse en la cadena |
| D-13 | `test_el_decorado_no_es_el_objeto_base` | Desventaja "identidad del objeto": el decorado no es el base, pero lo referencia |
| D-14 | `test_el_orden_de_los_ajustes_importa` | `uso_red → renovable` ≠ `renovable → uso_red` |
| D-15 | `test_cinco_clases_cubren_las_32_combinaciones` | 5 decoradores generan las 2⁵ = 32 combinaciones sin subclases |
| D-16 | `test_devuelve_la_clase_decoradora_por_nombre` | `obtener_ajuste(nombre)` retorna el decorador esperado |
| D-17 | `test_ajuste_no_soportado_lanza_value_error_con_los_disponibles` | Ajuste desconocido → `ValueError` con los disponibles |
| D-18 | `test_ajustes_disponibles_coincide_con_el_registro` | `AJUSTES_DISPONIBLES` refleja el registro |
| D-19 | `test_sin_ajustes_devuelve_el_mismo_costo_base` | `aplicar_ajustes(base, [])` devuelve el mismo objeto |
| D-20 | `test_se_puede_agregar_un_ajuste_sin_modificar_los_existentes` | Un `SubsidioEstrato` nuevo se apila con los existentes sin tocar nada (abierto/cerrado) |

## Casos de prueba — Bridge

Verifica que `SincronizadorDispositivo` (Abstraction) se combina con
cualquier `ProtocoloLectura` (Implementor) sin conocer su clase concreta,
que `SincronizadorConReintentos` (RefinedAbstraction) reintenta ante fallas
de comunicación independientemente del protocolo que tenga detrás, y que el
registro de protocolos resuelve por nombre con el mismo contrato que las
demás fábricas del proyecto.

| # | Caso | Qué valida |
|---|---|---|
| BR-01 | `test_sincronizador_funciona_con_protocolo_http` / `_mqtt` / `_simulado` | La Abstraction funciona igual con cualquier Implementor |
| BR-02 | `test_el_mismo_sincronizador_puede_cambiar_de_protocolo_en_tiempo_de_ejecucion` | El protocolo se puede sustituir sin crear otro Sincronizador |
| BR-03 | `test_no_se_puede_instanciar_el_implementor_abstracto` | `ProtocoloLectura` abstracto → `TypeError` |
| BR-04 | `test_protocolo_http_lanza_connection_error_si_no_hay_dato` / `_mqtt_...` | Un protocolo sin dato configurado falla con `ConnectionError` |
| BR-05 | `test_protocolo_simulado_devuelve_valor_por_defecto_si_no_esta_configurado` | `ProtocoloSimulado` tiene un valor por defecto |
| BR-06 | `test_cada_protocolo_expone_su_nombre` | Cada Implementor concreto expone su `nombre` |
| BR-07 | `test_devuelve_la_lectura_si_el_protocolo_no_falla` | Sin fallas, `SincronizadorConReintentos` usa 1 solo intento |
| BR-08 | `test_reintenta_tras_una_falla_y_termina_devolviendo_el_valor` | Reintenta tras fallas y devuelve el valor en cuanto responde |
| BR-09 | `test_agota_los_intentos_y_propaga_el_error` | Se agotan los intentos → se propaga el último `ConnectionError` |
| BR-10 | `test_sin_reintentos_una_falla_se_propaga_de_inmediato` | `SincronizadorDispositivo` (sin reintentos) no reintenta |
| BR-11 | `test_el_reintento_funciona_igual_con_cualquier_protocolo` | El reintento es independiente del Implementor concreto |
| BR-12 | `test_devuelve_el_protocolo_correcto_por_nombre` | `obtener_protocolo(nombre)` retorna el Implementor esperado |
| BR-13 | `test_protocolo_no_soportado_lanza_value_error_con_los_disponibles` | Protocolo desconocido → `ValueError` con los disponibles |
| BR-14 | `test_protocolos_disponibles_coincide_con_el_registro` | `PROTOCOLOS_DISPONIBLES` refleja el registro |
| BR-15 | `test_se_puede_agregar_un_protocolo_sin_modificar_los_existentes` | Un `ProtocoloFalso` nuevo funciona con la Abstraction sin tocar nada (abierto/cerrado) |

## Casos de prueba — Facade

Verifica que `OnboardingDispositivo` coordina los tres subsistemas (registro,
simulación de lecturas y notificaciones) en el orden correcto y en una sola
llamada, que el resultado consolida la información de los tres, y que los
subsistemas se pueden seguir usando por separado sin pasar por la fachada.

| # | Caso | Qué valida |
|---|---|---|
| FA-01 | `test_conectar_y_activar_registra_el_dispositivo` | La fachada registra el dispositivo con sus datos |
| FA-02 | `test_conectar_y_activar_simula_las_lecturas_pedidas` | Simula exactamente las lecturas pedidas |
| FA-03 | `test_conectar_y_activar_deja_un_aviso_en_la_bandeja` | Deja un aviso de bienvenida en la bandeja |
| FA-04 | `test_el_dispositivo_queda_registrado_en_el_subsistema_de_registro` | El subsistema de registro queda consistente tras la llamada |
| FA-05 | `test_la_notificacion_queda_en_la_bandeja_del_usuario_correcto` | El aviso llega solo al usuario correcto |
| FA-06 | `test_dos_altas_seguidas_no_se_mezclan` | Dos altas seguidas no contaminan sus datos |
| FA-07 | `test_registro_dispositivos_funciona_sin_la_fachada` | El subsistema de registro se puede usar solo |
| FA-08 | `test_simulador_lecturas_funciona_sin_la_fachada` | El subsistema de lecturas se puede usar solo |
| FA-09 | `test_servicio_notificaciones_funciona_sin_la_fachada` | El subsistema de notificaciones se puede usar solo |
| FA-10 | `test_la_fachada_acepta_subsistemas_inyectados` | La fachada acepta subsistemas externos por constructor |
| FA-11 | `test_dos_fachadas_no_comparten_estado` | Dos instancias de la fachada no comparten subsistemas |
| FA-12 | `test_simular_sin_pedir_lecturas_no_agrega_ninguna` | `n_lecturas=0` no agrega lecturas |

## Casos de prueba — Flyweight

Verifica que `FabricaFichasDispositivo` devuelve la MISMA instancia de
`FichaTipoDispositivo` para un mismo tipo (identidad, no solo igualdad), que
el contenido de la ficha es el correcto y es inmutable, y que el registro de
tipos es el punto único de verdad (cada fábrica mantiene su propia caché).

| # | Caso | Qué valida |
|---|---|---|
| FL-01 | `test_dos_consultas_del_mismo_tipo_devuelven_la_misma_instancia` | Misma instancia (`is`) para el mismo tipo |
| FL-02 | `test_tipos_distintos_devuelven_instancias_distintas` | Tipos distintos → fichas distintas |
| FL-03 | `test_muchos_dispositivos_del_mismo_tipo_comparten_una_sola_ficha` | 50 consultas del mismo tipo crean 1 sola ficha |
| FL-04 | `test_la_ficha_trae_los_umbrales_del_tipo` | La ficha incluye los umbrales correctos del tipo |
| FL-05 | `test_la_ficha_es_inmutable` | No se puede modificar un campo de la ficha |
| FL-06 | `test_to_dict_expone_todos_los_campos` | `to_dict()` expone los 7 campos esperados |
| FL-07 | `test_tipo_no_soportado_lanza_value_error_con_los_disponibles` | Tipo desconocido → `ValueError` con los disponibles |
| FL-08 | `test_tipos_disponibles_coincide_con_el_catalogo` | `tipos_disponibles` refleja el catálogo |
| FL-09 | `test_cada_fabrica_tiene_su_propia_cache` | Dos fábricas distintas no comparten instancias (sí valores) |

## Casos de prueba — Proxy

Verifica que `ReporteProxy` rechaza solicitudes de un reporte ajeno
(Protection), que reutiliza un reporte reciente en vez de reconstruirlo
(Caching), que cada intento queda auditado (Logging), y que el proxy y el
objeto real comparten la misma interfaz `GeneradorReportes`.

| # | Caso | Qué valida |
|---|---|---|
| PX-01 | `test_el_dueno_puede_pedir_su_propio_reporte` | El propio usuario obtiene su reporte |
| PX-02 | `test_otro_usuario_no_puede_pedir_un_reporte_ajeno` | Otro usuario → `PermissionError` |
| PX-03 | `test_el_intento_denegado_no_llega_al_objeto_real` | Un intento denegado no invoca al RealSubject |
| PX-04 | `test_la_segunda_solicitud_identica_no_reconstruye_el_reporte` | Segunda solicitud idéntica → servida desde caché |
| PX-05 | `test_formatos_distintos_no_comparten_cache` | Formatos distintos no comparten entrada de caché |
| PX-06 | `test_usuarios_distintos_no_comparten_cache` | Usuarios distintos no comparten entrada de caché |
| PX-07 | `test_cache_vencida_reconstruye_el_reporte` | Con `ttl_segundos=0`, siempre reconstruye |
| PX-08 | `test_cada_solicitud_queda_registrada` | Cada solicitud exitosa queda en `auditoria` |
| PX-09 | `test_la_denegacion_tambien_queda_registrada` | Una denegación también queda en `auditoria` |
| PX-10 | `test_el_acierto_de_cache_queda_registrado_distinto_de_generado` | El resultado distingue `generado` de `cache` |
| PX-11 | `test_el_proxy_y_el_objeto_real_implementan_el_mismo_subject` | Proxy y RealSubject son ambos `GeneradorReportes` |
| PX-12 | `test_no_se_puede_instanciar_el_subject_abstracto` | `GeneradorReportes` abstracto → `TypeError` |

## Casos de prueba — Chain of Responsibility

Verifica que la solicitud recorre los eslabones en el orden en que se enlazaron;
que cada eslabón revisa una sola cosa y, si no se cumple, rechaza la orden y
detiene la cadena; que una orden válida llega al final revisada por todos; y que
la cadena se arma, se reordena o se extiende sin tocar al cliente que publica.

| # | Caso | Qué valida |
|---|---|---|
| CR-01 | `test_usuario_registrado_deja_pasar` | Usuario registrado deja pasar |
| CR-02 | `test_usuario_no_registrado_se_rechaza` | Usuario no registrado se rechaza |
| CR-03 | `test_datos_basicos_invalidos` | Datos básicos inválidos (parametrizado) |
| CR-04 | `test_precio_dentro_del_rango_pasa` | Precio dentro del rango pasa (parametrizado) |
| CR-05 | `test_precio_fuera_del_rango_se_rechaza` | Precio fuera del rango se rechaza (parametrizado) |
| CR-06 | `test_sin_precio_de_referencia_no_limita` | Sin precio de referencia no limita |
| CR-07 | `test_limite_de_ordenes_abiertas` | Límite de órdenes abiertas |
| CR-08 | `test_rechazo_es_value_error` | El rechazo es un `ValueError` |
| CR-09 | `test_enlazar_devuelve_el_siguiente` | Enlazar devuelve el siguiente |
| CR-10 | `test_orden_de_los_eslabones` | Orden de los eslabones |
| CR-11 | `test_una_orden_valida_recorre_todos_en_orden` | Una orden válida recorre todos en orden |
| CR-12 | `test_el_rechazo_detiene_la_cadena` | El rechazo detiene la cadena |
| CR-13 | `test_el_primer_eslabon_que_falla_es_el_que_responde` | El primer eslabón que falla es el que responde |
| CR-14 | `test_una_orden_rechazada_no_se_publica` | Una orden rechazada no se publica |
| CR-15 | `test_el_limite_cuenta_las_ordenes_publicadas` | El límite cuenta las órdenes publicadas |
| CR-16 | `test_reordenar_la_cadena_cambia_quien_responde` | Reordenar la cadena cambia quién responde |
| CR-17 | `test_un_eslabon_nuevo_se_agrega_sin_tocar_los_demas` | Un eslabón nuevo se agrega sin tocar los demás |
| CR-18 | `test_eslabon_base_sin_revision_solo_deja_pasar` | Eslabón base sin revisión solo deja pasar |

## Casos de prueba — Command

Verifica que cada operación del mercado es un objeto con `ejecutar` y `deshacer`;
que el gestor (Invoker) programa operaciones en una cola, las ejecuta en lote,
lleva un historial y deshace la última sin llamar al mercado directamente; y que
un comando que falla no entra al historial ni detiene al resto del lote.

| # | Caso | Qué valida |
|---|---|---|
| CM-01 | `test_crear_el_comando_no_ejecuta_nada` | Crear el comando no ejecuta nada |
| CM-02 | `test_publicar_venta_y_deshacer` | Publicar venta y deshacer |
| CM-03 | `test_publicar_compra` | Publicar compra |
| CM-04 | `test_cancelar_y_deshacer_reabre_la_orden` | Cancelar y deshacer reabre la orden |
| CM-05 | `test_descripcion_legible` | Descripción legible |
| CM-06 | `test_la_interfaz_no_se_puede_instanciar` | La interfaz no se puede instanciar |
| CM-07 | `test_cancelar_invalido` | Cancelar inválido (parametrizado) |
| CM-08 | `test_programar_no_ejecuta` | Programar no ejecuta |
| CM-09 | `test_ejecutar_pendientes_en_orden` | Ejecutar pendientes en orden |
| CM-10 | `test_un_fallo_no_detiene_el_lote_ni_entra_al_historial` | Un fallo no detiene el lote ni entra al historial |
| CM-11 | `test_deshacer_revierte_en_orden_inverso` | Deshacer revierte en orden inverso |
| CM-12 | `test_deshacer_sin_historial_falla` | Deshacer sin historial falla |
| CM-13 | `test_si_deshacer_falla_el_comando_sigue_en_el_historial` | Si deshacer falla, el comando sigue en el historial |
| CM-14 | `test_descartar_pendientes` | Descartar pendientes |
| CM-15 | `test_el_registro_guarda_todo_lo_que_paso` | El registro guarda todo lo que pasó |
| CM-16 | `test_el_gestor_funciona_con_cualquier_comando` | El gestor funciona con cualquier comando |

## Casos de prueba — Interpreter

Verifica que cada expresión de la gramática (número, variable, comparación, y, o,
no) se interpreta sobre el contexto del hogar; que el parser respeta la
precedencia y los paréntesis al armar el árbol sintáctico; que una regla escrita
como texto se evalúa con los datos reales; y que un texto fuera de la gramática
se rechaza con un error de sintaxis.

| # | Caso | Qué valida |
|---|---|---|
| IN-01 | `test_numero_y_variable` | Número y variable |
| IN-02 | `test_variable_ausente_en_el_contexto` | Variable ausente en el contexto |
| IN-03 | `test_comparaciones` | Comparaciones (parametrizado) |
| IN-04 | `test_y_o_no` | Conectores `y`, `o` y `no` |
| IN-05 | `test_la_expresion_abstracta_no_se_instancia` | La expresión abstracta no se instancia |
| IN-06 | `test_el_arbol_se_puede_armar_a_mano` | El árbol se puede armar a mano |
| IN-07 | `test_regla_simple` | Regla simple |
| IN-08 | `test_y_tiene_mas_precedencia_que_o` | `y` tiene más precedencia que `o` |
| IN-09 | `test_los_parentesis_cambian_la_precedencia` | Los paréntesis cambian la precedencia |
| IN-10 | `test_no_se_aplica_al_factor_siguiente` | `no` se aplica al factor siguiente |
| IN-11 | `test_decimales_con_coma_signo_y_mayusculas` | Decimales con coma, signo y mayúsculas |
| IN-12 | `test_texto_reconstruye_la_regla` | Texto reconstruye la regla |
| IN-13 | `test_errores_de_sintaxis` | Errores de sintaxis (parametrizado) |
| IN-14 | `test_evaluar_reglas` | Evaluar reglas (parametrizado) |
| IN-15 | `test_la_misma_regla_con_otro_contexto` | La misma regla con otro contexto |
| IN-16 | `test_todas_las_acciones_son_validas` | Todas las acciones son válidas |

## Casos de prueba — Iterator

Verifica que el libro de órdenes (Aggregate) entrega recorridos intercambiables
sin exponer sus listas: por llegada, por prioridad precio-tiempo (ventas baratas
primero, compras caras primero, empate por llegada) y filtrado; que todos cumplen
la misma interfaz y el protocolo de Python, se pueden reiniciar y trabajan sobre
una instantánea del libro.

| # | Caso | Qué valida |
|---|---|---|
| IT-01 | `test_por_llegada_respeta_el_orden_de_publicacion` | Por llegada respeta el orden de publicación |
| IT-02 | `test_por_llegada_de_un_solo_tipo` | Por llegada de un solo tipo |
| IT-03 | `test_ventas_por_prioridad_mas_baratas_primero` | Ventas por prioridad más baratas primero |
| IT-04 | `test_compras_por_prioridad_mas_caras_primero` | Compras por prioridad más caras primero |
| IT-05 | `test_a_igual_precio_gana_la_que_llego_antes` | A igual precio gana la que llegó antes |
| IT-06 | `test_la_coleccion_es_iterable_directamente` | La colección es iterable directamente |
| IT-07 | `test_libro_vacio_no_entrega_nada` | Libro vacío no entrega nada |
| IT-08 | `test_ordenes_de_un_usuario` | Órdenes de un usuario |
| IT-09 | `test_usuario_sin_ordenes` | Usuario sin órdenes |
| IT-10 | `test_negociables_omite_las_cerradas_y_conserva_la_prioridad` | Negociables omite las cerradas y conserva la prioridad |
| IT-11 | `test_el_filtro_envuelve_cualquier_iterador` | El filtro envuelve cualquier iterador |
| IT-12 | `test_tiene_siguiente_no_consume_elementos` | Tiene siguiente no consume elementos |
| IT-13 | `test_todos_cumplen_la_interfaz_comun` | Todos cumplen la interfaz común (parametrizado) |
| IT-14 | `test_tipos_concretos_segun_el_recorrido` | Tipos concretos según el recorrido |
| IT-15 | `test_siguiente_al_final_lanza_stop_iteration` | Siguiente al final lanza `StopIteration` |
| IT-16 | `test_reiniciar_vuelve_al_principio` | Reiniciar vuelve al principio (parametrizado) |
| IT-17 | `test_reiniciar_un_filtrado` | Reiniciar un filtrado |
| IT-18 | `test_dos_iteradores_son_independientes` | Dos iteradores son independientes |
| IT-19 | `test_publicar_durante_el_recorrido_no_altera_la_instantanea` | Publicar durante el recorrido no altera la instantánea |
| IT-20 | `test_recorrer_no_modifica_el_libro` | Recorrer no modifica el libro |
| IT-21 | `test_recorrido_desconocido` | Recorrido desconocido |
| IT-22 | `test_prioridad_exige_tipo` | Prioridad exige tipo |
| IT-23 | `test_tipo_de_orden_desconocido` | Tipo de orden desconocido |

## Casos de prueba — Mediator

Verifica que los componentes del hogar solo hablan con la central; que la central
balancea cada intervalo cuando tiene la lectura del panel y la del medidor; que el
excedente carga la batería y el resto se vende (o se vierte); que el déficit
descarga la batería sin romper la reserva y el faltante se compra.

| # | Caso | Qué valida |
|---|---|---|
| ME-01 | `test_la_central_es_un_mediador` | La central es un mediador |
| ME-02 | `test_la_central_se_registra_en_cada_componente` | La central se registra en cada componente |
| ME-03 | `test_ningun_componente_referencia_a_otro` | Ningún componente referencia a otro |
| ME-04 | `test_un_componente_sin_central_no_puede_reportar` | Un componente sin central no puede reportar |
| ME-05 | `test_evento_desconocido_se_rechaza` | Evento desconocido se rechaza |
| ME-06 | `test_solo_el_panel_no_dispara_el_balance` | Solo el panel no dispara el balance |
| ME-07 | `test_el_orden_de_las_lecturas_no_importa` | El orden de las lecturas no importa |
| ME-08 | `test_excedente_que_cabe_en_la_bateria_no_se_vende` | Excedente que cabe en la batería no se vende |
| ME-09 | `test_lo_que_no_cabe_se_vende_al_precio_configurado` | Lo que no cabe se vende al precio configurado |
| ME-10 | `test_si_el_hogar_no_vende_el_resto_se_vierte` | Si el hogar no vende el resto se vierte |
| ME-11 | `test_sin_bateria_todo_el_excedente_va_al_mercado` | Sin batería todo el excedente va al mercado |
| ME-12 | `test_deficit_cubierto_por_la_bateria` | Déficit cubierto por la batería |
| ME-13 | `test_la_bateria_nunca_baja_de_la_reserva` | La batería nunca baja de la reserva |
| ME-14 | `test_bateria_bajo_la_reserva_no_entrega_nada` | Batería bajo la reserva no entrega nada |
| ME-15 | `test_empate_no_mueve_energia` | Empate no mueve energía |
| ME-16 | `test_decimales_sin_residuos` | Decimales sin residuos |
| ME-17 | `test_cada_intervalo_se_balancea_por_separado` | Cada intervalo se balancea por separado |
| ME-18 | `test_cambiar_las_reglas_cambia_la_decision_sin_tocar_componentes` | Cambiar las reglas cambia la decisión sin tocar componentes |
| ME-19 | `test_el_registro_explica_cada_decision` | El registro explica cada decisión |
| ME-20 | `test_lecturas_negativas_se_rechazan` | Lecturas negativas se rechazan (parametrizado) |
| ME-21 | `test_bateria_con_carga_invalida` | Batería con carga inválida |

## Casos de prueba — Memento

Verifica que la configuración del hogar (Originator) se guarda y restaura con
mementos inmutables; que el historial (Caretaker) deshace y rehace sin conocer su
contenido; que un cambio inválido no altera nada ni deja respaldo; que un cambio
nuevo invalida el rehacer y que se respeta el límite de versiones.

| # | Caso | Qué valida |
|---|---|---|
| MM-01 | `test_guardar_y_restaurar` | Guardar y restaurar |
| MM-02 | `test_el_memento_es_inmutable` | El memento es inmutable |
| MM-03 | `test_cambios_posteriores_no_alteran_el_memento` | Cambios posteriores no alteran el memento |
| MM-04 | `test_el_memento_solo_muestra_metadatos` | El memento solo muestra metadatos |
| MM-05 | `test_actualizacion_invalida_no_cambia_nada` | Actualización inválida no cambia nada |
| MM-06 | `test_campo_desconocido` | Campo desconocido |
| MM-07 | `test_configuracion_inicial_invalida` | Configuración inicial inválida |
| MM-08 | `test_deshacer_vuelve_a_la_version_anterior` | Deshacer vuelve a la versión anterior |
| MM-09 | `test_deshacer_varias_veces` | Deshacer varias veces |
| MM-10 | `test_deshacer_devuelve_el_cambio_revertido` | Deshacer devuelve el cambio revertido |
| MM-11 | `test_rehacer_reaplica_el_cambio` | Rehacer reaplica el cambio |
| MM-12 | `test_deshacer_y_rehacer_son_simetricos` | Deshacer y rehacer son simétricos |
| MM-13 | `test_un_cambio_nuevo_invalida_el_rehacer` | Un cambio nuevo inválida el rehacer |
| MM-14 | `test_sin_cambios_no_se_puede_deshacer` | Sin cambios no se puede deshacer |
| MM-15 | `test_cambio_invalido_no_deja_respaldo` | Cambio inválido no deja respaldo |
| MM-16 | `test_versiones_solo_expone_metadatos` | Versiones solo expone metadatos |
| MM-17 | `test_limite_descarta_las_versiones_mas_antiguas` | Límite descarta las versiones más antiguas |
| MM-18 | `test_limite_invalido` | Límite inválido |

## Casos de prueba — Observer

Verifica que `MercadoEnergia` avisa a todos sus observadores suscritos (y solo a
ellos), que la suscripción es dinámica, que cada observador concreto reacciona
solo a los eventos que le interesan y que un observador defectuoso no impide
avisar al resto.

| # | Caso | Qué valida |
|---|---|---|
| OB-01 | `test_todos_los_suscritos_reciben_el_evento` | Todos los suscritos reciben el evento |
| OB-02 | `test_un_desuscrito_deja_de_recibir_eventos` | Un desuscrito deja de recibir eventos |
| OB-03 | `test_suscribir_dos_veces_no_duplica_avisos` | Suscribir dos veces no duplica avisos |
| OB-04 | `test_sin_observadores_el_mercado_funciona_igual` | Sin observadores el mercado funciona igual |
| OB-05 | `test_el_evento_lleva_el_tipo_y_los_datos` | El evento lleva tipo y datos |
| OB-06 | `test_un_observador_roto_no_impide_avisar_a_los_demas` | Un observador que falla no frena a los demás (queda en `errores`) |
| OB-07 | `test_un_observador_puede_desuscribirse_mientras_recibe_el_evento` | Un observador puede desuscribirse durante la notificación |
| OB-08 | `test_avisa_cuando_la_venta_esta_por_debajo_del_maximo` | Venta ajena con precio < máximo → aviso |
| OB-09 | `test_el_precio_igual_al_maximo_tambien_avisa` | Precio igual al máximo → aviso |
| OB-10 | `test_no_avisa_si_el_precio_supera_el_maximo` | Precio mayor al máximo → sin aviso |
| OB-11 | `test_no_avisa_por_ordenes_de_compra` | Órdenes de compra no disparan la alerta |
| OB-12 | `test_no_avisa_por_las_ventas_del_propio_usuario` | Ventas propias no disparan la alerta |
| OB-13 | `test_acumula_volumen_y_cantidad_de_transacciones` | Acumula volumen y número de transacciones |
| OB-14 | `test_el_precio_promedio_es_ponderado_por_volumen` | Precio promedio ponderado por volumen |
| OB-15 | `test_ignora_las_ordenes_publicadas` | Las órdenes publicadas no cuentan como transacción |
| OB-16 | `test_los_observadores_concretos_implementan_la_interfaz` | Los observadores concretos son `ObservadorMercado` |
| OB-17 | `test_no_se_puede_instanciar_el_observador_abstracto` | `ObservadorMercado` abstracto → `TypeError` |
| OB-18 | `test_el_evento_es_inmutable` | `EventoMercado` es inmutable |

## Casos de prueba — State

Verifica que la orden (Context) cambia de comportamiento según su estado, que
cada estado decide sus transiciones, que los estados finales rechazan cualquier
operación con `TransicionInvalida` y que el historial de estados queda registrado.

| # | Caso | Qué valida |
|---|---|---|
| ST-01 | `test_una_orden_nueva_empieza_abierta` | Una orden nueva empieza `abierta` |
| ST-02 | `test_ejecucion_parcial_pasa_a_parcial` | Ejecución parcial → `parcial` |
| ST-03 | `test_ejecutar_todo_desde_abierta_pasa_a_completada` | Ejecutar todo desde abierta → `completada` |
| ST-04 | `test_ejecutar_el_resto_desde_parcial_pasa_a_completada` | Ejecutar el resto desde parcial → `completada` |
| ST-05 | `test_varias_ejecuciones_parciales_siguen_en_parcial` | Varias ejecuciones parciales siguen en `parcial` |
| ST-06 | `test_cancelar_una_orden_abierta` | Cancelar una orden abierta → `cancelada` |
| ST-07 | `test_cancelar_una_orden_parcial_conserva_lo_ya_ejecutado` | Cancelar una parcial conserva lo ya ejecutado |
| ST-08 | `test_cantidades_decimales_no_dejan_residuos` | Cantidades decimales no dejan residuos |
| ST-09 | `test_una_orden_completada_no_se_puede_ejecutar` | Completada no se puede ejecutar |
| ST-10 | `test_una_orden_completada_no_se_puede_cancelar` | Completada no se puede cancelar |
| ST-11 | `test_una_orden_cancelada_no_se_puede_ejecutar` | Cancelada no se puede ejecutar |
| ST-12 | `test_una_orden_cancelada_no_se_puede_cancelar_otra_vez` | Cancelada no se puede cancelar otra vez |
| ST-13 | `test_no_se_puede_ejecutar_mas_de_lo_pendiente` | No se ejecuta más de lo pendiente (estado intacto) |
| ST-14 | `test_no_se_puede_ejecutar_una_cantidad_no_positiva` | Cantidad no positiva → `ValueError` |
| ST-15 | `test_puede_negociar_depende_del_estado` | `puede_negociar()` según el estado (4 casos parametrizados) |
| ST-16 | `test_el_historial_registra_cada_transicion` | Historial `abierta → parcial → completada` |
| ST-17 | `test_un_rechazo_no_agrega_entradas_al_historial` | Un rechazo no agrega entradas al historial |
| ST-18 | `test_los_estados_son_compartidos_entre_ordenes` | Los estados se comparten entre órdenes |
| ST-19 | `test_transicion_invalida_es_un_value_error` | `TransicionInvalida` es un `ValueError` |
| ST-20 | `test_no_se_puede_instanciar_el_estado_abstracto` | `EstadoOrden` abstracto → `TypeError` |

## Casos de prueba — Visitor

Verifica el doble despacho (cada nodo llama al método del visitante que
corresponde a su clase), que cada visitante concreto calcula su análisis
recorriendo todo el árbol y que un análisis nuevo no requiere cambiar el árbol.

| # | Caso | Qué valida |
|---|---|---|
| VI-01 | `test_la_hoja_llama_a_visitar_dispositivo` | La hoja llama a `visitar_dispositivo` |
| VI-02 | `test_el_grupo_llama_a_visitar_grupo` | El grupo llama a `visitar_grupo` |
| VI-03 | `test_el_recorrido_visita_todos_los_nodos_en_orden` | El recorrido visita todos los nodos en orden |
| VI-04 | `test_un_visitante_nuevo_no_requiere_cambiar_el_arbol` | Un visitante nuevo no requiere cambiar el árbol |
| VI-05 | `test_total_es_produccion_por_factor` | CO₂ total = producción × factor |
| VI-06 | `test_desglosa_por_hogar` | CO₂ desglosado por hogar |
| VI-07 | `test_el_consumo_no_suma_co2_evitado` | El consumo no suma CO₂ evitado |
| VI-08 | `test_detecta_hogares_en_deficit` | Detecta hogares en déficit |
| VI-09 | `test_detecta_dispositivos_sin_lecturas` | Detecta dispositivos sin lecturas |
| VI-10 | `test_comunidad_sana_no_reporta_problemas` | Comunidad sana → sin problemas |
| VI-11 | `test_una_fila_por_nodo_mas_encabezado` | Una fila CSV por nodo + encabezado |
| VI-12 | `test_la_ruta_refleja_la_posicion_en_el_arbol` | La ruta CSV refleja la posición en el árbol |
| VI-13 | `test_reutilizar_el_mismo_visitante_acumula_filas` | Reutilizar el visitante acumula filas |
| VI-14 | `test_no_se_puede_instanciar_el_visitante_abstracto` | `VisitanteEnergetico` abstracto → `TypeError` |
| VI-15 | `test_los_visitantes_concretos_implementan_la_interfaz` | Los visitantes concretos son `VisitanteEnergetico` |

## Casos de prueba — Strategy

Verifica que cada regla de precio de cierre está encapsulada en su propia
estrategia; que el motor de subasta (Context) delega el precio en la estrategia
configurada sin conocer cuál es; que se puede cambiar en tiempo de ejecución; y
que el emparejamiento no depende de la estrategia elegida.

| # | Caso | Qué valida |
|---|---|---|
| SG-01 | `test_precio_vendedor_cobra_lo_que_pide_la_venta` | Precio vendedor cobra lo que pide la venta |
| SG-02 | `test_precio_comprador_cobra_lo_que_ofrece_la_compra` | Precio comprador cobra lo que ofrece la compra |
| SG-03 | `test_punto_medio_reparte_la_diferencia` | Punto medio reparte la diferencia |
| SG-04 | `test_punto_medio_redondea_a_dos_decimales` | Punto medio redondea a dos decimales |
| SG-05 | `test_el_precio_queda_entre_venta_y_compra` | El precio queda entre venta y compra (parametrizado) |
| SG-06 | `test_todas_cumplen_la_interfaz_y_tienen_descripcion` | Todas cumplen la interfaz y tienen descripción (parametrizado) |
| SG-07 | `test_la_interfaz_no_se_puede_instanciar` | La interfaz no se puede instanciar |
| SG-08 | `test_estrategia_desconocida_falla` | Estrategia desconocida falla |
| SG-09 | `test_usa_la_estrategia_inyectada` | Usa la estrategia inyectada |
| SG-10 | `test_cambiar_la_estrategia_en_caliente` | Cambiar la estrategia en caliente |
| SG-11 | `test_rechaza_algo_que_no_es_estrategia` | Rechaza algo que no es estrategia |
| SG-12 | `test_el_emparejamiento_no_depende_de_la_estrategia` | El emparejamiento no depende de la estrategia |
| SG-13 | `test_la_venta_mas_barata_se_cruza_primero` | La venta más barata se cruza primero |
| SG-14 | `test_no_cruza_si_la_venta_es_mas_cara` | No cruza si la venta es más cara |
| SG-15 | `test_descuenta_las_cantidades_ejecutadas` | Descuenta las cantidades ejecutadas |
| SG-16 | `test_total_de_la_transaccion` | Total de la transacción |
| SG-17 | `test_orden_invalida` | Orden inválida (parametrizado) |

## Casos de prueba — Template Method

Verifica que el método plantilla `liquidar` fija el orden de los pasos para
todos los roles; que los pasos comunes se comparten; que cada subclase solo
completa los pasos abstractos y los ganchos; y que una subclase que no redefine
los ganchos obtiene su comportamiento por defecto.

| # | Caso | Qué valida |
|---|---|---|
| TM-01 | `test_solo_cuenta_sus_compras_del_periodo` | Solo cuenta sus compras del periodo |
| TM-02 | `test_suma_la_contribucion_de_red` | Suma la contribución de red |
| TM-03 | `test_sin_compras_liquida_en_cero` | Sin compras liquida en cero |
| TM-04 | `test_solo_cuenta_sus_ventas_del_periodo` | Solo cuenta sus ventas del periodo |
| TM-05 | `test_descuenta_comision_y_retencion` | Descuenta comisión y retención |
| TM-06 | `test_el_mismo_usuario_liquida_distinto_segun_el_rol` | El mismo usuario liquida distinto según el rol |
| TM-07 | `test_la_clase_abstracta_no_se_puede_instanciar` | La clase abstracta no se puede instanciar |
| TM-08 | `test_subclase_incompleta_no_se_puede_instanciar` | Subclase incompleta no se puede instanciar |
| TM-09 | `test_los_ganchos_tienen_comportamiento_por_defecto` | Los ganchos tienen comportamiento por defecto |
| TM-10 | `test_las_subclases_no_redefinen_el_metodo_plantilla` | Las subclases no redefinen el método plantilla |
| TM-11 | `test_el_orden_de_los_pasos_es_fijo` | El orden de los pasos es fijo |
| TM-12 | `test_periodo_invalido_falla_en_el_primer_paso` | Periodo inválido falla en el primer paso (parametrizado) |
| TM-13 | `test_otro_periodo_cambia_el_resultado` | Otro periodo cambia el resultado |
| TM-14 | `test_crear_liquidacion_por_rol` | Crear liquidación por rol (parametrizado) |
| TM-15 | `test_rol_desconocido_falla` | Rol desconocido falla |
