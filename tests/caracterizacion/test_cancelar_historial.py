"""Caracterización de la cancelación, el historial y las especialidades (Parte E, paso E.4)."""

from tests.caracterizacion.conftest import dia_laborable, solicitud


def test_cancelar_con_antelacion_devuelve_204_y_envia_sms(cliente, buzon_sms):
    inicio = dia_laborable(hora=10)
    cliente.post("/citas", json=solicitud(inicio=inicio.isoformat()))

    r = cliente.delete("/citas/1")

    assert r.status_code == 204
    assert buzon_sms.mensajes()[-1] == {
        "para": "34600111222@sms.reservasalud.test",
        "asunto": "Cita cancelada",
        "texto": (
            f"ReservaSalud: se ha cancelado su cita de dermatologia del {inicio:%d/%m/%Y}"
            " a las 10:00. Ref. 1"
        ),
    }


def test_cancelar_dos_veces_devuelve_409(cliente, buzon_sms):
    cliente.post("/citas", json=solicitud())
    cliente.delete("/citas/1")

    r = cliente.delete("/citas/1")

    assert r.status_code == 409
    assert r.json() == {"detail": "La cita ya estaba cancelada"}
    assert len(buzon_sms.mensajes()) == 2


def test_cancelar_cita_inexistente_devuelve_404(cliente, buzon_sms):
    r = cliente.delete("/citas/999")

    assert r.status_code == 404
    assert r.json() == {"detail": "La cita no existe"}
    assert buzon_sms.mensajes() == []


def test_cita_cancelada_libera_el_hueco(cliente):
    inicio = dia_laborable(hora=10).isoformat()
    cliente.post("/citas", json=solicitud(inicio=inicio))
    cliente.delete("/citas/1")

    r = cliente.post("/citas", json=solicitud(inicio=inicio))

    assert r.status_code == 201
    assert r.json()["profesional"] == "Dr. Pablo Santos"


def test_historial_ordenado_por_fecha_y_con_estado(cliente):
    mas_tarde = dia_laborable(dias_vista=14, hora=10)
    antes = dia_laborable(dias_vista=7, hora=9)
    cliente.post("/citas", json=solicitud(telefono="600111333", inicio=mas_tarde.isoformat()))
    cliente.post("/citas", json=solicitud(telefono="600111333", inicio=antes.isoformat()))
    cliente.delete("/citas/1")

    r = cliente.get("/pacientes/600111333/citas")

    assert r.status_code == 200
    assert r.json() == [
        {
            "id": 2,
            "profesional": "Dr. Pablo Santos",
            "especialidad": "dermatologia",
            "inicio": antes.isoformat(),
            "fin": antes.replace(minute=30).isoformat(),
            "estado": "activa",
        },
        {
            "id": 1,
            "profesional": "Dr. Pablo Santos",
            "especialidad": "dermatologia",
            "inicio": mas_tarde.isoformat(),
            "fin": mas_tarde.replace(minute=30).isoformat(),
            "estado": "cancelada",
        },
    ]


def test_paciente_sin_citas_recibe_lista_vacia(cliente):
    r = cliente.get("/pacientes/600999999/citas")

    assert r.status_code == 200
    assert r.json() == []


def test_especialidades_devuelve_las_tres_con_su_duracion(cliente):
    r = cliente.get("/especialidades")

    assert r.status_code == 200
    assert r.json() == [
        {"especialidad": "cardiologia", "duracion_min": 45},
        {"especialidad": "dermatologia", "duracion_min": 30},
        {"especialidad": "medicina_general", "duracion_min": 30},
    ]
