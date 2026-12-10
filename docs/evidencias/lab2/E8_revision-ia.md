Herramienta: Antigravity (subagente de revisión independiente) · Fecha: 2026-12-10 · Medio: chat

### Revisión de Pull Request: `src/citas_api/servicio_citas.py`

A continuación detallo los problemas detectados antes de aprobar el cambio, cubriendo diseño (SOLID), integridad/concurrencia, seguridad, pruebas y estilo.

---

#### 1. Clase monolítica acoplada a HTTP, BD y SMTP
- **Líneas:** 12, 29–202
- **Principio o regla que incumple:** Diseño (SOLID — Principio de Responsabilidad Única, SRP) y separación de capas.
- **Gravedad:** Alta
- **Problema:** `ServicioCitas` asume al menos seis responsabilidades distintas: lectura de configuración (`os.environ`), creación/sembrado de esquema SQL, validación de entrada, reglas de negocio de reservas/cancelaciones, persistencia en PostgreSQL, envío de notificaciones SMTP y señalización de errores HTTP mediante `fastapi.HTTPException` (líneas 70, 72, 75, 79, 81, 83, 85, 87, 111, 150, 152, 154, 156). Cualquier cambio en el transporte HTTP, el motor de BD o el canal de avisos obliga a modificar esta clase.
- **Propuesta concreta de cambio:** Separar el código en componentes con una única responsabilidad:
  1. Esquemas de entrada/salida con Pydantic (`SolicitudReserva`, `CitaRespuesta`).
  2. Excepciones propias de dominio (`EspecialidadNoValidaError`, `SinDisponibilidadError`, `CancelacionFueraDePlazoError`) traducidas a `HTTPException` únicamente en los routers/handlers de FastAPI.
  3. Un repositorio (`RepositorioCitas`) para SQL y un servicio (`NotificadorSMS`) para envíos, dejando en `ServicioCitas` solo la orquestación de reglas de negocio.

---

#### 2. Acoplamiento directo a infraestructura y efectos secundarios en `__init__`
- **Líneas:** 30–38, 131, 172
- **Principio o regla que incumple:** Diseño (SOLID — Principio de Inversión de Dependencias, DIP) y Pruebas (testabilidad unitaria).
- **Gravedad:** Alta
- **Problema:** `__init__` lee `os.environ`, instancia `create_engine(url)` y ejecuta DDL/inserts contra la base de datos (`self.crear_tablas()`). Además, `reservar` y `cancelar` instancian directamente `smtplib.SMTP`. Esto hace imposible instanciar `ServicioCitas` en tests unitarios rápidos sin levantar PostgreSQL y un servidor SMTP (o recurrir a *monkeypatching* frágil).
- **Propuesta concreta de cambio:** Recibir las dependencias mediante inyección en el constructor usando abstracciones (`typing.Protocol`), por ejemplo:
  ```python
  class ServicioCitas:
      def __init__(
          self,
          repositorio: RepositorioCitas,
          notificador: Notificador,
          reloj: Callable[[], datetime],
      ) -> None: ...
  ```
  Extraer la inicialización del esquema fuera del constructor hacia migraciones (Alembic) y un *composition root* en el arranque de la aplicación.

---

#### 3. Credenciales de base de datos hardcodeadas como valor por defecto
- **Líneas:** 31–34
- **Principio o regla que incumple:** Seguridad (gestión de secretos / OWASP A07: Identification and Authentication Failures).
- **Gravedad:** Alta
- **Problema:** `DATABASE_URL` tiene un valor por defecto en el código fuente con usuario y contraseña en texto plano (`postgresql+psycopg://reservasalud:reservasalud@localhost:15432/reservasalud`). Si falta la variable de entorno en un despliegue, la aplicación intenta conectarse con credenciales conocidas en vez de fallar de forma segura, y se exponen credenciales en el repositorio.
- **Propuesta concreta de cambio:** Eliminar la URL con credenciales por defecto. Cargar la configuración mediante `pydantic-settings` (o `os.environ["DATABASE_URL"]`) para fallar explícitamente en el arranque (*fail-fast*) si no está definida, manteniendo valores de desarrollo únicamente en archivos `.env.example` sin secretos reales.

