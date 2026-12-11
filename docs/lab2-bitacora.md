# Bitácora del Lab 2 · ReservaSalud

Una entrada por sesión: qué hice, qué medí, qué me bloqueó y cómo lo resolví.
Las cifras que pide la guía se copian aquí; el anexo de evidencias las referencia.

## Sesión 1 (Partes 0 a C)

### ✎ Parte 0: versiones y Compose 2.x

El 8 de diciembre volví a ejecutar los comandos para comprobar las versiones. Son las mismas que apunté en la E1 del día 3, pero esta vez el contenedor de Oracle estaba parado después de reiniciar el equipo. La salida fue:

```text
Python 3.12.16
Docker version 29.8.2, build 7fc2dff
Docker Compose version v5.5.0
GNU Make 3.81
CONTAINER ID   IMAGE                                                COMMAND                  CREATED       STATUS                        PORTS                                         NAMES
24355ec38065   container-registry.oracle.com/database/free:latest   "/bin/bash -c $SCRIP…"   6 weeks ago   Exited (255) 26 minutes ago   0.0.0.0:1521->1521/tcp, [::]:1521->1521/tcp   oralab-26ai
```

Para el proyecto estoy usando Python 3.12.16 en el entorno virtual, aunque en el Mac tengo instalado Python 3.15.2. También comprobé que `oralab-26ai` sigue existiendo, pero estaba detenido.

La guía pide Compose 2.x porque el proyecto y el Makefile usan `docker compose`, con espacio. La versión antigua era otro programa y no tiene la opción `--wait`, que sirve para esperar a que PostgreSQL y Mailpit estén listos. El proyecto también usa `compose.yaml` y la opción `service_healthy`. Mi versión es la 5.5.0, así que cumple ese requisito.

### ✎ A.7: copiar código de una IA o dejar que haga los commits

Yo entiendo que puedo usar código que me sugiera una IA si lo ejecuto, explico con mis palabras qué hace, digo para qué lo usé y adjunto el código y el prompt en `docs/lab2-ia.md`. Si cumplo esas condiciones, no me descuentan puntos. En cambio, si un agente hace mis commits, me descuentan el mayor valor entre el 35 % de la nota y 3 puntos. Por ejemplo, con un 9,0 de rúbrica, se me quedaría en 5,85 aunque supiera explicar el trabajo.

Me parece que la diferencia está en quién se hace responsable del resultado. Puedo pedir ayuda con código, pero luego tengo que probarlo y saber explicar qué hace. Los commits, en cambio, muestran los cambios que hice y las decisiones que tomé. Si los hace un agente, cuesta más demostrar que el trabajo es mío.

### ✎ B.3: reglas de negocio de `reservar` y `cancelar`

Fui probando distintas peticiones con `curl` y apunté los errores que devuelve la API.

**Al reservar:**

- 422 «Especialidad desconocida»: solo acepta `cardiologia`, `dermatologia` y `medicina_general`. Lo comprobé enviando `pediatria`.
- 422 «Faltan datos del paciente»: el nombre y el teléfono no pueden estar vacíos. Lo comprobé dejando vacío el nombre.
- 422 «Teléfono no válido»: al quitar los espacios y el `+` inicial, solo puede quedar un número formado por dígitos y con al menos nueve cifras. Lo comprobé con `123`.
- 422 «Fecha no válida»: la fecha tiene que ir en formato ISO 8601, `AAAA-MM-DDTHH:MM:SS`. Lo comprobé enviando `mañana`.
- 422 «No se puede reservar en el pasado»: la cita tiene que ser en el futuro. Lo comprobé usando una fecha pasada.
- 422 «La consulta no abre en fin de semana»: solo se puede reservar de lunes a viernes. Lo comprobé con un sábado.
- 422 «Las citas empiezan cada 15 minutos»: los minutos tienen que ser múltiplos de 15 y los segundos tienen que ser cero. Lo comprobé con las 12:10.
- 422 «Fuera del horario de consulta»: la hora tiene que estar entre las 08:00 y las 19:30, incluidos esos límites. Probé las 07:45 y las 19:45; las dos peticiones devolvieron este error.
- 409 «No hay profesionales libres»: si ya están ocupados todos los profesionales de esa especialidad para esa hora, no se puede reservar. Lo comprobé haciendo tres reservas de dermatología a la misma hora: las dos primeras se aceptaron y la tercera devolvió 409.
- Cuando todo está bien, la reserva devuelve 201. Cardiología dura 45 minutos; dermatología y medicina general duran 30.
- Para asignar profesional, el servicio los mira por orden de identificador y elige el primero que no tenga una cita activa que empiece justo a esa hora.

