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
- **Propósito (para qué lo necesitaba):** Comprobar si mis salidas de terminal y configuración en GitHub de la Parte 0 a la A.7 coincidían con lo que pide la guía, resolver dudas sobre qué había que declarar en `docs/lab2-ia.md` y confirmar mi código de clase (E020) para rellenar los archivos del Paso A.7. No he usado texto generado en ninguna parte no permitida (respuestas ✎ de la bitácora, plan de ACS, ADR ni revisión estructural).
- **Qué hace (con mis palabras; línea a línea si es corto):** Uso exclusivo como tutor para verificar salidas paso a paso y revisar el formato de esta declaración; la explicación final de los comandos y el trabajo del repositorio los he revisado y verificado en mi entorno.
- **Evidencia de ejecución:** no aplica
