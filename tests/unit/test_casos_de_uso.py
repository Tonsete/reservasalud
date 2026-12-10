"""Pruebas unitarias de los casos de uso: sin base de datos, sin red, sin reloj real."""

from datetime import datetime, timedelta

import pytest

from citas_api.aplicacion.citas import CancelarCita, ConsultarHistorial, ReservarCita
from citas_api.dominio.errores import (
    CitaNoEncontrada,
    DatosNoValidos,
    OperacionNoPermitida,
    SinDisponibilidad,
)
from tests.unit.dobles import NotificadorEspia, RelojFijo, RepositorioEnMemoria

AHORA = datetime(2026, 11, 23, 9, 0)  # lunes
LUNES_10 = "2026-11-30T10:00:00"


@pytest.fixture
def repo():
    return RepositorioEnMemoria()


@pytest.fixture
def espia():
    return NotificadorEspia()


@pytest.fixture
def reservar(repo, espia):
    return ReservarCita(repo, espia, RelojFijo(AHORA))


def test_reserva_asigna_primer_profesional_libre_y_notifica(reservar, espia):
    cita = reservar("Paciente Uno", "600 111 222", "dermatologia", LUNES_10)

    assert (cita.id, cita.profesional.nombre) == (1, "Dr. Pablo Santos")
    assert cita.fin == datetime(2026, 11, 30, 10, 30)
    assert espia.enviados == [
        (
            "600111222",
            "Cita confirmada",
            "ReservaSalud: cita de dermatologia el 30/11/2026 a las 10:00"
            " con Dr. Pablo Santos. Ref. 1",
        )
    ]


def test_segunda_reserva_a_la_misma_hora_va_al_siguiente(reservar):
    reservar("A", "600111222", "dermatologia", LUNES_10)

    assert reservar("B", "600111333", "dermatologia", LUNES_10).profesional.id == 5


def test_sin_profesionales_libres_lanza_sin_disponibilidad_y_no_notifica(reservar, espia):
    reservar("A", "600111222", "dermatologia", LUNES_10)
    reservar("B", "600111333", "dermatologia", LUNES_10)
    espia.enviados.clear()

    with pytest.raises(SinDisponibilidad, match="No hay profesionales libres"):
        reservar("C", "600111444", "dermatologia", LUNES_10)

    assert espia.enviados == []


def test_reserva_con_datos_no_validos_lanza_error_sin_notificar(reservar, espia):
    with pytest.raises(DatosNoValidos, match="Especialidad desconocida"):
        reservar("A", "600111222", "traumatologia", LUNES_10)

    assert espia.enviados == []


def test_cancelar_cita_inexistente_lanza_error_sin_sms(repo, espia):
    cancelar = CancelarCita(repo, espia, RelojFijo(AHORA))

    with pytest.raises(CitaNoEncontrada, match="La cita no existe"):
        cancelar(999)

    assert espia.enviados == []


def test_cancelar_cita_pasada_lanza_error_sin_sms(repo, espia, reservar):
    cita = reservar("Paciente Uno", "600111222", "dermatologia", LUNES_10)
    espia.enviados.clear()
    despues = RelojFijo(datetime(2026, 11, 30, 10, 1))
    cancelar = CancelarCita(repo, espia, despues)

    with pytest.raises(OperacionNoPermitida, match="La cita ya ha pasado"):
        cancelar(cita.id)

    assert espia.enviados == []


def test_cancelar_cita_ya_cancelada_lanza_error_sin_sms(repo, espia, reservar):
    cita = reservar("Paciente Uno", "600111222", "dermatologia", LUNES_10)
    cancelar = CancelarCita(repo, espia, RelojFijo(AHORA))
    cancelar(cita.id)
    espia.enviados.clear()

    with pytest.raises(OperacionNoPermitida, match="La cita ya estaba cancelada"):
        cancelar(cita.id)

    assert espia.enviados == []


@pytest.mark.parametrize(
    ("antelacion", "permitida"),
    [
        # Valores límite de la regla de 24 h (comprobar_cancelable usa < estricto):
        (timedelta(hours=24, minutes=1), True),
        (timedelta(hours=24), True),
        (timedelta(hours=23, minutes=59), False),
    ],
    ids=["24h01m-permitida", "24h00m-limite-permitida", "23h59m-rechazada"],
)
def test_cancelar_regla_24_horas_valores_limite(repo, espia, reservar, antelacion, permitida):
    cita = reservar("Paciente Uno", "600111222", "dermatologia", LUNES_10)
    espia.enviados.clear()
    momento = cita.inicio - antelacion
    cancelar = CancelarCita(repo, espia, RelojFijo(momento))

    if permitida:
        cancelar(cita.id)
        assert repo.obtener(cita.id).estado == "cancelada"
        assert len(espia.enviados) == 1
        assert espia.enviados[0][1] == "Cita cancelada"
    else:
        with pytest.raises(OperacionNoPermitida, match="Solo se puede cancelar con 24 horas"):
            cancelar(cita.id)
        assert repo.obtener(cita.id).estado == "activa"
        assert espia.enviados == []


def test_consultar_historial_normaliza_espacios_y_ordena(repo, reservar):
    reservar("Paciente Uno", "600 111 222", "dermatologia", "2026-12-01T10:00:00")
    reservar("Paciente Uno", "600 111 222", "cardiologia", LUNES_10)
    consultar = ConsultarHistorial(repo)

    citas = consultar("600 111 222")

    assert [c.especialidad for c in citas] == ["cardiologia", "dermatologia"]