**Al cancelar:**

- 404 «La cita no existe»: no se encuentra la cita con ese identificador. Lo comprobé con la cita 999.
- 409 «La cita ya estaba cancelada»: no se puede cancelar otra vez una cita que ya está cancelada. Lo comprobé intentando cancelarla dos veces.
- 409 «La cita ya ha pasado»: no se puede cancelar una cita que ya empezó. No he podido probarlo desde la API porque tampoco me deja crear una cita en el pasado.
- 409 «Solo se puede cancelar con 24 horas de antelación»: si faltan menos de 24 horas para la cita, no se puede cancelar. Lo comprobé con una cita para el día siguiente.
- Si la cancelación funciona, la API responde 204 y no devuelve contenido.

### ✎ B.4: mapa de componentes y flechas rojas

```mermaid
flowchart LR
    Cliente[Navegador o curl] --> API[main.py / API HTTP]
    API --> Servicio[ServicioCitas]
    Servicio -->|SQLAlchemy| DB[(PostgreSQL)]
    Servicio -->|SMTP| Mailpit[Mailpit]
    Servicio -->|"datetime.now()"| Reloj[Reloj del sistema]
    linkStyle 2 stroke:#d33,stroke-width:3px
    linkStyle 3 stroke:#d33,stroke-width:3px
    linkStyle 4 stroke:#d33,stroke-width:3px
```

En el dibujo me salen tres flechas rojas: la de PostgreSQL, la de Mailpit por SMTP y la del reloj del sistema. Las dos primeras dependen de servicios externos y la hora puede cambiar aunque yo no toque el código.

El problema para probar `reservar` es que `ServicioCitas` crea esas dependencias directamente. Así, una prueba no puede pasarle una base de datos, un servidor de correo o un reloj falsos. Si no arranco Docker, la prueba intenta usar los servicios reales y falla. En la Parte G separaré esas dependencias para poder sustituirlas en las pruebas.

### ✎ C.1: línea base de SonarQube Cloud (rama `main`, 8 de diciembre, evidencia E4)

| Medida | Valor | Qué me dice |
|---|---|---|
| Lines of Code | 431 | Es un proyecto pequeño comparado con las 1200 líneas del ejemplo de la guía: tiene algo más de un tercio. |
| Maintainability rating y número de issues | A (1.0) · 10 issues | La A apunta a buena mantenibilidad, aunque no refleja del todo que `servicio_citas.py` tenga complejidad y dependencias que dan respeto al tocarlo. |
| Technical Debt | 89 min | Equivale a 1 hora y 29 minutos; parece poco para corregir los problemas de mantenibilidad que mide Sonar. |
| Technical Debt Ratio | 0,7 % | Está en el tramo A (hasta el 5 %); le faltan 4,3 puntos porcentuales para llegar al límite. |
| Security issues y Security Hotspots | 7 · 0 | Vi incidencias en `compose.yaml`, `Dockerfile` y `servicio_citas.py`; una es la inyección SQL de `historial()`. Sonar no marca hotspots abiertos. |
| Duplications | 0,0 % | Sonar no encontró líneas repetidas, así que no hay duplicaciones medibles en el código. |

### ✎ C.2: complejidad ciclomática

Conté cuatro decisiones en `cancelar`: si la cita existe, si ya está cancelada, si ya pasó y si faltan menos de 24 horas. Los `raise` y el `with` no cuentan. Por eso, **V(G) = 4 + 1 = 5**. Ruff también da 5 para `cancelar` y 13 para `reservar`. Como mínimo, necesitaría cinco pruebas para recorrer los caminos independientes de `cancelar` y trece para los de `reservar`.

Para el código nuevo propongo un límite de **7**. McCabe y Ruff suelen usar 10 como referencia, pero en equipos más estrictos se trabaja con valores de 5 a 7. Me quedo con 7 porque me parece un punto intermedio: `cancelar`, que tiene 5, lo cumpliría; `reservar`, con 13, habría que simplificarlo. Así el código nuevo sería más fácil de probar.