---

#### 4. Bug de solapamiento de citas y condición de carrera (TOCTOU) en la reserva
- **Líneas:** 93–119
- **Principio o regla que incumple:** Diseño / Integridad de datos y concurrencia.
- **Gravedad:** Alta
- **Problema:** Existen dos fallos críticos al asignar profesional:
  1. La consulta `WHERE profesional_id = :p AND inicio = :i AND estado = 'activa'` (líneas 102–103) solo verifica coincidencia exacta de `inicio`. Como las citas pueden empezar cada 15 minutos (línea 84) y duran 30 o 45 minutos (líneas 88–91), un profesional reservado de 10:00 a 10:45 se considera libre a las 10:15 y a las 10:30, generando solapamientos reales.
  2. Entre el `SELECT count(*)` y el `INSERT` no hay bloqueo ni restricción en BD: dos peticiones concurrentes pueden asignar al mismo profesional el mismo tramo horario.
- **Propuesta concreta de cambio:**
  1. Comprobar intersección de intervalos: `WHERE profesional_id = :p AND estado = 'activa' AND inicio < :fin AND fin > :inicio`.
  2. Añadir una restricción de exclusión en PostgreSQL (`EXCLUDE USING gist (profesional_id WITH =, tsrange(inicio, fin) WITH &&) WHERE (estado = 'activa')`) y/o bloquear la fila del profesional con `SELECT ... FOR UPDATE`, manejando `IntegrityError` si se produce colisión concurrente.

---

#### 5. Manejo inseguro de fechas (naive vs. aware), errores 500 y borde de cierre de consulta
- **Líneas:** 76–91, 153–155
- **Principio o regla que incumple:** Diseño (validación de invariantes de dominio) y fiabilidad.
- **Gravedad:** Alta
- **Problema:**
  1. `datetime.fromisoformat(datos.get("inicio", ""))` acepta fechas con zona horaria (ej. `2026-05-01T10:00:00Z` o `+02:00`), pero `datetime.now()` devuelve un `datetime` *naive*. Al compararlos en las líneas 80, 153 o 155 se lanza `TypeError` (error 500).
  2. Si `datos.get("inicio")` es `None` o no es `str`, `fromisoformat` lanza `TypeError` (no capturado por `except ValueError`).
  3. La línea 84 valida `minute % 15 != 0 or second != 0`, pero omite `microsecond != 0`.
  4. La línea 86 permite `inicio = 19:30` para cardiología (45 min), terminando a las `20:15`, superando el horario implícito de cierre (`20:00`).
- **Propuesta concreta de cambio:** Normalizar todas las fechas a la zona horaria de la clínica (`ZoneInfo("Europe/Madrid")`) o a UTC con columnas `TIMESTAMPTZ`, validar `inicio.microsecond == 0`, comprobar `fin.time() <= time(20, 0)` (y mismo día), y delegar el parseo de tipos a un modelo Pydantic.

---

#### 6. Envío SMTP sin cifrado/autenticación, sin context manager y fuera de consistencia transaccional
- **Líneas:** 122–133, 163–174
- **Principio o regla que incumple:** Seguridad (datos en tránsito sin cifrar), fiabilidad y gestión de recursos.
- **Gravedad:** Alta
- **Problema:**
  1. Se usa `smtplib.SMTP` sin `starttls()`/`SMTP_SSL` ni autenticación, enviando datos personales y de salud (especialidad, fecha, teléfono, profesional) en texto claro.
  2. No se emplea `with smtplib.SMTP(...) as s:`: si `send_message` falla, la conexión no se cierra con `quit()`.
  3. El envío ocurre tras el `commit` de la transacción sin manejo de fallos: si el servidor SMTP cae o vence el timeout, la cita ya fue guardada/cancelada en BD, pero la API responde con error 500, induciendo reintentos duplicados del cliente.
- **Propuesta concreta de cambio:** Encapsular el envío en un adaptador `NotificadorSMTP` usando `with smtplib.SMTP(...) as s:` con TLS (`starttls()`) y credenciales configurables; desacoplar la notificación mediante un patrón *Outbox* o cola de tareas (o, como mínimo, registrar el fallo y reintentar de forma asíncrona sin fallar la operación ya confirmada en BD).

