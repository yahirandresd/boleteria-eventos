"""Carga en PostgreSQL los eventos, compradores y el organizador ficticios de la demostración.

Uso, desde la raíz del repositorio y con el esquema ya aplicado (`src/datos/esquema.sql`):

    python src/datos/cargar_demostracion.py

La conexión sale de `DATABASE_URL`, del entorno o del archivo `.env` (ADR-007, ADR-011), por ejemplo
`postgresql+psycopg://boleteria:boleteria@127.0.0.1:5433/boleteria`, el mismo valor de `.env.example`.

Se puede ejecutar todas las veces que haga falta: cada ejecución borra los eventos de demostración
(los de identificador `demo-...`), sus localidades y todas sus reservas, también las que se crearon
desde la web, y los vuelve a cargar. Así se restauran los datos entre escenarios. Los demás eventos
de la base no se tocan.

Los compradores no tienen tabla propia: son el documento, el correo y el celular de cada reserva.
Los estudiantes y egresados se reconocen por el SIA simulado (`datos_sia.json`, T-26); los demás
documentos son público general.

Todo está pensado para el reloj controlable en "2026-12-10 10:00" (antecedentes de la spec). Las
reservas vigentes cargadas vencen a las 10:10, igual que una reserva nueva: si el reloj ya se adelantó
(escenarios 12 y 13), hay que reiniciar la aplicación y volver a ejecutar este script.

Cada ejecución restablece la contraseña ficticia de organizador.demo (CU-12). En la base se
guardan el usuario, el resumen y la sal. Las demás cuentas se conservan.
"""

import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import Connection, bindparam, column, create_engine, delete, insert, inspect, table, text
from sqlalchemy.dialects.postgresql import insert as insertar_postgresql

# Hora de Colombia (S-08): UTC-5 fijo, sin horario de verano.
ZONA_COLOMBIA = timezone(timedelta(hours=-5), "America/Bogota")

# Hora de los antecedentes de la spec: el reloj controlable debe empezar aquí.
AHORA = datetime(2026, 12, 10, 10, 0, tzinfo=ZONA_COLOMBIA)
INICIO = datetime(2026, 12, 20, 19, 0, tzinfo=ZONA_COLOMBIA)
LUGAR = "Teatro universitario"
NOMBRE = "Concierto de fin de año"

# Localidades de los antecedentes: nombre, aforo y precio en pesos enteros.
GENERAL = ("General", 100, 40000)
PREFERENCIAL = ("Preferencial", 20, 80000)
PALCO = ("Palco", 10, 33333)  # Escenario 3: redondeo del descuento.

EVENTO_PAGO = "demo-pago"
RESERVA_PAGO = "demo-reserva-pago"
DOCUMENTO_PAGO = "1053000111"

# Identificador, nombre, estado y localidades de cada evento.
EVENTOS = [
    (EVENTO_PAGO, NOMBRE, "publicado", [GENERAL]),
    # Evento de los antecedentes, sin reservas: escenarios 1-3, 6, 9, 12, 13, 15 y 16.
    ("demo-concierto", NOMBRE, "publicado", [GENERAL, PREFERENCIAL, PALCO]),
    # Compradores que ya tienen reservas o boletas: escenarios 4, 5, 7, 8, 17 y 18.
    ("demo-con-reservas", f"{NOMBRE}: compradores con reservas", "publicado", [GENERAL, PREFERENCIAL]),
    # Escenario 10: queda 1 cupo en Preferencial.
    ("demo-preferencial-1", f"{NOMBRE}: queda 1 cupo en Preferencial", "publicado", [GENERAL, PREFERENCIAL]),
    # Escenario 11 (EAC-03): quedan 5 cupos en Preferencial.
    ("demo-preferencial-5", f"{NOMBRE}: quedan 5 cupos en Preferencial", "publicado", [GENERAL, PREFERENCIAL]),
    # Escenario 14: eventos que no están a la venta.
    ("demo-borrador", f"{NOMBRE}: en borrador", "borrador", [GENERAL, PREFERENCIAL]),
    ("demo-cancelado", f"{NOMBRE}: cancelado", "cancelado", [GENERAL, PREFERENCIAL]),
]

