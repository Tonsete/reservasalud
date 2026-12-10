"""Caracterización del horario de reservar (Parte E, paso E.3): clases y valores límite."""

from datetime import timedelta

import pytest

from tests.caracterizacion.conftest import dia_laborable, solicitud

FUERA = "Fuera del horario de consulta"


@pytest.mark.parametrize(
    ("hora", "minuto", "codigo", "detalle"),
    [
        # Clases de equivalencia (tabla 1 de la bitácora)
        (7, 0, 422, FUERA),
        (12, 15, 201, None),
        (20, 30, 422, FUERA),
        (10, 10, 422, "Las citas empiezan cada 15 minutos"),
        # Límite de apertura, 08:00 (tabla 2)
        (7, 45, 422, FUERA),
        (8, 0, 201, None),
        (8, 15, 201, None),
        # Límite del último inicio, 19:30 (tabla 2)
        (19, 15, 201, None),
        (19, 30, 201, None),
        (19, 45, 422, FUERA),
    ],
    ids=["07:00", "12:15", "20:30", "10:10", "07:45", "08:00", "08:15", "19:15", "19:30", "19:45"],
)
def test_horario_de_consulta(cliente, buzon_sms, hora, minuto, codigo, detalle):
    inicio = dia_laborable(hora=hora, minuto=minuto)

    r = cliente.post("/citas", json=solicitud(inicio=inicio.isoformat()))

    assert r.status_code == codigo
    if detalle is not None:
        assert r.json() == {"detail": detalle}
    assert len(buzon_sms.mensajes()) == (1 if codigo == 201 else 0)


def test_sabado_devuelve_422_sin_sms(cliente, buzon_sms):
    d = dia_laborable(dias_vista=14, hora=10)
    sabado = d + timedelta(days=5 - d.weekday())

    r = cliente.post("/citas", json=solicitud(inicio=sabado.isoformat()))

    assert r.status_code == 422
    assert r.json() == {"detail": "La consulta no abre en fin de semana"}
    assert buzon_sms.mensajes() == []


def test_cardiologia_a_las_19_30_termina_a_las_20_15_y_se_acepta(cliente):
    # Pregunta incómoda del E.3: reservar solo valida la hora de inicio, nunca la de fin.
    inicio = dia_laborable(hora=19, minuto=30)

    r = cliente.post(
        "/citas", json=solicitud(especialidad="cardiologia", inicio=inicio.isoformat())
    )

    assert r.status_code == 201
    assert r.json()["fin"] == inicio.replace(hour=20, minute=15).isoformat()
