He leído la política de uso de IA de la asignatura.

# Declaración de uso de IA · Lab 2 · E020

## Entrada 1

- **Herramienta:** Claude (Anthropic), en claude.ai, usado como tutor por chat
- **Prompt (literal, copiado tal cual):**
  - «ayudame a hacer este laboratorio de calidad, tu me pones los comandos (adaptados a mi terminal de mac) y me los vás explicando junto con el paso por paso de lo que hace en cada ocasión»
- **Código recibido (el fragmento, o la ruta del archivo donde está):** órdenes de terminal para adaptar el entorno virtual en macOS y configurar Git (no son archivos del repositorio; el resto de órdenes ejecutadas son las de la guía):
  ```bash
  brew install python@3.12
  mv ~/Downloads/"CS - LAB 2"/reservasalud ~/reservasalud
  python3.12 -m venv .venv
  .venv/bin/pip install -r requirements.txt -r requirements-dev.txt
  .venv/bin/pip install --no-deps -e .
  echo .DS_Store >> ~/.gitignore_global && git config --global core.excludesfile ~/.gitignore_global
  git config --global user.email "$(gh api user --jq '"\(.id)+\(.login)@users.noreply.github.com"')"
  git config --global fetch.prune true
  ```
- **Dónde lo usé (parte, archivo o pregunta):** Parte 0, Parte A (pasos A.1 a A.7) y adelanto de la creación del entorno virtual del Paso B.1, en mi Mac
- **Propósito (para qué lo necesitaba):** La guía está pensada para Ubuntu en WSL2 y trabajo en macOS. En mi Mac tenía Python 3.15 como versión por defecto, pero el proyecto y la evidencia E1 requieren Python 3.12, así que instalé Python 3.12 con Homebrew, moví el repositorio desde Descargas a mi carpeta de usuario, adelanté la creación del entorno virtual .venv (sustituyendo make entorno del Paso B.1) y configuré Git para evitar subir .DS_Store, usar el correo noreply de GitHub en los commits y limpiar referencias remotas borradas.
- **Qué hace (con mis palabras; línea a línea si es corto):**
  - `brew install python@3.12`: instala Python 3.12 con Homebrew, al lado del 3.15 del sistema. En mi caso ya lo tenía (3.12.16), así que no cambió nada.
  - `mv ~/Downloads/"CS - LAB 2"/reservasalud ~/reservasalud`: saca el repo de Descargas, cuya carpeta tiene espacios en el nombre, y lo deja en `~/reservasalud`, como en la guía.
  - `python3.12 -m venv .venv`: crea un entorno virtual en `.venv` usando Python 3.12 para aislar el proyecto del Python 3.15 que tenía en el sistema. Después, al activarlo con `source .venv/bin/activate`, `python3` apunta a esa versión 3.12.
  - `.venv/bin/pip install -r requirements.txt -r requirements-dev.txt`: instala dentro del entorno virtual las dependencias fijadas de la API (FastAPI, SQLAlchemy, psycopg, etc.) y las de desarrollo (pytest, ruff, import-linter, pre-commit, pip-tools).
  - `.venv/bin/pip install --no-deps -e .`: instala el paquete `citas_api` en modo editable apuntando a `src/` para que cualquier cambio se refleje sin reinstalar. La opción `--no-deps` evita reinstalar dependencias ya fijadas en el paso anterior.
  - `echo .DS_Store >> ~/.gitignore_global && git config --global core.excludesfile ~/.gitignore_global`: añade `.DS_Store` (archivos que genera Finder en macOS) a un `.gitignore` global de Git para no incluirlos por error en los commits.
  - `git config --global user.email "$(gh api user --jq '"\(.id)+\(.login)@users.noreply.github.com"')"`: consulta mi id y usuario de GitHub mediante la CLI `gh`, construye el correo `119862033+Tonsete@users.noreply.github.com` y lo configura en Git para vincular los commits a mi cuenta sin exponer mi correo personal en un repositorio público.
  - `git config --global fetch.prune true`: hace que cada `git fetch` o `git pull` limpie en mi copia local las referencias de seguimiento remoto (`origin/...`) de ramas que ya se eliminaron en GitHub (sin borrar mis ramas locales).