# Compradores ficticios: documento, correo, celular y para qué sirven. Los documentos 1053000111 a
# 1053000777 son los de datos_sia.json; los demás no están en el SIA, así que son público general.
COMPRADORES = [
    ("1053000111", "comprador@example.com", "3000000000", "Público general. Escenarios 1, 2, 6, 9, 12, 13, 16 y 17"),
    ("1053000222", "estudiante@example.com", "3000000222", "Estudiante. Escenarios 2 y 3"),
    ("1053000333", "egresado@example.com", "3000000333", "Egresado. Escenarios 2 y 3"),
    ("1053000444", "estudiante.egresado@example.com", "3000000444", "Estudiante y egresado. Escenario 2"),
    ("1053000555", "sin.respuesta@example.com", "3000000555", "El SIA no responde. Escenario 15"),
    ("1053000666", "descuento.vigente@example.com", "3000000666", "Estudiante con descuento vigente. Escenario 4"),
    ("1053000777", "descuento.vencido@example.com", "3000000777", "Estudiante con descuento vencido. Escenario 5"),
    ("1053000801", "pagadas.801@example.com", "3000000801", "2 pagadas y 1 vigente. Escenario 7, fila 1"),
    ("1053000802", "pagadas.802@example.com", "3000000802", "2 pagadas y 1 vigente. Escenario 7, fila 2"),
    ("1053000803", "vigentes.803@example.com", "3000000803", "4 vigentes. Escenario 7, fila 3"),
    ("1053000804", "pagadas.804@example.com", "3000000804", "4 pagadas. Escenario 7, fila 4"),
    ("1053000805", "vencidas.805@example.com", "3000000805", "4 vencidas. Escenario 8"),
    ("1053000806", "primera.806@example.com", "3000000806", "1 vigente. Escenario 18"),
    # Ocupan el cupo de Preferencial en los escenarios 10 y 11, de a 4 boletas como máximo.
    ("1053000901", "ocupa.901@example.com", "3000000901", "Ocupa cupo. Escenario 10"),
    ("1053000902", "ocupa.902@example.com", "3000000902", "Ocupa cupo. Escenario 10"),
    ("1053000903", "ocupa.903@example.com", "3000000903", "Ocupa cupo. Escenario 10"),
    ("1053000904", "ocupa.904@example.com", "3000000904", "Ocupa cupo. Escenario 10"),
    ("1053000905", "ocupa.905@example.com", "3000000905", "Ocupa cupo. Escenario 10"),
    ("1053000911", "ocupa.911@example.com", "3000000911", "Ocupa cupo. Escenario 11"),
    ("1053000912", "ocupa.912@example.com", "3000000912", "Ocupa cupo. Escenario 11"),
    ("1053000913", "ocupa.913@example.com", "3000000913", "Ocupa cupo. Escenario 11"),
    ("1053000914", "ocupa.914@example.com", "3000000914", "Ocupa cupo. Escenario 11"),
]

# Reservas ya hechas: evento, localidad, documento, cantidad, estado y si usó el descuento de estudiante.
RESERVAS = [
    (EVENTO_PAGO, "General", DOCUMENTO_PAGO, 2, "vigente", False),
    ("demo-con-reservas", "General", "1053000666", 1, "vigente", True),
    ("demo-con-reservas", "General", "1053000777", 1, "vencida", True),
    ("demo-con-reservas", "General", "1053000801", 2, "pagada", False),
    ("demo-con-reservas", "General", "1053000801", 1, "vigente", False),
    ("demo-con-reservas", "General", "1053000802", 2, "pagada", False),
    ("demo-con-reservas", "General", "1053000802", 1, "vigente", False),
    ("demo-con-reservas", "General", "1053000803", 4, "vigente", False),
    ("demo-con-reservas", "General", "1053000804", 4, "pagada", False),
    ("demo-con-reservas", "General", "1053000805", 4, "vencida", False),
    ("demo-con-reservas", "General", "1053000111", 4, "vigente", False),
    ("demo-con-reservas", "General", "1053000806", 1, "vigente", False),
    # 19 de 20 boletas de Preferencial pagadas: queda 1.
    ("demo-preferencial-1", "Preferencial", "1053000901", 4, "pagada", False),
    ("demo-preferencial-1", "Preferencial", "1053000902", 4, "pagada", False),
    ("demo-preferencial-1", "Preferencial", "1053000903", 4, "pagada", False),
    ("demo-preferencial-1", "Preferencial", "1053000904", 4, "pagada", False),
    ("demo-preferencial-1", "Preferencial", "1053000905", 3, "pagada", False),
    # 15 de 20 boletas de Preferencial pagadas: quedan 5.
    ("demo-preferencial-5", "Preferencial", "1053000911", 4, "pagada", False),
    ("demo-preferencial-5", "Preferencial", "1053000912", 4, "pagada", False),
    ("demo-preferencial-5", "Preferencial", "1053000913", 4, "pagada", False),
    ("demo-preferencial-5", "Preferencial", "1053000914", 3, "pagada", False),
]