---

#### 7. Violación de OCP por lógica duplicada de duración por especialidad
- **Líneas:** 15, 88–91
- **Principio o regla que incumple:** Diseño (SOLID — Principio Abierto/Cerrado, OCP) y DRY.
- **Gravedad:** Media
- **Problema:** Aunque `DURACIONES` define los minutos por especialidad en la línea 15, en las líneas 88–91 se vuelve a hardcodear la regla con `if esp == "cardiologia": ... else: ...`. Añadir una nueva especialidad (por ejemplo, `neurologia: 60`) en `DURACIONES` provocará que silenciosamente se le asignen 30 minutos salvo que también se modifique `reservar()`.
- **Propuesta concreta de cambio:** Sustituir las líneas 88–91 por:
  ```python
  fin = inicio + timedelta(minutes=DURACIONES[esp])
  ```
  Y a medio plazo mover la configuración de especialidades y duraciones a base de datos o a una tabla de dominio inyectable.

---

#### 8. Validación insuficiente de entradas y posible fuga de datos sensibles en `historial`
- **Líneas:** 71–75, 176–185
- **Principio o regla que incumple:** Seguridad (validación de entrada y control de acceso / OWASP A01: Broken Access Control).
- **Gravedad:** Media
- **Problema:**
  1. `datos["telefono"].replace(" ", "")` (línea 73) lanza `AttributeError` si `telefono` no es `str`.
  2. `tel.lstrip("+").isdigit()` (línea 74) acepta entradas malformadas como `+++123456789` o dígitos Unicode no ASCII (`"²"`), y no limita longitud máxima ni normaliza prefijos (`600111222` vs `+34600111222`), haciendo que `historial` no encuentre citas del mismo paciente.
  3. `datos.get("paciente")` (línea 71) acepta cadenas con solo espacios (`"   "`) o de tamaño ilimitado.
  4. `historial(self, telefono)` devuelve todas las citas médicas asociadas a un número de teléfono sin ningún mecanismo de autenticación/autorización ni verificación de pertenencia (riesgo de IDOR sobre datos de salud).
- **Propuesta concreta de cambio:** Validar y normalizar el teléfono a formato E.164 con una expresión regular estricta ASCII (ej. `^\+?[0-9]{9,15}$` o la librería `phonenumbers`), validar `paciente` con `strip()`, longitud mínima y máxima (ej. `2..120`), y requerir en la capa de servicio/API un contexto de identidad autenticado que verifique que el solicitante tiene permiso para consultar ese teléfono.

---

#### 9. Acoplamiento directo a `datetime.now()` que dificulta pruebas deterministas
- **Líneas:** 80, 153, 155
- **Principio o regla que incumple:** Pruebas (determinismo y aislabilidad de tests) y consistencia temporal.
- **Gravedad:** Media
- **Problema:** Llamar directamente a `datetime.now()` impide probar de forma limpia y determinista casos límite (citas justo a 24 h 00 min vs. 23 h 59 min, cambio de día, fines de semana) sin parchear el módulo `datetime`. Además, en `cancelar` se invoca `datetime.now()` dos veces (líneas 153 y 155), evaluando dos instantes distintos dentro de la misma validación.
- **Propuesta concreta de cambio:** Inyectar una función reloj `clock: Callable[[], datetime]` en `ServicioCitas` y leer `ahora = self._clock()` una única vez al inicio de cada operación (`reservar` y `cancelar`).

---

#### 10. Condición de carrera en `crear_tablas` y en `cancelar`
- **Líneas:** 59–65, 144–161
- **Principio o regla que incumple:** Diseño / Concurrencia e idempotencia.
- **Gravedad:** Media
- **Problema:**
  1. En `crear_tablas` (líneas 59–65), si se inician varios workers de FastAPI/Uvicorn en paralelo, varios procesos pueden leer `n == 0` simultáneamente e insertar duplicados en `profesionales` al no haber restricción `UNIQUE`.
  2. En `cancelar` (líneas 145–161), se lee el estado con `SELECT` y luego se ejecuta `UPDATE ... WHERE id = :id` sin bloqueo (`FOR UPDATE`) ni condición `AND estado = 'activa'`. Dos peticiones simultáneas de cancelación pueden pasar ambas las validaciones y enviar dos SMS de cancelación.