- **Evidencia de ejecución:**
  - `E1` (`docs/evidencias/lab2/E1_20261203T195746Z.txt`): muestra `python3` en versión `3.12.16` usando el entorno virtual activado.
  - Historial de commits y PR de la Parte A en el repositorio: los commits aparecen asociados a `119862033+Tonsete@users.noreply.github.com` y sin archivos `.DS_Store`.
  - Las dependencias instaladas en `.venv` se comprueban al ejecutar la aplicación y herramientas en las partes siguientes.

## Entrada 2

- **Herramienta:** Claude (Anthropic), en claude.ai, usado como tutor por chat
- **Prompt (literal, copiado tal cual):**
  - «para el texto que tengas que poner sigue la politica de ia del documento y rellename solo lo que puedas rellenar tu, en tono de estudiante»
  - «cual es mi codigo?»
  - *(Nota: además envié salidas de terminal y capturas de GitHub de la Parte 0 a la A.7 para comprobar que los resultados coincidían con la guía.)*
- **Código recibido (el fragmento, o la ruta del archivo donde está):** no aplica
- **Dónde lo usé (parte, archivo o pregunta):** Parte 0, Parte A (pasos A.1 a A.7) y dudas sobre cómo estructurar `docs/lab2-ia.md`
- **Propósito (para qué lo necesitaba):** Comprobar si mis salidas de terminal y configuración en GitHub de la Parte 0 a la A.7 coincidían con lo que pide la guía, resolver dudas sobre qué había que declarar en `docs/lab2-ia.md` y confirmar mi código de clase (E020) para rellenar los archivos del Paso A.7.
- **Qué hace (con mis palabras; línea a línea si es corto):** Uso exclusivo como tutor para verificar salidas paso a paso y revisar el formato de esta declaración; la explicación final de los comandos y el trabajo del repositorio los he revisado y verificado en mi entorno.
- **Evidencia de ejecución:** no aplica

## Entrada 3

- **Herramienta:** Claude (Anthropic), en claude.ai, usado como revisor por chat
- **Prompt (literal, copiado tal cual):**
  - *(sin texto propio: adjunté el borrador v0.1 de `PLAN-ACS.md` como archivo y pegué debajo el borrador de `0001-arquitectura-hexagonal.md`)*
  - «pero metemelo en un comando de terminal»
  - «pero lo estas viendo en `/Users/antonio/reservasalud`: ?»
  - «miralos en la ruta que te he pasado y dime si está bien, porque ahi los he guardado»
  - «ya esta»
  - «revisalo ahora»
  - «revisalo, porque lo de chatgpt es un error, ahora creo que esta solucionado»
- **Código recibido (el fragmento, o la ruta del archivo donde está):**
  ```bash
  sed -i '' 's/Sonar Way/Sonar way/g' docs/quality/PLAN-ACS.md
  grep -n "Sonar w" docs/quality/PLAN-ACS.md
  ```
- **Dónde lo usé (parte, archivo o pregunta):** Parte D, en `docs/quality/PLAN-ACS.md` y `docs/adr/0001-arquitectura-hexagonal.md`. Claude leyó esos archivos y `docs/lab2-ia.md` en mi Mac, con mi permiso, para revisarlos.
- **Propósito (para qué lo necesitaba):** Quería que Claude revisara el plan y la ADR que había preparado para comprobar si estaban bien y si coincidían con lo que pedía la guía. También le pedí ayuda para corregir cómo aparecía escrito «Sonar way».
- **Qué hace (con mis palabras; línea a línea si es corto):** `sed` cambia «Sonar Way» por «Sonar way» directamente en el archivo. Después, `grep -n` busca las líneas que contienen «Sonar w» y muestra también su número, para comprobar que el cambio quedó hecho en la línea 93.
- **Evidencia de ejecución:** salida del `grep`, que muestra la línea 93 de `PLAN-ACS.md` con «Sonar way».
## Entrada 4