De esas cinco pruebas de `cancelar`, creo que puedo escribir tres sin controlar el reloj: una para una cita que no existe, otra para una cita que ya está cancelada y otra para cancelar una cita que todavía está a más de 24 horas. Las otras dos dependen de `datetime.now()`: comprobar que la cita ya pasó y que faltan menos de 24 horas. Para probar esas dos de forma fiable tendría que poder controlar el reloj.

### ✎ C.3: hotspots y bus factor

| Archivo | Cambios (commits) | Suma de V(G) | Cambios × V(G) |
|---|---:|---:|---:|
| `src/citas_api/servicio_citas.py` | 10 | 1 + 3 + 13 + 5 + 2 = 24 | 10 × 24 = 240 |
| `src/citas_api/main.py` | 3 | 1 + 1 + 1 + 1 + 1 = 5 | 3 × 5 = 15 |

El hotspot es `servicio_citas.py`: su puntuación es 240 frente a 15 de `main.py`, es decir, **16 veces más**. Cambia más que el otro archivo y además concentra más complejidad. Los mensajes de los commits también hablan de las reglas que he visto en B.3, como el horario, el teléfono, los fines de semana y la cancelación.

Marta hizo 8 de los 10 commits de `servicio_citas.py`, así que el **80 %** de los cambios son suyos. Si Marta se fuera o no estuviera disponible, puede que al resto le costara mantener este archivo: el historial muestra solo dos commits de Óscar y no sabemos cuánto conoce del código. Esto aumenta el riesgo de depender de una sola persona y ayuda a entender por qué nadie se atreve a tocarlo.

De los 15 mensajes de commit, **4 siguen Conventional Commits**. Parece que se usó ese formato algunas veces, pero no de forma constante.

### ✎ C.4: ratio de deuda técnica

Para el cálculo usé los datos de la E4: L = 431 líneas, D = 89 minutos y c = 30 minutos por línea. La deuda ya está en minutos, así que no tuve que convertirla.

**Fórmula:** Ratio = D / (c × L)

**Sustitución:** 30 × 431 = 12 930 min. Después, 89 ÷ 12 930 ≈ 0,00688; lo paso a porcentaje: 0,00688 × 100 = 0,688 % ≈ **0,69 %**, que redondeado a un decimal es **0,7 %**. Coincide con SonarQube.

Con un 0,7 %, el proyecto cae en la calificación **A**, porque está por debajo del 5 %. Pero no creo que esa nota explique del todo el miedo a tocar el código. En C.2 medí que `reservar` tiene V(G) 13; en C.3 vi que `servicio_citas.py` es un hotspot 16 veces mayor que `main.py` y que Marta hizo el 80 % de sus cambios; y en B.4 vimos que el servicio usa directamente tres dependencias externas: PostgreSQL, Mailpit y el reloj. El ratio solo cuenta *code smells*, así que no recoge bien esos otros problemas. Por eso Sonar le da una A, aunque haya motivos para tener cuidado al modificarlo.

### ✎ C.5: comprobar la inyección SQL

Primero consulté el historial normal y solo me devolvió la cita 2, que está cancelada. Después probé una entrada manipulada y la API devolvió las seis citas guardadas, también las de otros teléfonos. Así confirmé que el problema está en `historial()`: el teléfono se inserta directamente en la consulta SQL y se puede alterar la condición para que devuelva todos los registros. No he corregido la consulta; esa prueba y el arreglo corresponden a la Parte E.

Yo mantendría severidad **alta**, aunque entiendo por qué se podría considerar crítica: Sonar la marca como Blocker y afecta a datos de salud, que son una categoría especial del RGPD. En la prueba solo comprobé que se pueden leer citas de otros pacientes; no probé que se puedan modificar o borrar. Con acceso por red, sin privilegios ni interacción y confidencialidad alta, la puntuación CVSS sería **7,5**, que corresponde a alta. Según el plan, para una vulnerabilidad alta hay **7 días** para corregirla.

SonarQube sí la detectó: la regla **S3649** la clasifica como una incidencia de seguridad **Blocker** en la línea 179. Esa es la clasificación de Sonar; para el aviso he elegido alta por el impacto que comprobé.

También dejé guardado el borrador privado del aviso en GitHub con severidad alta. No lo publiqué ni pedí un CVE.

### Cómo fue la sesión

