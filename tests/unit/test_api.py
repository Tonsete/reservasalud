"""Pruebas unitarias de la capa HTTP montando la app con dobles (sin Docker)."""

from datetime import datetime

import pytest
from fastapi.testclient import TestClient

from citas_api.api.app import Dependencias, crear_app
from tests.unit.dobles import NotificadorEspia, RelojFijo, RepositorioEnMemoria

AHORA = datetime(2026, 11, 23, 9, 0)
LUNES_10 = "2026-11-30T10:00:00"


@pytest.fixture
def cliente_unit():
    deps = Dependencias(RepositorioEnMemoria(), NotificadorEspia(), RelojFijo(AHORA))
    with TestClient(crear_app(deps)) as c:
        yield c


def test_salud_y_especialidades(cliente_unit):
    assert cliente_unit.get("/salud").json() == {"estado": "ok"}
    r = cliente_unit.get("/especialidades")
    assert r.status_code == 200
    assert len(r.json()) == 3


def test_traduce_cita_no_encontrada_a_404(cliente_unit):
    r = cliente_unit.delete("/citas/999")

    assert r.status_code == 404
    assert r.json() == {"detail": "La cita no existe"}


def test_traduce_datos_no_validos_a_422(cliente_unit):
    r = cliente_unit.post(
        "/citas",
        json={
            "paciente": "Paciente Prueba",
            "telefono": "+34600111222",
            "especialidad": "traumatologia",
            "inicio": LUNES_10,
        },
    )

    assert r.status_code == 422
    assert r.json() == {"detail": "Especialidad desconocida"}


def test_traduce_sin_disponibilidad_a_409(cliente_unit):
    solicitud = {
        "paciente": "Paciente Prueba",
        "telefono": "+34600111222",
        "especialidad": "dermatologia",
        "inicio": LUNES_10,
    }
    assert cliente_unit.post("/citas", json=solicitud).status_code == 201
    assert cliente_unit.post("/citas", json=solicitud).status_code == 201

    r = cliente_unit.post("/citas", json=solicitud)

    assert r.status_code == 409
    assert r.json() == {"detail": "No hay profesionales libres"}


def test_reservar_cancelar_y_consultar_historial_por_http_sin_docker(cliente_unit):
    r_post = cliente_unit.post(
        "/citas",
        json={
            "paciente": "Paciente Prueba",
            "telefono": "+34 600 111 222",
            "especialidad": "cardiologia",
            "inicio": LUNES_10,
        },
    )
    assert r_post.status_code == 201
    cita_id = r_post.json()["id"]

    assert cliente_unit.delete(f"/citas/{cita_id}").status_code == 204
    r_hist = cliente_unit.get("/pacientes/+34600111222/citas")
    assert r_hist.status_code == 200
    assert r_hist.json()[0]["estado"] == "cancelada"
