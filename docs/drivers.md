# Drivers arquitectónicos: Sistema de boletería para los eventos culturales

> **Estado: borrador para revisión del equipo.** Partiendo de [vision.md](vision.md), se extraen los drivers que moldean la arquitectura.

## 1. Casos de uso y casos de uso primarios

| ID | Caso de uso | Actor | ¿Primario? | Justificación | Se especifica en |
|----|-------------|-------|------------|---------------|------------------|
| **CU-01** | Registrar evento | Organizador | No | Registro en borrador; necesario, pero sin complejidad técnica | [specs/001](../specs/001-registrar-evento/spec.md) |
| **CU-02** | Publicar evento | Organizador | No | Cambio de estado con reglas simples; habilita la venta | [specs/002](../specs/002-publicar-evento/spec.md) |
| **CU-03** | Consultar cartelera | Comprador | No | Consulta de eventos publicados y su cupo disponible | [specs/003](../specs/003-consultar-cartelera/spec.md) |
| **CU-04** | Reservar boletas | Comprador | Sí | Razón de ser del sistema; compite por el cupo (EAC-03) y consulta el SIA | [specs/004](../specs/004-reservar-boletas/spec.md) |
| **CU-05** | Pagar reserva | Comprador | Sí | Integración externa con riesgo técnico; pasarela intercambiable (EAC-01) | [specs/005](../specs/005-pagar-reserva/spec.md) |
| **CU-06** | Procesar resultado del pago | Pasarela de pago | Sí | Complejidad: confirmaciones tardías, repetidas y reembolsos (EAC-04) | [specs/006](../specs/006-procesar-resultado-pago/spec.md) |
| **CU-07** | Emitir y entregar boletas | Sistema | Sí | Integración con mensajería intercambiable (EAC-02) y códigos seguros (EAC-06) | [specs/007](../specs/007-emitir-entregar-boletas/spec.md) |
| **CU-08** | Vencer reservas | Sistema (tiempo) | Sí | Depende del reloj como puerto (EAC-05) y libera cupo | [specs/008](../specs/008-vencer-reservas/spec.md) |
| **CU-09** | Cancelar evento | Organizador | Sí | Afecta reservas, reembolsos y notificaciones a la vez | [specs/009](../specs/009-cancelar-evento/spec.md) |
| **CU-10** | Editar evento en borrador | Organizador | No | Edición del evento y sus localidades mientras esté en borrador | [specs/010](../specs/010-editar-evento/spec.md) |
| **CU-11** | Consultar estado de la reserva | Comprador | No | Consulta; permite saber si el pago sigue pendiente | [specs/011](../specs/011-consultar-estado-reserva/spec.md) |
| **CU-12** | Ingresar como organizador | Organizador | No | Autenticación estándar (S-01) | [specs/012](../specs/012-ingresar-organizador/spec.md) |

Cada caso de uso se especifica en la carpeta de `specs/` con su mismo número (CU-04 → `specs/004-...`).

### Flujos alternos y excepciones de los casos primarios

| CU | Flujos alternos y excepciones |
|----|-------------------------------|
| CU-04 | Sin cupo; supera 4 boletas por evento; cantidad fuera de 1 a 4; evento no publicado, iniciado o cancelado; SIA sin respuesta (S-02); descuento ya usado en el evento |
| CU-05 | Pago rechazado y reintento; pago pendiente que bloquea otro intento; reserva vencida; evento iniciado; pasarela sin respuesta |
| CU-06 | Aprobado a tiempo; aprobado tarde con cupo; aprobado tarde sin cupo; aprobado después del inicio; rechazado; confirmación repetida; evento cancelado (S-07); supera el límite o repite el descuento (S-05, S-06) |
| CU-07 | Falla la mensajería (S-09); código repetido |
| CU-08 | Reserva con pago pendiente; reserva ya pagada, que no vence |
| CU-09 | Evento sin ventas; reembolso fallido; evento ya cancelado; pago pendiente al cancelar |

## 2. Escenarios de atributos de calidad

### EAC-01: Mantenibilidad (modificabilidad de la pasarela)

| Parte | Contenido |
|-------|-----------|
| **1. Fuente del estímulo** | Un desarrollador del equipo |
| **2. Estímulo** | Debe integrar otra pasarela de pago o cambiar la activa |
| **3. Artefacto** | El puerto de pagos y sus adaptadores |
| **4. Entorno** | Desarrollo, con el sistema ya funcionando |
| **5. Respuesta** | Se agrega un adaptador y se modifica la configuración |
| **6. Medida de respuesta** | **0 archivos del núcleo modificados en el historial de Git; cambiar entre pasarelas existentes no edita ningún archivo de código** |

**Traza:** OB-03, RT-01, RT-04, CU-05, CU-06

### EAC-02: Mantenibilidad (modificabilidad de la mensajería)