- **Herramienta:** Claude (Anthropic), en claude.ai, usado como tutor por chat
- **Prompt (literal, copiado tal cual):**
  - *(pegué la salida de `pytest -m caracterizacion -v` con la prueba de ejemplo en verde)*
  - *(pegué la salida de pytest de `test_reservar.py` con 12 passed)*
  - «ya he añadido las tablas»
  - *(pegué la salida de pytest de `test_horario.py` con 12 passed)*
- **Código recibido (el fragmento, o la ruta del archivo donde está):** `tests/caracterizacion/test_reservar.py`, `tests/caracterizacion/test_horario.py` y `tests/caracterizacion/test_cancelar_historial.py`; además, la orden `gh issue create` del Issue #11 y el `sed` que puso su número en el comentario de la prueba.
- **Dónde lo usé (parte, archivo o pregunta):** Parte E, pasos E.2, E.3 y E.4. Los valores de `test_horario.py` salen de mis tablas de la bitácora; Claude leyó `docs/lab2-bitacora.md` en mi Mac, con mi permiso, para revisarlas.
- **Propósito (para qué lo necesitaba):** Necesitaba montar la suite de pruebas de caracterización de los pasos E.2, E.3 y E.4 antes de tocar nada del código heredado, para dejar fijado cómo responde hoy la API (códigos HTTP, cuerpo JSON y si envía o no SMS a Mailpit) y poder refactorizar después en la Parte G sabiendo al momento si rompo algo. También quería dejar registrado en un Issue de GitHub el fallo del solapamiento en cardiología sin mezclarlo todavía con estos cambios, como pide la guía.
- **Qué hace (con mis palabras; línea a línea si es corto):**
  - `test_reservar.py`: usa las utilidades de `conftest.py` (`cliente`, que vacía la tabla `citas` y el buzón antes de cada test, `buzon_sms`, `dia_laborable` y `solicitud`) para fijar lo que hace `POST /citas`. Comprueba que cardiología dura 45 minutos, que si una hora está ocupada pasa al siguiente profesional y cuando no quedan libres devuelve 409 sin mandar otro SMS, que normaliza los espacios del teléfono y que el texto del SMS coincide entero. Con `parametrize` agrupa los seis casos de entrada no válida (422 y buzón vacío), y en la última prueba fija que dos citas de cardiología a las 10:00 y a las 10:15 se asignan las dos a la Dra. Ferrer aunque se pisen, porque `reservar` solo mira si coincide `inicio`.
  - `gh issue create` y `sed`: el primero abre el Issue #11 en GitHub describiendo ese solapamiento de cardiología para corregirlo más adelante en un PR aparte, y `sed` actualiza el comentario de `test_reservar.py` para dejar apuntado el número `#11`.
  - `test_horario.py`: pasa mis dos tablas del E.3 a código. Con `parametrize` prueba diez horas en día laborable (las cuatro clases de equivalencia y los seis valores límite de `08:00` y `19:30` con paso de 15 minutos) comprobando código 201 o 422, mensaje de error y que solo salga SMS cuando la cita es válida. Aparte prueba un sábado calculado con `timedelta` (422 sin SMS) y una cita de cardiología a las `19:30`, comprobando que termina a las `20:15` y aun así devuelve 201 porque solo se valida la hora de inicio.
  - `test_cancelar_historial.py`: caracteriza `DELETE /citas/{id}`, el historial y `/especialidades`. Comprueba que cancelar con margen devuelve 204 y manda el SMS de cancelación, que cancelar dos veces da 409, que una cita inexistente da 404 sin SMS y que cancelar libera el hueco para volver a reservar. También verifica que el historial sale ordenado por fecha de inicio con su campo `estado` (`activa` o `cancelada`), que un paciente sin citas recibe `[]` y que `/especialidades` devuelve las tres con sus minutos.
- **Evidencia de ejecución:** salida de `pytest -m caracterizacion -v` con 32 passed; la E6 se guardará en el Paso E.5.

## Entrada 5