_organizadores = table("organizadores", column("usuario"), column("resumen_clave"), column("sal"))
_boletas = table("boletas", column("identificador_reserva"))
_solicitudes_emision = table("solicitudes_emision", column("identificador_reserva"))
_notificaciones = table("notificaciones", column("identificador_reserva"))
_reembolsos_simulados = table("reembolsos_simulados", column("referencia"))
_pagos = table("pagos", column("identificador_reserva"), column("referencia"))
_eventos = table("eventos", column("identificador"), column("nombre"), column("lugar"), column("inicio"), column("estado"))
_localidades = table(
    "localidades",
    column("identificador"),
    column("identificador_evento"),
    column("nombre"),
    column("aforo"),
    column("precio"),
)
_reservas = table(
    "reservas",
    column("identificador"),
    column("identificador_evento"),
    column("identificador_localidad"),
    column("documento"),
    column("correo"),
    column("celular"),
    column("cantidad"),
    column("creacion"),
    column("vencimiento"),
    column("estado"),
    column("valor"),
    column("descuento_aplicado"),
)


def main() -> None:
    load_dotenv()
    url = os.environ.get("DATABASE_URL")
    if not url:
        sys.exit("Falta DATABASE_URL en el entorno o en el archivo .env.")

    motor = create_engine(url)
    esquema = inspect(motor)
    if not esquema.has_table("eventos") or not esquema.has_table("organizadores"):
        sys.exit("La base no tiene el esquema actualizado. Aplique primero src/datos/esquema.sql.")

    with motor.begin() as conexion:
        borrar_demostracion(conexion)
        cargar_demostracion(conexion)
        mostrar_resumen(conexion)
    motor.dispose()


def borrar_demostracion(conexion: Connection) -> None:
    identificadores = [evento[0] for evento in EVENTOS]
    reservas_demo = _reservas.select().with_only_columns(_reservas.c.identificador).where(
        _reservas.c.identificador_evento.in_(identificadores)
    )
    esquema = inspect(conexion)
    if esquema.has_table("boletas"):
        conexion.execute(delete(_boletas).where(_boletas.c.identificador_reserva.in_(reservas_demo)))
    if esquema.has_table("solicitudes_emision"):
        conexion.execute(
            delete(_solicitudes_emision).where(
                _solicitudes_emision.c.identificador_reserva.in_(reservas_demo)
            )
        )
    if esquema.has_table("notificaciones"):
        conexion.execute(
            delete(_notificaciones).where(_notificaciones.c.identificador_reserva.in_(reservas_demo))
        )
    if esquema.has_table("reembolsos_simulados"):
        pagos_demo = _pagos.select().with_only_columns(_pagos.c.referencia).where(
            _pagos.c.identificador_reserva.in_(reservas_demo)
        )
        conexion.execute(
            delete(_reembolsos_simulados).where(_reembolsos_simulados.c.referencia.in_(pagos_demo))
        )
    if esquema.has_table("pagos"):
        conexion.execute(delete(_pagos).where(_pagos.c.identificador_reserva.in_(reservas_demo)))
    conexion.execute(delete(_reservas).where(_reservas.c.identificador_evento.in_(identificadores)))
    conexion.execute(delete(_localidades).where(_localidades.c.identificador_evento.in_(identificadores)))
    conexion.execute(delete(_eventos).where(_eventos.c.identificador.in_(identificadores)))


def cargar_organizador_demo(conexion: Connection) -> None:
    from adaptadores.salida.claves.verificador_clave_scrypt import VerificadorClaveScrypt

    resumen, sal = VerificadorClaveScrypt().calcular("Demo-Ficticia-2026")
    cuenta = insertar_postgresql(_organizadores).values(usuario="organizador.demo", resumen_clave=resumen, sal=sal)
    conexion.execute(
        cuenta.on_conflict_do_update(
            index_elements=[_organizadores.c.usuario],
            set_={"resumen_clave": resumen, "sal": sal},
        )
    )


