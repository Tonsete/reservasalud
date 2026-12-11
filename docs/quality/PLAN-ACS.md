# Plan de ACS · ReservaSalud · v0.1

<!--
Estructura basada en las diapositivas 3.8.3 y 3.8.4 del Tema 3.
Este documento explica el QUÉ y el PORQUÉ. El CÓMO ejecutable vive en
.github/workflows/, .pre-commit-config.yaml, pyproject.toml y el resto de la configuración.
Cada cambio de este plan entra por Pull Request.
-->

| Versión | Fecha | Autor | Cambios |
|---|---|---|---|
| 0.0 | — | — | Plantilla vacía |
| 0.1 | 2026-12-10 | E020 | Primera versión: secciones del Lab 2 |

## 1. Propósito, alcance y contexto · Lab 2

Este plan cubre citas-api, la API de reservas de ReservaSalud, una plataforma SaaS para clínicas privadas en España. La usan los pacientes para reservar, cancelar y consultar citas, y el personal de las clínicas para ofrecer esos servicios. La reserva y el historial son funciones especialmente delicadas porque manejan datos de salud.

La línea base que medí en la Parte C es esta:

| Medida | Línea base |
|---|---:|
| Líneas de código | 431 |
| Mantenibilidad SonarQube | A · 10 issues |
| Deuda técnica | 89 min · ratio 0,7 % |
| Seguridad | 7 issues · 0 hotspots; la inyección SQL de historial está marcada como Blocker por Sonar |
| Duplicación | 0,0 % |
| V(G) | reservar: 13 · cancelar: 5 |
| Puntuación de hotspot | servicio_citas.py: 240 · main.py: 15 (16 veces mayor) |
| Bus factor de servicio_citas.py | 80 % de los cambios son de Marta (8 de 10 commits) |
| Conventional Commits | 4 de 15 mensajes |
| Pruebas iniciales | 1 prueba de caracterización |

Con estos datos, estos son los primeros requisitos de calidad que quiero comprobar:

| ID | Característica | Requisito medible | Cómo lo comprobaré |
|---|---|---|---|
| RC-1 | Seguridad · Confidencialidad | No quedan vulnerabilidades altas o críticas abiertas después de su plazo de corrección. | Semgrep y Trivy en G1; SonarQube Cloud en G2; aviso privado para vulnerabilidades. |
| RC-2 | Mantenibilidad · Modularidad | Hay 0 contratos de arquitectura rotos en main. | import-linter en G0 y G1. |
| RC-3 | Mantenibilidad · Testabilidad | Todos los casos de uso pueden probarse con dobles, con Docker parado, y la suite unitaria pasa. | pytest para pruebas unitarias y evidencia E10b, ejecutada sin Docker. |
| RC-4 | Mantenibilidad · Analizabilidad | Las funciones nuevas o modificadas tienen V(G) ≤ 7. | Calculo V(G) con Ruff C901 y comparo el resultado con el límite de 7. En E5 usé `max-complexity=1` para que Ruff mostrara la complejidad de todas las funciones; esa salida no comprueba el límite de 7. C901 todavía no está activado en `pyproject.toml` ni forma parte del gate G0. Las excepciones heredadas se registran y se reducen al refactorizar. |
| RC-5 | Eficiencia de desempeño · Comportamiento temporal | En el Lab 5 dejaré definido y visible el SLI de éxito y el p95 de latencia de Reservar cita, con su SLO aprobado. | Panel de observabilidad y datos de producción de la ruta de reserva; el objetivo numérico se fijará en el Lab 5 tras medir la línea base. |

El límite de V(G) de RC-4 es más exigente que el valor habitual 10, pero lo elijo porque ya encontré una función con 13 caminos y otra con 5. Con 7 puedo mantener el código nuevo en un rango que todavía se pueda probar con un número razonable de casos. El objetivo del Lab 5 queda pendiente porque aún no tengo medidas de producción.

## 2. Marco normativo · Lab 2

