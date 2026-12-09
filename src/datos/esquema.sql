-- Esquema de PostgreSQL para eventos, localidades, reservas y pagos (CU-04 T-21, CU-01 T-10, CU-05 T-12 y T-16).
-- Se aplica sobre una base vacía. Sin migraciones: un cambio obliga a recrear la base (ADR-011, DT-06).
-- Valores en pesos enteros. Fechas y horas con zona horaria; el núcleo trabaja en hora de Colombia (ADR-008).

-- Cuenta de demostración del organizador (CU-12, ADR-009). Nunca se guarda la clave en claro.
CREATE TABLE organizadores (
    usuario       TEXT PRIMARY KEY,
    resumen_clave TEXT NOT NULL,
    sal           TEXT NOT NULL
);

CREATE TABLE eventos (
    identificador TEXT PRIMARY KEY,
    nombre        TEXT NOT NULL,
    lugar         TEXT NOT NULL,
    inicio        TIMESTAMPTZ NOT NULL,
    estado        TEXT NOT NULL
        CHECK (estado IN ('borrador', 'publicado', 'cancelado'))
);

-- El identificador de la localidad es solo una clave interna de la base: el núcleo la
-- reconoce por su nombre dentro del evento.
CREATE TABLE localidades (
    identificador        INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    identificador_evento TEXT NOT NULL REFERENCES eventos (identificador),
    nombre               TEXT NOT NULL,
    aforo                INTEGER NOT NULL,
    precio               INTEGER NOT NULL,
    -- Permite que una reserva exija que su localidad sea del mismo evento.
    UNIQUE (identificador_evento, identificador),
    -- El nombre de la localidad no se repite dentro de su evento (CU-01 T-10, S-13, ADR-004).
    UNIQUE (identificador_evento, nombre)
);

-- Cada reserva guarda el documento del comprador, que cuenta para el límite de 4 boletas
-- y para el descuento en el evento, y el correo y el celular de su propia solicitud (S-16).
CREATE TABLE reservas (
    identificador           TEXT PRIMARY KEY,
    identificador_evento    TEXT NOT NULL REFERENCES eventos (identificador),
    identificador_localidad INTEGER NOT NULL,
    documento               TEXT NOT NULL,
    correo                  TEXT NOT NULL,
    celular                 TEXT NOT NULL,
    cantidad                INTEGER NOT NULL CHECK (cantidad BETWEEN 1 AND 4),
    creacion                TIMESTAMPTZ NOT NULL,
    vencimiento             TIMESTAMPTZ NOT NULL,
    estado                  TEXT NOT NULL
        CHECK (estado IN ('vigente', 'pagada', 'vencida', 'anulada')),
    valor                   INTEGER NOT NULL,
    descuento_aplicado      BOOLEAN NOT NULL,
    FOREIGN KEY (identificador_evento, identificador_localidad)
        REFERENCES localidades (identificador_evento, identificador)
);

-- Lectura de las reservas de un evento y, dentro de él, las de un documento.
CREATE INDEX reservas_evento_documento ON reservas (identificador_evento, documento);

-- Cada pago es un intento de pagar una reserva (CU-05 T-12). La referencia la genera el sistema
-- antes de cobrar y es única; respuesta_pasarela queda vacía mientras la pasarela no responda.
CREATE TABLE pagos (
    identificador         TEXT PRIMARY KEY,
    identificador_reserva TEXT NOT NULL REFERENCES reservas (identificador),
    referencia            TEXT NOT NULL UNIQUE,
    numero_intento        INTEGER NOT NULL CHECK (numero_intento > 0),
    valor                 INTEGER NOT NULL,
    creacion              TIMESTAMPTZ NOT NULL,
    estado                TEXT NOT NULL
        CHECK (estado IN ('pendiente', 'aprobado', 'rechazado', 'reembolso_pendiente', 'reembolsado')),
    respuesta_pasarela    TIMESTAMPTZ,
    intentos_reembolso    INTEGER NOT NULL DEFAULT 0 CHECK (intentos_reembolso >= 0),
    UNIQUE (identificador_reserva, referencia),
    UNIQUE (identificador_reserva, numero_intento)
);

-- Un solo pago pendiente por reserva, también con intentos simultáneos (ADR-004, ADR-005, EAC-04).
-- Los pagos rechazados no cuentan: la reserva vigente se puede pagar de nuevo.
CREATE UNIQUE INDEX pagos_un_pendiente_por_reserva ON pagos (identificador_reserva)
    WHERE estado = 'pendiente';

-- Tabla del adaptador EnrutadorPasarelas, no del núcleo (CU-05 T-16, ADR-006): qué pasarela
-- recibió cada referencia, para reembolsar con ella aunque la activa cambie. Se guarda antes
-- de cobrar. Como no hay migraciones, agregarla obliga a recrear la base (DT-06).
CREATE TABLE pasarelas_por_referencia (
    referencia TEXT PRIMARY KEY,
    pasarela   TEXT NOT NULL
);

-- Un aviso por compra incumplible (CU-06), entrega (CU-07) o cancelación (CU-09).
CREATE TABLE notificaciones (
    identificador         BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    tipo                  TEXT NOT NULL CHECK (tipo IN ('compra_incumplible', 'entrega', 'cancelacion')),
    identificador_reserva TEXT NOT NULL REFERENCES reservas (identificador),
    referencia_pago       TEXT REFERENCES pagos (referencia),
    destinatario          TEXT NOT NULL,
    contenido             TEXT NOT NULL,
    estado                TEXT NOT NULL DEFAULT 'pendiente'
        CHECK (estado IN ('pendiente', 'enviada', 'atencion_manual', 'descartada')),
    intentos              INTEGER NOT NULL DEFAULT 0 CHECK (intentos >= 0),
    CHECK (tipo <> 'compra_incumplible' OR referencia_pago IS NOT NULL)
);

CREATE UNIQUE INDEX notificaciones_por_pago ON notificaciones (tipo, referencia_pago)
    WHERE tipo = 'compra_incumplible';

CREATE UNIQUE INDEX notificaciones_por_reserva ON notificaciones (tipo, identificador_reserva)
    WHERE tipo IN ('entrega', 'cancelacion');

-- Una emisión por reserva. La referencia debe corresponder al pago de esa misma reserva.
CREATE TABLE solicitudes_emision (
    identificador_reserva TEXT PRIMARY KEY REFERENCES reservas (identificador),
    referencia_pago       TEXT NOT NULL,
    estado                TEXT NOT NULL DEFAULT 'pendiente'
        CHECK (estado IN ('pendiente', 'completada', 'descartada')),
    FOREIGN KEY (identificador_reserva, referencia_pago)
        REFERENCES pagos (identificador_reserva, referencia)
);

-- Una boleta emitida por cada cupo pagado (CU-07 T-24, ADR-011).
CREATE TABLE boletas (
    identificador         BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    identificador_reserva TEXT NOT NULL REFERENCES reservas (identificador),
    codigo                TEXT NOT NULL UNIQUE,
    qr                    TEXT NOT NULL,
    valor                 INTEGER NOT NULL,
    estado                TEXT NOT NULL CHECK (estado IN ('emitida', 'anulada'))
);

-- Cada fila representa una devolución aplicada por las pasarelas de demostración.
CREATE TABLE reembolsos_simulados (
    referencia TEXT PRIMARY KEY REFERENCES pagos (referencia)
);
