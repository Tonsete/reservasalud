# ADR-0003: Eliminar python-multipart en lugar de actualizarla

- **Estado:** Aceptada
- **Fecha:** 2026-12-10
- **Decisores:** Autor del servicio, revisor asignado y profesor como Tech Lead

## Contexto

Al activar el gate `G1 · SCA (Trivy)` en el PR #26, Trivy bloqueó el pipeline al encontrar **4 vulnerabilidades altas** con corrección disponible en `python-multipart==0.0.17` (`CVE-2024-53981`, `CVE-2026-24486`, `CVE-2026-42561` y `CVE-2026-53539`, evidencia `E13a`). Al mismo tiempo, Dependabot abrió automáticamente el PR #5 proponiendo subir el paquete a `0.0.31`.

Antes de decidir comprobé si `citas-api` usa realmente esa librería:

- `grep -rn "multipart\|Form(\|UploadFile" src/` no encontró ningún uso en el código.
- `git log --oneline -- requirements.in` mostró que entró en el commit `af6ec61` («wip justificantes») para una función de subida de justificantes médicos que quedó aplazada.
- `pip show python-multipart | grep -i required-by` salió vacío: ninguna otra dependencia instalada la necesita.

## Opciones consideradas

1. **Actualizar `python-multipart` a `0.0.31` (fusionando el PR #5 de Dependabot).** Cerraría las cuatro CVE actuales, pero mantendría en producción y en el lockfile una librería que nadie utiliza, con el riesgo de futuras CVE y actualizaciones innecesarias.
2. **Eliminar `python-multipart` de `requirements.in` y regenerar `requirements.txt`.** Elimina por completo las cuatro vulnerabilidades y reduce la superficie de ataque y el tamaño del entorno sin afectar a ninguna funcionalidad actual.
3. **Aceptar el riesgo temporalmente y documentarlo.** No tiene sentido aceptar cuatro vulnerabilidades altas (incluida escritura arbitraria de archivos y DoS) por un paquete que ni siquiera se usa.

## Decisión

He elegido **eliminar `python-multipart`** de `requirements.in`, regenerar el lockfile con `pip-compile --strip-extras requirements.in -o requirements.txt`, desinstalarla del entorno virtual y comprobar que las 49 pruebas (caracterización y unitarias) siguen en verde. El PR #5 de Dependabot se cierra sin fusionar enlazando esta ADR y el PR #26.

## Consecuencias

- **A favor:** desaparecen las 4 CVE altas, `G1 · SCA (Trivy)` pasa en verde, las alertas de Dependabot se cierran solas al fusionar en `main` y la cadena de suministro queda más limpia.
- **Lo que acepto pagar:** si en un laboratorio futuro se retoma la subida de justificantes médicos con `Form` o `UploadFile` de FastAPI, habrá que volver a añadir `python-multipart` en su versión vigente y pasar los gates de seguridad.
- **Cómo sabré si me equivoqué:** si alguna prueba o endpoint de FastAPI fallara por falta de soporte multipart (comprobado en local y en CI antes de fusionar).