def cargar_demostracion(conexion: Connection) -> None:
    cargar_organizador_demo(conexion)

    # Clave interna y precio de cada localidad, por evento y nombre.
    localidades: dict[tuple[str, str], tuple[int, int]] = {}
    for identificador_evento, nombre, estado, datos_localidades in EVENTOS:
        conexion.execute(
            insert(_eventos).values(
                identificador=identificador_evento, nombre=nombre, lugar=LUGAR, inicio=INICIO, estado=estado
            )
        )
        for nombre_localidad, aforo, precio in datos_localidades:
            clave = conexion.execute(
                insert(_localidades)
                .values(identificador_evento=identificador_evento, nombre=nombre_localidad, aforo=aforo, precio=precio)
                .returning(_localidades.c.identificador)
            ).scalar_one()
            localidades[(identificador_evento, nombre_localidad)] = (clave, precio)

    contactos = {documento: (correo, celular) for documento, correo, celular, _ in COMPRADORES}
    numero = 0
    for identificador_evento, nombre_localidad, documento, cantidad, estado, descuento in RESERVAS:
        if identificador_evento == EVENTO_PAGO:
            identificador = RESERVA_PAGO
        else:
            numero += 1
            identificador = f"demo-reserva-{numero:02d}"
        clave, precio = localidades[(identificador_evento, nombre_localidad)]
        correo, celular = contactos[documento]
        # Las vigentes se crean a la hora de los antecedentes y vencen a los 10 minutos.
        # Las pagadas y vencidas se crearon antes y ya pasó su vencimiento.
        creacion = AHORA if estado == "vigente" else AHORA - timedelta(minutes=30)
        # El descuento de estudiante (50 %) se aplica a una sola boleta, con medio peso hacia arriba (S-03).
        valor = precio * cantidad - (precio // 2 if descuento else 0)
        conexion.execute(
            insert(_reservas).values(
                identificador=identificador,
                identificador_evento=identificador_evento,
                identificador_localidad=clave,
                documento=documento,
                correo=correo,
                celular=celular,
                cantidad=cantidad,
                creacion=creacion,
                vencimiento=creacion + timedelta(minutes=10),
                estado=estado,
                valor=valor,
                descuento_aplicado=descuento,
            )
        )


def mostrar_resumen(conexion: Connection) -> None:
    # Cupo leído de la base: cuentan las pagadas y las vigentes que no han vencido a la hora AHORA.
    filas = conexion.execute(
        text(
            """
            SELECT e.identificador, e.estado, l.nombre, l.aforo, l.precio,
                   l.aforo - COALESCE(SUM(r.cantidad) FILTER (
                       WHERE r.estado = 'pagada' OR (r.estado = 'vigente' AND r.vencimiento > :ahora)
                   ), 0) AS cupo
            FROM eventos e
            JOIN localidades l ON l.identificador_evento = e.identificador
            LEFT JOIN reservas r ON r.identificador_localidad = l.identificador
            WHERE e.identificador IN :identificadores
            GROUP BY e.identificador, e.estado, l.identificador, l.nombre, l.aforo, l.precio
            ORDER BY l.identificador
            """
        ).bindparams(bindparam("identificadores", expanding=True)),
        {"ahora": AHORA, "identificadores": [evento[0] for evento in EVENTOS]},
    ).all()

    print(f"Datos de demostración cargados. Inicio de los eventos: {INICIO:%Y-%m-%d %H:%M}.")
    print(f"CU-05 (a las 10:03): reserva {RESERVA_PAGO}, documento {DOCUMENTO_PAGO}.")
    print(f"Ponga el reloj controlable en {AHORA:%Y-%m-%d %H:%M}.\n")
    print(f"{'Evento':<22} {'Estado':<10} {'Localidad':<13} {'Aforo':>5} {'Precio':>7} {'Cupo':>5}")
    for fila in filas:
        print(f"{fila.identificador:<22} {fila.estado:<10} {fila.nombre:<13} {fila.aforo:>5} {fila.precio:>7} {fila.cupo:>5}")

    print(f"\n{len(RESERVAS)} reservas cargadas. Compradores ficticios:")
    for documento, correo, celular, uso in COMPRADORES:
        print(f"  {documento}  {correo:<33} {celular}  {uso}")


if __name__ == "__main__":
    # La ejecución directa empieza en src/datos, pero los adaptadores se importan desde src.
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    main()