| Parte | Contenido |
|-------|-----------|
| **1. Fuente del estímulo** | Un desarrollador del equipo |
| **2. Estímulo** | Debe integrar otro servicio de mensajería o cambiar el activo |
| **3. Artefacto** | El puerto de mensajería y sus adaptadores |
| **4. Entorno** | Desarrollo, con el sistema ya funcionando |
| **5. Respuesta** | Se agrega un adaptador y se modifica la configuración |
| **6. Medida de respuesta** | **0 archivos del núcleo modificados en el historial de Git; cambiar entre servicios existentes no edita ningún archivo de código** |

**Traza:** OB-03, RT-01, RT-04, CU-07, CU-09

### EAC-03: Fiabilidad (integridad del cupo)

| Parte | Contenido |
|-------|-----------|
| **1. Fuente del estímulo** | 20 compradores distintos |
| **2. Estímulo** | Reservan al mismo tiempo una boleta de la misma localidad |
| **3. Artefacto** | El caso de uso de reserva y la persistencia |
| **4. Entorno** | Operación normal, con 5 cupos disponibles |
| **5. Respuesta** | Confirma las reservas que caben y rechaza las demás por falta de cupo |
| **6. Medida de respuesta** | **Exactamente 5 reservas creadas, 15 rechazadas y 0 boletas por encima del aforo** |

**Traza:** OB-01, CU-04, R-01

### EAC-04: Fiabilidad (pagos repetidos o tardíos)

| Parte | Contenido |
|-------|-----------|
| **1. Fuente del estímulo** | La pasarela de pago |
| **2. Estímulo** | Envía tres veces la misma confirmación aprobada, o la envía con la reserva vencida |
| **3. Artefacto** | El caso de uso que procesa el resultado del pago |
| **4. Entorno** | Operación normal |
| **5. Respuesta** | Procesa la confirmación una sola vez; si ya no se puede cumplir la compra, reembolsa y notifica |
| **6. Medida de respuesta** | **Un solo juego de boletas por pago, 0 reservas pagadas dos veces y 100 % de los pagos incumplibles con reembolso solicitado y comprador notificado** |

**Traza:** OB-01, OB-04, CU-05, CU-06, R-02

### EAC-05: Mantenibilidad (capacidad de prueba del tiempo)

| Parte | Contenido |
|-------|-----------|
| **1. Fuente del estímulo** | Un integrante del equipo durante la demostración |
| **2. Estímulo** | Adelanta el reloj controlable 10 minutos, o hasta la hora de inicio del evento |
| **3. Artefacto** | El puerto del reloj y los casos de uso que dependen del tiempo |
| **4. Entorno** | Demostración, con el reloj controlable elegido por configuración |
| **5. Respuesta** | Las reservas vencen, el cupo se libera y la venta se cierra según la hora indicada |
| **6. Medida de respuesta** | **Vencimiento y cierre demostrados en menos de 1 minuto cada uno, con 0 archivos de código modificados** |

**Traza:** RT-03, CU-03, CU-04, CU-05, CU-08

### EAC-06: Seguridad (códigos y administración)

| Parte | Contenido |
|-------|-----------|
| **1. Fuente del estímulo** | Una persona sin autorización |
| **2. Estímulo** | Intenta adivinar el código de una boleta o usar la administración sin ingresar |
| **3. Artefacto** | El generador de códigos y la interfaz de administración |
| **4. Entorno** | Operación normal |
| **5. Respuesta** | Los códigos no son predecibles y la administración rechaza el acceso |
| **6. Medida de respuesta** | **Códigos con al menos 128 bits aleatorios y 0 repetidos; 100 % de los accesos sin sesión a la administración rechazados** |

**Traza:** CU-07, CU-12

### EAC-07: Fiabilidad (falla de la mensajería)

| Parte | Contenido |
|-------|-----------|
| **1. Fuente del estímulo** | El servicio de mensajería |
| **2. Estímulo** | Falla al enviar las boletas de una compra pagada |
| **3. Artefacto** | La emisión y entrega de boletas |
| **4. Entorno** | Operación normal |
| **5. Respuesta** | Conserva la compra y las boletas, y deja la notificación pendiente de reintento |
| **6. Medida de respuesta** | **0 boletas perdidas y 100 % de los envíos fallidos registrados para reintento** |

**Traza:** OB-02, CU-07, S-09

## 3. Restricciones