El 3 de diciembre preparé el entorno y publiqué el repositorio. También abrí los PR de la plantilla y de Dependabot, protegí `main` y guardé E1, E2 y E2b. Al principio me atasqué porque en el Mac tenía Python 3.15 y el proyecto pide 3.12. Además, el repo estaba en una carpeta con espacios y Git tenía mi correo personal; lo cambié a `noreply`. Al principio tampoco sabía cuál era mi código de clase.

El 8 de diciembre abrí y fusioné el PR #6 con la declaración de IA y las evidencias. Arranqué ReservaSalud, hice reservas, comprobé los SMS en Mailpit, guardé E3 y probé varias reglas con `curl`. Lo que me bloqueó fue que OrbStack no estaba arrancado después de reiniciar el equipo.

También hice el diagnóstico de la Parte C: importé el proyecto en SonarQube Cloud y guardé su línea base en la E4, medí la complejidad con Ruff y saqué los hotspots y el bus factor del historial para la E5. Después comprobé la inyección SQL del historial y dejé el aviso de seguridad como borrador privado. La primera vez que guardé la E5 (`E5_20261208T173348Z.txt`) terminó con código 127: esa terminal no tenía activado el entorno virtual y no encontraba `ruff`. Lo activé y repetí la orden; las otras dos E5 están bien.

## Sesión 2 (Partes D a F)

### ✎ E.3: partición de equivalencia y valores límite del horario

Antes de montar las tablas miré cómo valida las fechas `reservar` en `src/citas_api/servicio_citas.py`. En la línea 82 comprueba `inicio.weekday() >= 5` para rechazar sábados y domingos; en la línea 84 mira `inicio.minute % 15 != 0 or inicio.second != 0` para obligar a que las citas empiecen en múltiplos de 15 minutos (y con los segundos a cero); y en la línea 86 evalúa `inicio.time() < time(8, 0) or inicio.time() > time(19, 30)` para el horario de consulta.

Como esas comprobaciones van seguidas en ese orden, al elegir los casos de fuera de horario he tenido cuidado de poner siempre un día laborable y minutos múltiplos de 15. Si pusiera por ejemplo las `07:10` o un sábado a las `07:00`, la petición caería antes en el `if` de la línea 84 o en el de la 82, y en realidad no estaría probando la regla del horario de la línea 86.

| Clase de equivalencia de la hora de inicio | ¿Válida o no válida? | Representante elegido |
|---|---|---|
| Antes de la apertura | No válida (422 «Fuera del horario de consulta») | Día laborable a las `07:00` (`dia_laborable(hora=7, minuto=0)`), en punto para que no salte antes la línea 84 |
| Dentro del horario, en múltiplos de 15 minutos | Válida (201) | Día laborable a las `12:15` (`dia_laborable(hora=12, minuto=15)`), una hora central lejos de los bordes |
| Después del último inicio permitido | No válida (422 «Fuera del horario de consulta») | Día laborable a las `20:30` (`dia_laborable(hora=20, minuto=30)`), múltiplo de 15 para llegar a la línea 86 |
| Minuto que no es múltiplo de 15 | No válida (422 «Las citas empiezan cada 15 minutos») | Día laborable a las `10:10` (`dia_laborable(hora=10, minuto=10)`), dentro del horario para que solo falle la línea 84 |
| Sábado o domingo | No válida (422 «La consulta no abre en fin de semana») | Próximo sábado a las `10:00` (`dia_laborable(dias_vista=14, hora=10)` más `timedelta(days=5 - d.weekday())`), con hora válida para aislar la línea 82 |

Para los valores límite el paso tiene que ser de 15 minutos por la condición de la línea 84 (con un paso de 1 minuto, como `07:59` o `19:31`, devolvería el error de los 15 minutos en vez del de horario). Además, fijándome en la línea 86 vi que usa `<` y `>` estrictos, así que las `08:00` y las `19:30` exactas entran como válidas:

| Límite | Valor justo debajo | Valor en el límite | Valor justo encima |
|---|---|---|---|
| Apertura (08:00), con paso de 15 min | `07:45` (no válida, 422 porque es menor que `08:00`) | `08:00` (válida, 201 porque usa `<` y no `<=`) | `08:15` (válida, 201) |
| Último inicio (19:30), con paso de 15 min | `19:15` (válida, 201) | `19:30` (válida, 201 porque usa `>` y no `>=`) | `19:45` (no válida, 422 porque pasa de `19:30`) |