- **Propuesta concreta de cambio:**
  1. Añadir `UNIQUE (nombre, especialidad)` en `profesionales` y usar `INSERT ... ON CONFLICT DO NOTHING` dentro de un script de *seed* fuera del arranque de la app.
  2. En `cancelar`, usar `SELECT ... FROM citas WHERE id = :id FOR UPDATE` dentro de la transacción (o `UPDATE citas SET estado = 'cancelada' WHERE id = :id AND estado = 'activa' RETURNING ...` verificando que afectó a 1 fila).

---

#### 11. Consultas N+1 y ausencia de índices en `historial` y `reservar`
- **Líneas:** 51–57, 94–109, 178–202
- **Principio o regla que incumple:** Diseño / Rendimiento de acceso a datos.
- **Gravedad:** Media
- **Problema:** En `historial` se lanza una consulta para las citas y después una consulta adicional por cada fila dentro del bucle `for` (líneas 187–191) para obtener el nombre del profesional (problema N+1). En `reservar` ocurre lo mismo al iterar por cada profesional ejecutando un `SELECT count(*)` individual (líneas 99–109). Tampoco existen índices en `citas(profesional_id, inicio)` ni `citas(telefono)`.
- **Propuesta concreta de cambio:** Reescribir `historial` con un único `JOIN`:
  ```sql
  SELECT c.id, p.nombre AS profesional, c.especialidad, c.inicio, c.fin, c.estado
  FROM citas c
  JOIN profesionales p ON p.id = c.profesional_id
  WHERE c.telefono = :t
  ORDER BY c.inicio
  ```
  En `reservar`, localizar el primer profesional disponible en una sola consulta con `NOT EXISTS`. Crear índices en `citas(telefono)` y en `(profesional_id, inicio, fin) WHERE estado = 'activa'`.

---

#### 12. Código duplicado en el envío de avisos y concatenación manual de cadenas
- **Líneas:** 122–133, 163–174
- **Principio o regla que incumple:** Estilo (PEP 8 / Python idiomático) y Principio DRY.
- **Gravedad:** Baja
- **Problema:** La creación de `EmailMessage`, el remitente `"avisos@reservasalud.test"`, el dominio `"@sms.reservasalud.test"` y el bloque SMTP están copiados casi idénticos en `reservar` y `cancelar`. Además, los textos se arman concatenando strings con `+` y `str(...)` (líneas 127–129 y 168–170), reduciendo legibilidad.
- **Propuesta concreta de cambio:** Extraer un método privado o clase notificadora `_enviar_sms(telefono: str, asunto: str, cuerpo: str)` con remitente y dominio configurables, y sustituir la concatenación por *f-strings*, por ejemplo:
  ```python
  cuerpo = (
      f"ReservaSalud: cita de {esp} el {inicio:%d/%m/%Y} "
      f"a las {inicio:%H:%M} con {elegido.nombre}. Ref. {nuevo_id}"
  )
  ```

---

#### 13. Ausencia de *type hints*, nombres poco descriptivos, docstrings y logging
- **Líneas:** 29–202
- **Principio o regla que incumple:** Estilo y mantenibilidad (PEP 484, PEP 257, observabilidad).
- **Gravedad:** Baja
- **Problema:** Ningún método declara anotaciones de tipo (ni parámetros ni retornos), los contratos de entrada/salida son diccionarios sin estructura y faltan docstrings en métodos públicos. Se utilizan identificadores crípticos de una letra (`n`, `p`, `f`, `s`, `esp`, `tel`), y no existe ningún `logging` estructurado para auditar reservas, cancelaciones o errores de integración.
- **Propuesta concreta de cambio:** Añadir *type hints* completos verificables con `mypy`/`pyright`, renombrar variables a nombres semánticos (`num_profesionales`, `profesional`, `cita`, `smtp_client`), documentar los contratos de los métodos públicos con docstrings concisos e incorporar `logging.getLogger(__name__)` registrando eventos clave (evitando volcar PII sin enmascarar en los logs).