- **RGPD:** las citas pueden revelar datos de salud, que pertenecen a categorías especiales. En pruebas usaré datos ficticios; no incluiré nombres, teléfonos ni detalles de pacientes reales en código, registros o prompts a una IA. También limitaré los datos de los logs a lo necesario y restringiré el acceso. Referencia: [Reglamento (UE) 2016/679, artículo 9](https://eur-lex.europa.eu/eli/reg/2016/679/oj).
- **Cyber Resilience Act (CRA):** en la Práctica 2 concluí que el CRA se aplica a productos de software comercializados en la UE. Si citas-api se ofrece como un SaaS autónomo, sin un producto digital instalado del que forme parte, normalmente queda fuera del alcance como producto; sí podría entrar si su backend fuera el tratamiento remoto necesario para que otro producto digital funcione. Aun así, uso sus prácticas de seguridad desde el diseño y gestión de vulnerabilidades como referencia. Referencia: [Reglamento (UE) 2024/2847](https://eur-lex.europa.eu/eli/reg/2024/2847/oj).
- **AI Act:** el caso de uso es una IA que sugiere huecos para citas. El Tema 3 lo clasifica como de riesgo mínimo; en el Lab 3 revisaré si esa clasificación sigue siendo válida y qué controles adicionales hacen falta. Referencia: [Reglamento (UE) 2024/1689](https://eur-lex.europa.eu/eli/reg/2024/1689/oj).
- **ENS:** no lo doy por aplicable ahora porque el caso es una clínica privada. Lo revisaré si el servicio pasa a trabajar para una administración pública.

## 3. Organización y roles · Lab 2

| Actividad | Autor E020 | Revisor marcosgaarciiia | Profesor · Tech Lead |
|---|---|---|---|
| Preparar cambio, pruebas y documentación | R/A | C | I |
| Revisar y aprobar el PR | C | R/A | I |
| Aprobar el plan, una ADR o una excepción de calidad | R | C | A |

R es quien realiza el trabajo, A quien responde por la decisión, C quien aporta criterio e I quien queda informado. CODEOWNERS y el ruleset de main hacen que la aprobación del revisor quede registrada antes de fusionar.

## 4. Objetivos de calidad (SLI, SLO y presupuesto de error) · Lab 5

Se completará en el Lab 5, después de medir Reservar cita en el entorno de producción.

## 5. Estándares y Definition of Done · Lab 2

Para dar un PR por terminado:

- El título sigue Conventional Commits y enlaza el Issue que explica el cambio.
- El PR tiene una sola finalidad, una descripción clara y los riesgos o cambios de seguridad que encontré.
- G0, G1 y G2 pasan y el revisor asignado aprueba el PR mediante G3.
- Las pruebas de caracterización siguen verdes; si el cambio modifica un comportamiento, lo explico y lo cubro con una prueba.
- Actualizo el plan, la ADR o la documentación cuando el cambio los afecta.
- Uso datos ficticios. Declaro la ayuda de IA en docs/lab2-ia.md y puedo explicar el código que haya recibido.
- No se fusiona directamente a main ni se salta un gate para hacer más rápido el cambio.

## 6. Estrategia de pruebas · Lab 2 (inicio) y Lab 3

Quiero seguir una pirámide: muchas pruebas unitarias rápidas, menos pruebas de integración y unas pocas pruebas de extremo a extremo. Ahora solo hay una prueba de caracterización, así que primero estoy fijando lo que hace el sistema antes de refactorizarlo.

Las pruebas unitarias de los casos de uso usarán dobles para el repositorio, el correo y el reloj; así se podrán ejecutar sin Docker. Las pruebas de integración comprobarán PostgreSQL y Mailpit. Dejaré las pruebas de extremo a extremo para los recorridos principales de la API. Todas usarán datos ficticios. En el Lab 3 completaré la política de cobertura y decidiré si el análisis de mutaciones sirve como gate; antes mediré una línea base para no elegir un porcentaje a ciegas.

## 7. Quality Gates · Lab 2 (G0–G3), Lab 3 (G5), Lab 4 (G4), Lab 5 (G6)

Cada gate tiene una condición visible, un umbral, una decisión de bloquear o avisar, una persona responsable y una evidencia que se puede revisar.

| Gate | Criterio y umbral | Acción | Responsable | Evidencia | Estado |
|---|---|---|---|---|---|
| G0 · antes de cada commit | Ruff pasa; Gitleaks encuentra 0 secretos; import-linter encuentra 0 contratos rotos. El umbral V(G) ≤ 7 de RC-4 se verifica con Ruff C901 al cerrar v1.0.0 (V(G) máx. = 6). | Hard: el hook bloquea el commit si falla. | Autor del cambio. | `.pre-commit-config.yaml` (hooks fijados por SHA) y evidencias `E12a` (Gitleaks) y `E12b` (`import-linter`). | Implantado · Lab 2 |
| G1 · cada PR | El workflow `calidad.yml` ejecuta Ruff (`check` y `format --check`), import-linter y pytest con cobertura; Semgrep ejecuta `p/python` y `.semgrep/reservasalud.yml`; Trivy bloquea CVE altas o críticas con corrección disponible (`ignore-unfixed`). | Hard: el ruleset `main protegida` bloquea la fusión si falla cualquier job. | Autor del PR; revisión del Tech Lead si hay excepción. | `.github/workflows/calidad.yml`, checks `G1 · Build, estilo, arquitectura y pruebas`, `G1 · SAST (Semgrep)` y `G1 · SCA (Trivy)`, y evidencias `E13a`, `E13b` y `E14a`. | Implantado · Lab 2 |
| G2 · calidad del código nuevo | Sonar way pasa para código nuevo: 0 bugs/vulnerabilidades nuevas, mantenibilidad A, 100 % de Security Hotspots revisados, cobertura ≥ 80 % y duplicación ≤ 3 %. | Hard: `sonar.qualitygate.wait=true` y check obligatorio en `main protegida`. | Autor del PR. | `sonar-project.properties`, check `G2 · SonarQube Cloud (Sonar way)` y evidencia `E13b`. | Implantado · Lab 2 |
| G3 · aprobación de cambios | Cada PR a main recibe al menos 1 aprobación del code owner asignado (que no sea el autor), conversaciones resueltas y rama actualizada con G1 y G2 en verde. | Hard: GitHub bloquea la fusión si falta aprobación o algún check. | Revisor marcosgaarciiia. | `.github/CODEOWNERS`, ruleset `main protegida` y evidencias `E14b` y `E14c`. | Implantado · Lab 2 |
| G4 · imagen y despliegue | Antes de desplegar, todas las imágenes tienen firma y SBOM; Trivy no encuentra vulnerabilidades críticas sin aceptar. | Hard para liberar. | Responsable de release y Tech Lead. | Firma, SBOM y resultado del pipeline de despliegue. | Planificado · Lab 4 |
| G5 · pruebas de nuevas funciones | Los recorridos críticos de pagos, portal y sugerencias de IA tienen pruebas de contrato e integración; el umbral de mutación se fijará después de medir la línea base del Lab 3. | Soft mientras se obtiene la línea base; luego hard para los recorridos acordados. | Autor y revisor del PR. | Informes de pruebas y de mutación de GitHub Actions. | Planificado · Lab 3 |
| G6 · SLO en producción | El SLO aprobado de Reservar cita se cumple y queda presupuesto de error disponible; el valor numérico se acordará con los datos del Lab 5. | Soft mientras se mide; después hard para continuar un rollout si se agota el presupuesto. | Tech Lead y responsable de operación. | Panel de SLI/SLO, alertas y registro del rollout. | Planificado · Lab 5 |

## 8. Seguridad y cadena de suministro · Lab 2 y Lab 4

Al terminar el Lab 2 tendré Gitleaks antes del commit, Semgrep y Trivy en cada PR, SonarQube Cloud para el código nuevo, Dependabot para avisos y propuestas de actualización, y avisos privados de GitHub para vulnerabilidades que no debo exponer en Issues públicos. En el Lab 4 añadiré la firma de imágenes y el SBOM.

| Severidad | Plazo para corregir |
|---|---|
| Crítica | 48 horas |
| Alta | 7 días |
| Media | 30 días |
| Baja | 90 días |

Mientras se corrige un hallazgo, lo registro, limito su exposición y sigo el plazo de corrección según su severidad. No pongo datos reales de pacientes en pruebas, logs o prompts.

## 9. Despliegue y gestión de cambios · Lab 4

Se completará en el Lab 4.

## 10. Observabilidad e incidentes · Lab 5

Se completará en el Lab 5.

## 11. Fiabilidad y resiliencia · Lab 5

Se completará en el Lab 5.

## 12. Métricas e informes · Lab 2 (línea base) y Lab 5

Guardaré los resultados como evidencias en el repositorio. La columna v1.0.0 se rellenará en la Parte J.

| Métrica | Línea base · Lab 2 | v1.0.0 · Parte J |
|---|---:|---:|
| Líneas de código | 431 | 389 |
| Mantenibilidad SonarQube · issues | A · 10 | A · 1 |
| Deuda técnica · ratio | 89 min · 0,7 % | 5 min · 0,0 % |
| Issues de seguridad · hotspots | 7 · 0 | 1 · 0 (inyección SQL cerrada, 0 bugs) |
| Duplicación | 0,0 % | 0,0 % |
| Cobertura de pruebas (SonarQube) | — (sin pruebas en CI) | 99,7 % |
| V(G) máxima con Ruff | 13 (`reservar`) · 5 (`cancelar`) | 6 (`_validar_fecha_hora`, cumple RC-4 ≤ 7) |
| Hotspot `servicio_citas.py` · arquitectura | 240 · 15 (16×) | Retirado · 3/3 contratos `import-linter` |
| Bus factor de `servicio_citas.py` | 80 % · Marta 8/10 | Mitigado: código repartido por capas + `CODEOWNERS` + ADR 0001–0003 |
| Mensajes Conventional Commits | 4/15 | 100 % de los PR nuevos del Lab 2 |
| Pruebas automáticas | 1 | 49 (33 caracterización + 16 unitarias sin Docker) |

En el Lab 5 añadiré los SLI y SLO de producción y revisaré si las medidas de calidad mejoraron respecto a esta línea base.

## 13. Riesgos · Lab 2

| Riesgo | Probabilidad | Impacto | Qué haré |
|---|---|---|---|
| El conocimiento de servicio_citas.py depende mucho de Marta: hizo el 80 % de sus cambios. | Alta | Alto | Mantendré revisiones entre compañeros, documentaré decisiones en ADR y separaré el servicio en módulos más pequeños. |
| La inyección SQL de historial permite leer citas de otros pacientes. | Alta | Alto | Mantendré el aviso privado, corregiré con consulta parametrizada y añadiré primero una prueba de regresión; el plazo elegido para alta es 7 días. |
| Las dependencias directas de base de datos, SMTP y reloj hacen que una prueba unitaria necesite el entorno real. | Alta | Alto | Crearé puertos y usaré dobles; comprobaré con E10b que los casos de uso pasan con Docker parado. |
| La regla de cancelación depende de la hora real y puede hacer que una prueba sea inestable. | Media | Medio | Inyectaré un reloj controlable y probaré los límites de 24 horas. |

## 14. Mejora continua y revisión · Lab 2

Revisaré este plan al final de cada laboratorio y también cuando un PR cambie una regla de seguridad, un gate o una decisión de arquitectura. Yo prepararé la propuesta como autor; el revisor asignado la revisará y el profesor, como Tech Lead, aprobará cambios de alcance o excepciones. El historial quedará en las versiones de este archivo y en los PR de GitHub.
