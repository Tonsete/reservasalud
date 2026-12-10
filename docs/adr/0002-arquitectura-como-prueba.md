# ADR-0002: Comprobar la arquitectura automáticamente con import-linter

- **Estado:** Aceptada
- **Fecha:** 2026-12-10
- **Decisores:** Autor del servicio, revisor asignado y profesor como Tech Lead

## Contexto

En `ADR-0001` decidí separar `citas-api` en cuatro capas (`api`, `adaptadores`, `aplicacion` y `dominio`) para que las reglas de negocio y los casos de uso no dependan de FastAPI, SQLAlchemy ni `smtplib`. Además, el requisito `RC-2` del Plan de ACS v0.1 fija que en `main` debe haber **0 contratos de arquitectura rotos**.

El problema es que una arquitectura que solo existe en un documento se acaba degradando en cuanto alguien mete un `import` rápido para resolver un cambio con prisas, sobre todo si es una dependencia transitiva que no salta a la vista mirando solo el diff de un archivo.

## Opciones consideradas

1. **Contratos declarativos con `import-linter` en `pyproject.toml`.** Construye el grafo de importaciones del paquete `citas_api` (incluyendo paquetes externos con `include_external_packages = true`), valida el orden de capas (`layers`) y prohíbe módulos concretos (`forbidden`) de forma directa y transitiva. Se integra directo en G0 (`pre-commit`) y G1 (GitHub Actions).
2. **Solo revisión manual en los Pull Requests.** No añade ninguna herramienta ni configuración, pero depende de que el revisor se acuerde siempre de revisar todos los imports y no detecta bien dependencias transitivas cuando se toca un archivo intermedio.
3. **Escribir una prueba propia en Python con el módulo `ast`.** Da control total sin añadir dependencias externas, pero obliga a mantener nuestro propio código para seguir imports relativos, re-exportaciones y cadenas transitivas, reinventando algo que ya está resuelto y probado.

## Decisión

He elegido `import-linter` con tres contratos en `pyproject.toml`: uno de capas (`api > adaptadores > aplicacion > dominio`) y dos de módulos prohibidos (para aislar `dominio` y `aplicacion` de frameworks e infraestructura). Antes de darlo por bueno pasé una prueba de fuego metiendo `smtplib` y `sqlalchemy` en `dominio/modelos.py` (`E11a`) y comprobé que detecta tanto el fallo directo en el dominio como el transitivo en los casos de uso; al deshacerlo volvieron los tres contratos a verde (`E11b`).

## Consecuencias

- **A favor:** la arquitectura deja de ser una intención y se convierte en una prueba automática que falla en segundos en local (G0) y en CI (G1); además detecta dependencias transitivas.
- **Lo que acepto pagar:** hay que mantener la lista de `forbidden_modules` si el proyecto adopta nuevas librerías de infraestructura, y existe el riesgo de que alguien añada excepciones con `ignore_imports` en `pyproject.toml` sin justificarlo (para mitigarlo, `pyproject.toml` quedará protegido por `CODEOWNERS` en G3 y cualquier excepción requerirá una ADR).
- **Cómo sabré si me equivoqué:** revisaré esta decisión si `lint-imports` genera falsos positivos que bloqueen cambios válidos sin motivo, si tarda demasiado en G0, o si aparece una dependencia prohibida en `dominio` o `aplicacion` que los contratos no hayan cazado.
