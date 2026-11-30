# Normas del equipo

> **Propuesta sin acordar.** Los tres integrantes la discuten, ajustan lo marcado como `<pendiente>` y firman al final con la fecha del acuerdo.

## 1. Comunicación

- Canal oficial: `<pendiente: nombre del grupo>`.
- Respuesta máxima: `<pendiente; propuesta: 4 horas, de 8:00 a. m. a 8:00 p. m.>`.
- Las decisiones que afectan al proyecto se registran en un issue, un pull request o un acta.

## 2. Reuniones

| Reunión | Día y hora | Duración máxima | Modalidad |
|---------|------------|-----------------|-----------|
| Planeación | `<pendiente>` | 60 min | `<pendiente>` |
| Seguimiento diario | Cada día, antes de `<pendiente>` | 15 min | Escrito en `<pendiente: Discussions o comentarios en issues>` |
| Revisión | Según la clase | 30 min | Presencial |
| Retrospectiva | Después de la revisión | 30 min | `<pendiente>` |

Asisten los tres integrantes y cada uno tiene el mismo tiempo para participar.

El seguimiento diario responde tres preguntas: qué se hizo, qué se hará y qué impide avanzar.

## 3. Toma de decisiones

1. Consenso.
2. Si no lo hay, mayoría (2 de 3).
3. Las decisiones de arquitectura quedan en un ADR y no las toma el agente de IA.

## 4. Cumplimiento

- Un imprevisto se avisa apenas se conoce y como mínimo `<pendiente; propuesta: 24 horas>` antes del plazo.
- Una tarea bloqueada se comunica el mismo día.
- Si alguien incumple sin avisar: `<pendiente: consecuencia acordada>`.

## 5. Respeto y desacuerdos

- Se discute la propuesta y no la persona.
- La retroalimentación es concreta y con una alternativa.
- Un desacuerdo que no se resuelve lo lleva el líder a la siguiente reunión.

## 6. Entregas internas

- Nadie sube cambios directo a `main`: todo llega por pull request.
- Una rama por cambio: `docs/...`, `feat/...` o `fix/...`.
- Todo pull request lo revisa un integrante distinto del autor y su descripción incluye `Closes #N`.
- Respuesta a una solicitud de revisión: `<pendiente; propuesta: 12 horas>`.
- Cada tarea termina en un commit con su ID: `T-xx título (CU-xx)`.
- Cada integrante hace commit con su propia cuenta.
- Todo lo que produce el agente de IA se lee y se entiende antes del commit. Lo corregido a mano se anota en `docs/USO_IA.md`.

### Lista de verificación de revisión

- [ ] Ningún archivo del núcleo importa un adaptador, un framework, la base de datos ni un proveedor.
- [ ] El cambio toca solo los archivos de su tarea.
- [ ] Respeta los ADR y usa componentes que existen en la vista de desarrollo.
- [ ] Si cambia el comportamiento, `spec.md` cambia en el mismo commit.
- [ ] El mensaje del commit incluye el ID de la tarea y el del caso de uso.
- [ ] No hay contraseñas, llaves ni datos personales reales.
- [ ] Quien lo hizo puede explicarlo.

## Firmas de acuerdo

| Integrante | Usuario de GitHub | Acepta | Fecha |
|------------|-------------------|--------|-------|
| Yahir Andres Rangel Dueñas | yahirandresd | Pendiente | |
| Jesus David Milian Saza | jesucr1st0 | Pendiente | |
| Carlos David Soto Betancourt | SotoCarlos12 | Pendiente | |