Revisando la línea 86 junto con las siguientes (88 a 91) también me di cuenta de que solo se comprueba `inicio.time()`, nunca a qué hora termina la cita. Si se reserva en cardiología a las `19:30`, como dura 45 minutos acaba a las `20:15` (más tarde de las `20:00`, cuando terminaría una cita normal de 30 minutos), pero la API la acepta igual con un 201.

### ✎ E.4: la regla de las 24 horas al cancelar

En `test_cancelar_historial.py` no he metido una prueba para el rechazo por cancelar con menos de 24 horas de antelación (`409 «Solo se puede cancelar con 24 horas de antelación»`, línea 155 de `servicio_citas.py`). Como las pruebas de caracterización pasan por la API real y tanto `reservar` como `cancelar` llaman directamente a `datetime.now()`, primero tendría que crear una cita válida que empiece en el futuro pero a menos de 24 horas vista.

El problema es que esa ventana depende del momento en que ejecutes `pytest`. Por ejemplo, haciéndolo ahora pasadas las ocho y media de la tarde ya no queda horario hoy y habría que apuntar a mañana por la mañana, pero si la suite se ejecuta un viernes por la noche o un sábado no existe ningún hueco válido de consulta en las 24 horas siguientes: `POST /citas` rechazaría la reserva con 422 por horario o fin de semana antes siquiera de poder probar `DELETE /citas/{id}`. Sería una prueba no determinista que pasaría o fallaría según el día y la hora (tanto en local como luego en CI). Es el mismo problema de la tercera flecha roja que vimos en B.4 y C.2: hasta que en la Parte G no saque el reloj a un puerto para poder pasarle una hora fija en las pruebas unitarias, esta regla no se puede probar de forma fiable.

### ✎ F.3: comparación entre mi revisión y la de la IA

En los problemas grandes de diseño coincidimos casi en todo: los dos vimos SRP en `ServicioCitas`, DIP con PostgreSQL/SMTP/`datetime.now()`, el fallo de OCP por tener la duración de cardiología repetida fuera de `DURACIONES`, el acoplamiento a `HTTPException` y la duplicación del bloque SMTP entre `reservar` y `cancelar`. Lo que yo sí tenía claro desde el contexto del proyecto y la IA no vio es que `main.py` ya valida tipos con Pydantic (`SolicitudCita`), así que su aviso de un `AttributeError` o `TypeError` si llegan valores que no son cadena no se produce a través de la API. Tampoco distinguió qué cosas no conviene tocar todavía para no romper el comportamiento actual (como el cierre a las `20:15` en cardiología o poner TLS obligatorio frente a Mailpit).

En cambio, la IA vio varios detalles técnicos en los que yo no me había fijado a primera vista: las condiciones de carrera al crear tablas o cancelar dos veces a la vez, la comparación de fechas con zona horaria (*aware*) contra `datetime.now()` (*naive*) y que `cancelar` llama dos veces seguidas a `datetime.now()`.

No detectó la inyección SQL porque pasé la revisión sobre `main` después de haber fusionado el PR #16 (Paso E.5), donde `historial()` ya usaba la consulta parametrizada con `:t` y `{"t": tel}`; si la hubiera pasado antes de E.5 la habría visto igual que SonarQube.

Comprobar todas sus afirmaciones sin la suite de caracterización habría sido mucho más lento y arriesgado: habría tenido que levantar la API y lanzar peticiones `curl` a mano para cada caso (el solapamiento de las 10:15, cardiología a las 19:30, si Mailpit acepta o no TLS...). Teniendo ya las 33 pruebas de caracterización en verde y `main.py` delante, en unos diez minutos pude verificar qué comentarios eran ciertos, cuáles romperían comportamiento fijado y cuál no ocurría en la API real.

### Cómo fue la sesión 2