- **Herramienta:** Claude (Anthropic), en claude.ai, usado como tutor por chat
- **Prompt (literal, copiado tal cual):**
  - *(pegué la salida de la creación del PR #13; Claude me propuso empezar el Paso E.5)*
  - *(pegué la salida de `pytest` con la prueba de seguridad en rojo)*
  - *(pegué la salida de `git status --short`)*
  - «que pongo?»
- **Código recibido (el fragmento, o la ruta del archivo donde está):** `tests/caracterizacion/test_seguridad.py` (la prueba de la guía, con la sangría corregida); el script `python3` que cambió la consulta de `historial` en `src/citas_api/servicio_citas.py` (líneas 179-185); el texto de la descripción del PR `fix(seguridad)`.
- **Dónde lo usé (parte, archivo o pregunta):** Parte E, Paso E.5, en `src/citas_api/servicio_citas.py` y `tests/caracterizacion/test_seguridad.py`.
- **Propósito (para qué lo necesitaba):** Necesitaba cerrar la inyección SQL de `historial()` que encontré en el Paso C.5 siguiendo el orden del Paso E.5: escribir primero la prueba de seguridad para verla fallar y guardar la `E7a`, cambiar después la consulta a parámetros con nombre sin romper las 32 pruebas anteriores (`E7b` y `E6`), y dejar bien rellena la plantilla del PR de seguridad con la tabla de hallazgos corregidos.
- **Qué hace (con mis palabras; línea a línea si es corto):**
  - `test_seguridad.py`: reserva primero una cita con el teléfono `+34600111222` y luego llama a `GET /pacientes/x' OR '1'='1/citas`, comprobando que devuelva código 200 y `[]`. Con el código antiguo fallaba porque la condición inyectada hacía verdadera la cláusula `WHERE` y devolvía la cita del otro paciente; tras el cambio pasa y se queda como prueba de regresión.
  - Script `python3` sobre `servicio_citas.py` (líneas 179-185): quita el `f-string` que concatenaba `'{tel}'` dentro del SQL de `historial` y lo sustituye por un texto fijo con `:t` (`WHERE telefono = :t ORDER BY inicio`), pasando `{"t": tel}` aparte en `conn.execute(...)` para que el driver envíe el teléfono como parámetro y las comillas no puedan modificar la consulta.
  - Descripción del PR `fix(seguridad)`: completa los apartados de la plantilla del PR resumiendo la corrección, rellenando la tabla *Findings addressed* con la vulnerabilidad de inyección SQL registrada en el borrador de *advisory* del Paso C.5 y dejando referenciadas las evidencias `E7a`, `E7b` y `E6`.
- **Evidencia de ejecución:** `E7a` (prueba en rojo, código 1), `E7b` (en verde, código 0) y `E6` (suite completa, 33 passed, código 0).

## Entrada 6

- **Herramienta:** Antigravity, usado como agente de código en local
- **Prompt (literal, copiado tal cual):**
  - «vamos con todo lo que falta del lab»
  - «para el texto que tengas que poner sigue la politica de ia del documento y rellename solo lo que puedas rellenar tu, en tono de estudiante»
  - «te doy el ok»
  - *(pegué la salida de `gh secret list` después de generar el token en SonarQube Cloud y guardarlo en GitHub como secreto `SONAR_TOKEN`)*
  - *(fui confirmando en el chat cada vez que Marcos aprobaba los PR #26, #30 y #32)*
- **Código recibido (el fragmento, o la ruta del archivo donde está):** `docs/evidencias/lab2/E8_revision-ia.md` y `docs/revision-estructural.md` (Parte F); `src/citas_api/` reorganizado en `dominio/`, `aplicacion/`, `adaptadores/` y `api/`, más `tests/unit/` (Parte G); bloque `[tool.importlinter]` en `pyproject.toml` y `docs/adr/0002-arquitectura-como-prueba.md` (Parte H); `.pre-commit-config.yaml`, `.semgrep/reservasalud.yml`, `.github/workflows/calidad.yml`, `sonar-project.properties`, `.github/CODEOWNERS`, `docs/adr/0003-eliminar-python-multipart.md`, `requirements.in`/`requirements.txt`, cierre de `docs/quality/PLAN-ACS.md` y entradas finales de `docs/lab2-bitacora.md` e `INDICE.md` (Partes I y J).
- **Dónde lo usé (parte, archivo o pregunta):** Partes F, G, H, I y J (PR #18, #20, #22, #24, #26, #30 y #32, pruebas de fuego #27 y #28 cerradas sin fusionar y Release `v1.0.0`).
- **Propósito (para qué lo necesitaba):** Quería terminar lo que me quedaba del Lab 2 siguiendo el mismo orden de la guía (Issue, rama, commit y PR): hacer la revisión de la Parte F antes de borrar `servicio_citas.py`, separar la API en puertos y adaptadores sin romper las pruebas de caracterización, montar las pruebas unitarias con dobles y los contratos de `import-linter`, activar los gates G0 a G3 quitando `python-multipart` y cerrar la Release `v1.0.0` con todas las evidencias.
- **Qué hace (con mis palabras; línea a línea si es corto):**
  - Parte F (`docs/revision-estructural.md` y `E8_revision-ia.md`): guarda la revisión independiente hecha con el prompt de F.2 sobre `servicio_citas.py` y la compara con mi tabla SOLID, clasificando los trece comentarios con pruebas del código y de los tests (por ejemplo, el supuesto `AttributeError` con `telefono` no llega a ocurrir por HTTP porque `SolicitudCita` en `main.py` ya valida tipos con Pydantic).
  - Parte G (`src/citas_api/` y `tests/unit/`): parte el servicio heredado en cuatro carpetas (`dominio` con las reglas y los tres `Protocol`, `aplicacion` con los casos de uso recibiendo dependencias por constructor, `adaptadores` con PostgreSQL, SMTP y el reloj del sistema, y `api/app.py` con la raíz de composición y los puertos de red por defecto `15432` y `11025`). Separa `_validar_fecha_hora` para que ninguna función supere el límite de V(G) 7 de `RC-4` (la máxima queda en 6), borra `servicio_citas.py` manteniendo en verde las 33 pruebas de caracterización (`E9`) y añade 16 pruebas unitarias con un diccionario en memoria, un espía para los SMS y un reloj fijo (`RelojFijo`) que permiten probar sin Docker los tres bordes de las 24 horas (`24 h 01 min`, `24 h 00 min` y `23 h 59 min`).
  - Parte H (`pyproject.toml` y `ADR-0002`): añade los tres contratos de `import-linter` con `include_external_packages = true` para aislar `dominio` y `aplicacion` de frameworks e infraestructura; en la prueba de fuego (`E11a`) se comprueba que un import prohibido en `dominio/modelos.py` rompe también el contrato de `aplicacion` por dependencia transitiva.
  - Partes I y J (gates, `ADR-0003`, `PLAN-ACS.md` y Release `v1.0.0`): activa `pre-commit` en local con Ruff, Gitleaks e `import-linter`, que bloquean un secreto y un import prohibido (`E12a` y `E12b`), sube el workflow de CI con la regla propia de Semgrep en `.semgrep/reservasalud.yml`, Trivy y SonarQube Cloud, elimina `python-multipart` tras verla bloqueada por Trivy (`E13a`, y en verde en `E13b`) y cierra el PR #5 de Dependabot. Añade `CODEOWNERS` y endurece el ruleset `main protegida` para exigir aprobación y los cuatro checks; después comprueba que Semgrep bloquea un PR con SQL construido con cadenas (`E14a`) y que un PR sin aprobación no se puede fusionar (`E14b` y `E14c`). Actualiza `PLAN-ACS.md` con las métricas finales de `v1.0.0` (389 líneas, 0,0 % de deuda, 99,7 % de cobertura y 49 pruebas) y publica la Release `v1.0.0` con el `.tar.gz` y su `.sha256` (`E15`).
- **Evidencia de ejecución:** `E8` a `E15` en `docs/evidencias/lab2/` y `bash scripts/verificar_lab2.sh` con resultado `32 OK · 0 FALTA`.
