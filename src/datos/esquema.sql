-- Esquema de PostgreSQL para eventos, localidades y reservas (CU-04 T-21).
-- Se aplica sobre una base vacía. Sin migraciones: un cambio obliga a recrear la base (ADR-011, DT-06).
-- Valores en pesos enteros. Fechas y horas con zona horaria; el núcleo trabaja en hora de Colombia (ADR-008).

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
    UNIQUE (identificador_evento, identificador)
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