El 10 de diciembre cerré el Plan de ACS v0.1 con `ADR-0001` (PR #10), monté toda la suite de caracterización en `test_reservar.py`, `test_horario.py` y `test_cancelar_historial.py` (PR #13, abriendo el Issue #11 para el solapamiento en cardiología) y cerré la inyección SQL de `historial()` primero en rojo (`E7a`) y luego en verde (`E7b` y `E6` en el PR #16), cerrando el borrador privado de *advisory* con versión parcheada `1.0.0`. Después hice la revisión estructural y la auditoría de `E8` en el PR #18. Marcos dejó comentarios con Conventional Comments en el plan, la caracterización y el arreglo de seguridad, y los resolvimos antes de fusionar.

## Sesión 3 (Partes G y H)

### ✎ G.2: de las flechas rojas a los puertos y por qué el reloj es un puerto

Las tres flechas rojas que saqué en el mapa de la Parte B (las tres dependencias externas que `ServicioCitas` creaba o llamaba directamente) se han convertido en los tres `Protocol` de `src/citas_api/dominio/puertos.py`:

- La flecha hacia **PostgreSQL** (`SQLAlchemy`) ahora es `RepositorioCitas`, implementado en producción por `RepositorioCitasSQL`.
- La flecha hacia **Mailpit / SMTP** (`smtplib.SMTP`) ahora es `Notificador`, implementado por `NotificadorSMTP`.
- La flecha hacia el **reloj del sistema** (`datetime.now()`) ahora es `Reloj`, implementado por `RelojSistema`.

El reloj tiene que ser un puerto y no una llamada directa a `datetime.now()` porque la hora actual también es una entrada externa que cambia sin que toques el código. Mientras `reservar` y `cancelar` llamen a `datetime.now()` por su cuenta, probar reglas que dependen del tiempo —como cancelar con menos de 24 horas de antelación o reservar en el pasado— produce pruebas no deterministas que dependen del día y la hora a los que ejecutes `pytest` (como vimos en el Paso E.4). Al sacar el reloj a un puerto e inyectarlo por constructor, en producción paso `RelojSistema()` y en las pruebas unitarias puedo pasar un `RelojFijo` con el instante exacto que quiera, probando los bordes de `24 h 01 min`, `24 h 00 min` y `23 h 59 min` a cualquier hora y con el mismo resultado siempre.

### ✎ G.8: tiempos medidos, coste de la pirámide y determinismo

Con `scripts/medir_suites.sh` (evidencia `E10a`, cinco ejecuciones de cada suite sin caché de `pytest`) me salieron estos valores:

- **Caracterización (`car`):** 33 pruebas · media **1,738 s** · **`tc = 52,7 ms/prueba`**
- **Unitarias con dobles (`uni`):** 16 pruebas · media **0,017 s** · **`tu = 1,1 ms/prueba`**

Para el cálculo con **N = 400 pruebas** y una pirámide de **f = 0,9** (90 % unitarias y 10 % caracterización):

- **Todas de caracterización (`Ttodas = N × tc`):** 400 × 52,7 ms = 21 080 ms = **21,08 s**.
- **Con pirámide (`Tpirámide = f × N × tu + (1 − f) × N × tc`):** 0,9 × 400 × 1,1 ms + 0,1 × 400 × 52,7 ms = 360 × 1,1 ms + 40 × 52,7 ms = 396 ms + 2 108 ms = 2 504 ms = **2,504 s** (unos **2,50 s**).
- **Cociente (`Ttodas / Tpirámide`):** 21,08 / 2,504 ≈ **8,42** (la pirámide es unas **8,4 veces más rápida**). Como comprobación de sentido, `tc / tu = 52,7 / 1,1 ≈ 47,9`, así que 8,42 queda claramente entre 1 y 47,9.

Con esto se cumple el requisito **RC-3** de testabilidad que escribí en el plan (Parte D): todos los casos de uso y la traducción de errores HTTP pasan con dobles y con Docker completamente parado, como demuestra `E10b` (la salida de `docker ps` sale vacía y pasan las 16 pruebas). Además, la prueba de las 24 horas ya es **determinista**: gracias a `RelojFijo` pude fijar el instante exacto y probar los tres valores límite (`24 h 01 min` permitida, `24 h 00 min` permitida porque `comprobar_cancelable` usa `<` estricto, y `23 h 59 min` rechazada) sin depender del día ni de la hora a la que se lance `pytest`.

### ✎ H.2: dependencias transitivas en los contratos de `import-linter`

Aunque en la prueba de fuego solo añadí `import smtplib` y `from sqlalchemy import text` en `src/citas_api/dominio/modelos.py` sin tocar nada dentro de `aplicacion/`, `lint-imports` marcó como rotos **dos contratos** (evidencia `E11a`): el del dominio y también el de los casos de uso.

Pasa porque `import-linter` construye el grafo completo de importaciones y comprueba las dependencias **transitivas**, no solo los `import` escritos directamente en cada archivo. Como `citas_api.aplicacion.citas` importa `citas_api.dominio.modelos` (línea 5), y `modelos` pasó a importar `smtplib` y `sqlalchemy`, la capa de aplicación acaba arrastrando esas dos librerías de forma indirecta (`aplicacion.citas -> dominio.modelos -> smtplib / sqlalchemy`). Eso demuestra que una sola dependencia colada en el núcleo contamina a todas las capas que dependen de él y que, sin un analizador del grafo de imports, ese acoplamiento indirecto es muy fácil que se escape en una revisión manual de un PR.

### Cómo fue la sesión 3

Refactoricé `citas-api` a puertos y adaptadores en cinco commits pequeños dentro del PR #20 (`dominio`, `aplicacion`, `adaptadores`, `api/app.py` + `main.py` y borrado de `servicio_citas.py`), cuidando mantener los puertos locales (`15432` y `11025`) del entorno de Docker y dividiendo `_validar_fecha_hora` para que ninguna función pasara de V(G) 7 (`RC-4`). Las 33 pruebas de caracterización pasaron en verde sin cambiar nada (`E9`). Después añadí las 16 pruebas unitarias con dobles en el PR #22, medí tiempos (`52,7 ms` frente a `1,1 ms`, `E10a`) y comprobé que pasan con Docker parado (`E10b`). Por último añadí los tres contratos de `import-linter` y `ADR-0002` en el PR #24, verificando en rojo (`E11a`) y en verde (`E11b`).

## Sesión 4 (Partes I y J)

### ✎ I.4: Trivy en el pipeline frente a Dependabot

Trivy y Dependabot se complementan porque avisan en **momentos distintos** del ciclo de vida del código:

- **Ventaja de Trivy en el pipeline (G1):** actúa como un freno automático en cada Pull Request. Si un cambio introduce una dependencia vulnerable o intenta fusionar código con una CVE alta o crítica que ya tiene parche, Trivy pone el check en rojo y **bloquea la fusión antes de que entre en `main`** (como pasó en `E13a` con `python-multipart`). Además analiza directamente el `requirements.txt` exacto del commit que se está probando.
- **Ventaja de Dependabot frente a Trivy:** vigila el repositorio **de forma continua** aunque nadie abra ningún PR ni toque el código. Si hoy una dependencia está limpia y mañana se publica una CVE nueva que le afecta, Trivy no se enteraría hasta que alguien abriera un Pull Request (o disparara el workflow), mientras que Dependabot salta solo al día siguiente, crea la alerta en la pestaña *Security* y abre un PR con la actualización propuesta. Luego el ingeniero decide si aceptar la subida o, como hicimos con `python-multipart` en `ADR-0003`, eliminar la dependencia porque no se usa.

### Cómo fue la sesión 4

Activé `pre-commit` (G0), la regla propia de Semgrep (`.semgrep/reservasalud.yml`), el workflow de GitHub Actions (`calidad.yml`), SonarQube Cloud desde CI (`SONAR_TOKEN` y análisis automático desactivado) y `CODEOWNERS` en el PR #26. Trivy bloqueó el primer intento por las 4 CVE altas de `python-multipart` (`E13a`); comprobé que ningún archivo ni paquete la usaba, la quité de `requirements.in`, regeneré `requirements.txt`, escribí `ADR-0003` y cerré el PR #5 de Dependabot. Con eso pasaron los cuatro checks en verde (`E13b`) y Marcos aprobó el PR #26.

Después endurecí el ruleset `main protegida` con 1 aprobación de CODEOWNERS y los cuatro checks obligatorios, y ejecuté las pruebas de fuego sin fusionar: `E12a`/`E12b` para G0, `E14a` en el PR #27 para Semgrep y `E14b`/`E14c` en el PR #28 para G3. Por último actualicé el plan en §7 y §12 con los números de v1.0.0 (`389` líneas, deuda `0,0 %`, cobertura `99,7 %`, `V(G)` máx. `6`, `49` pruebas), pasé `ADR-0001` a `Aceptada` y subí `pyproject.toml` a `1.0.0`.