| ID | Restricción | Tipo | Origen | Impacto arquitectónico esperado |
|----|-------------|------|--------|---------------------------------|
| **RT-01** | Hexagonal o Clean Architecture; núcleo independiente y comunicado solo por puertos | Técnica | Docente | Obliga a definir puertos y a vigilar los imports |
| **RT-02** | Base de datos relacional | Técnica | Docente | Descarta modelos no relacionales; la persistencia es un adaptador |
| **RT-03** | El tiempo es un puerto, con reloj del sistema y controlable | Técnica | Docente | Ningún archivo del núcleo lee la hora directamente |
| **RT-04** | Pasarela y mensajería intercambiables por configuración | Técnica | Docente y universidad | Puertos sin términos de un proveedor y composición por configuración |
| **RT-05** | Interfaz web para organizador y comprador | Técnica | Docente | Adaptador de entrada web conectado a un único núcleo |
| **RT-06** | Tecnologías justificadas en ADR | Técnica | Docente | Ninguna tecnología entra sin decisión registrada |
| **RN-01** | 3 integrantes y dos semanas | Negocio | El curso | Descarta arquitecturas con alto costo operativo |
| **RN-02** | Desarrollo con SDD | Negocio | El curso | Obliga a IDs trazables desde drivers hasta commits |
| **RN-03** | Roles TSPi, tablero y pull requests revisados | Negocio | El curso | Tareas pequeñas e integración frecuente |

## 4. Preocupaciones arquitectónicas

| ID | Preocupación | Qué hay que decidir | Por qué importa en este sistema |
|----|--------------|---------------------|---------------------------------|
| **PA-01** | Estructura general | Estilo y número de procesos | Independencia del núcleo con 3 personas y dos semanas |
| **PA-02** | Identificación y acceso | Cómo se identifica al comprador y se protege la administración | El comprador no tiene contraseña (EAC-06) |
| **PA-03** | Concurrencia y transacciones | Cómo se protege el cupo | Evitar la sobreventa (EAC-03) |
| **PA-04** | Integración con pasarelas | Cómo se inicia, confirma y reembolsa un pago | Pagos pendientes, tardíos y repetidos (EAC-01, EAC-04) |
| **PA-05** | Vencimiento en el tiempo | Cuándo y cómo se detecta una reserva vencida | Liberar cupo sin depender de la hora real (EAC-05) |
| **PA-06** | Configuración | Cómo se elige cada adaptador | Cambiar sin editar código (RT-04) |
| **PA-07** | Manejo de errores | Cómo se tratan las fallas del SIA, pagos y mensajería | Ninguna compra pagada se pierde (EAC-07) |
| **PA-08** | Datos iniciales | Cómo se crean el esquema y los datos de demostración | El sistema se instala desde cero |
| **PA-09** | Entorno de ejecución | Cómo se instala y ejecuta en otro equipo | README reproducible |

## 5. Matriz de priorización

La importancia la asigna el cliente y la dificultad, el arquitecto. Es una propuesta que el equipo debe validar.

### Alta importancia, alta dificultad: atender primero

CU-04, CU-05, CU-06, CU-07, CU-08, CU-09, EAC-01, EAC-02, EAC-03, EAC-04, RT-01, RT-04, PA-01, PA-03, PA-04

### Alta importancia, baja dificultad: hacer ya

CU-01, CU-02, CU-03, CU-12, EAC-05, EAC-06, RT-02, RT-03, RT-05, RT-06, RN-01, RN-02, RN-03, PA-02, PA-05, PA-06, PA-08, PA-09

### Baja importancia, baja dificultad: hacer si sobra tiempo

CU-10, CU-11, EAC-07, PA-07

### Baja importancia, alta dificultad: cuestionar

Ninguno.

Las dependencias definen el orden dentro del backlog: CU-01, CU-02 y CU-03 habilitan CU-04, y CU-04 habilita CU-05 y CU-06.

## 6. Escenarios (+1)

| ID | Escenario | Origen | Por qué es escenario | Diagrama o estado |
|----|-----------|--------|----------------------|------------------------|
| **ESC-01** | Reservar boletas | CU-04 | Caso primario; cubre EAC-03 | [Diagrama de secuencia](vistas/escenarios/esc-01-reservar-boletas.md) |
| **ESC-02** | Pagar reserva | CU-05 | Caso primario; cubre EAC-01 | [Diagrama de secuencia](vistas/escenarios/esc-02-pagar-reserva.md) |
| **ESC-03** | Procesar resultado del pago | CU-06 | Caso primario; cubre EAC-04 | [Diagrama de secuencia](vistas/escenarios/esc-03-resultado-pago.md) |
| **ESC-04** | Emitir y entregar boletas | CU-07 | Caso primario; cubre EAC-02 y EAC-07 | [Diagrama de secuencia](vistas/escenarios/esc-04-emitir-boletas.md) |
| **ESC-05** | Vencer reservas | CU-08 | Caso primario; cubre EAC-05 | [Diagrama de secuencia](vistas/escenarios/esc-05-vencer-reservas.md) |
| **ESC-06** | Cancelar evento | CU-09 | Caso primario; reembolsos y notificaciones | [Diagrama de secuencia](vistas/escenarios/esc-06-cancelar-evento.md) |

EAC-06 se verifica con una revisión del generador de códigos y del acceso a la administración.
