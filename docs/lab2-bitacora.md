# Bitácora del Lab 2 · ReservaSalud

Una entrada por sesión: qué hice, qué medí, qué me bloqueó y cómo lo resolví.
Las cifras que pide la guía se copian aquí; el anexo de evidencias las referencia.

## Sesión 1 (Partes 0 a C)

### ✎ Parte 0: versiones y Compose 2.x

El 8 de diciembre volví a ejecutar los comandos de versiones. Las versiones coinciden con las que anoté en la E1 del día 3, pero el estado del contenedor había cambiado: después del reinicio aparecía parado. Esta fue la salida de hoy:

```text
Python 3.12.16
Docker version 29.8.2, build 7fc2dff
Docker Compose version v5.5.0
GNU Make 3.81
CONTAINER ID   IMAGE                                                COMMAND                  CREATED       STATUS                        PORTS                                         NAMES
24355ec38065   container-registry.oracle.com/database/free:latest   "/bin/bash -c $SCRIP…"   6 weeks ago   Exited (255) 26 minutes ago   0.0.0.0:1521->1521/tcp, [::]:1521->1521/tcp   oralab-26ai
```

Para el proyecto uso Python 3.12.16 en el entorno virtual; en el Mac tengo instalado Python 3.15.2. También vi que el contenedor `oralab-26ai` existe, pero estaba parado cuando hice la comprobación.

La guía pide Compose 2.x porque el proyecto usa `docker compose` (con espacio), que es el plugin actual de Docker. La versión antigua era un programa aparte y no admite `--wait`, que el Makefile usa para esperar a que PostgreSQL y Mailpit estén listos. Además, el proyecto usa `compose.yaml` y opciones como `depends_on` con `service_healthy`. Yo tengo la versión 5.5.0, así que cumplo de sobra el requisito de usar Compose 2.x o posterior.

### ✎ A.7: copiar código de una IA o dejar que haga los commits

Por lo que entendí de la política, puedo usar código sugerido por una IA sin que me baje la nota si lo ejecuto, explico con mis palabras qué hace, declaro para qué lo usé y adjunto el código y el prompt en `docs/lab2-ia.md`. Si un agente hace mis commits, en cambio, me descuentan el mayor valor entre el 35 % de la nota y 3 puntos. Por ejemplo, si saco un 9,0 en la rúbrica, se me quedaría en 5,85 aunque pueda explicar el trabajo.

A mí me parece razonable que lo distingan así: puedo pedir ayuda con una parte del código, pero tengo que comprobarla y saber explicarla. Los commits son los cambios que presento como decisiones mías; si los hace un agente, ya no queda igual de claro que yo haya hecho el trabajo. La idea es poder defender lo que entrego, no dejar de usar herramientas.

### ✎ B.3: reglas de negocio de `reservar` y `cancelar`

Al probar la API fui apuntando qué condición hace que rechace la petición y qué respuesta devuelve.

**Al reservar:**

- 422 «Especialidad desconocida»: solo acepta `cardiologia`, `dermatologia` y `medicina_general`. Lo probé con `pediatria`.
- 422 «Faltan datos del paciente»: el nombre y el teléfono no pueden estar vacíos. Lo probé dejando vacío el nombre.
- 422 «Teléfono no válido»: al quitar los espacios y el `+` inicial, el teléfono debe quedar formado solo por dígitos y tener al menos nueve. Lo probé con `123`.
- 422 «Fecha no válida»: la fecha debe tener formato ISO 8601, `AAAA-MM-DDTHH:MM:SS`. Lo probé poniendo `mañana`.
- 422 «No se puede reservar en el pasado»: la cita tiene que ser posterior a la hora actual. Lo probé con una fecha pasada.
- 422 «La consulta no abre en fin de semana»: solo se puede reservar de lunes a viernes. Lo probé con un sábado.
- 422 «Las citas empiezan cada 15 minutos»: los minutos tienen que ser múltiplos de 15 y los segundos, cero. Lo probé con las 12:10.
- 422 «Fuera del horario de consulta»: la hora tiene que estar entre las 08:00 y las 19:30, incluidos esos dos límites. Probé las 07:45 y las 19:45; las dos dieron este error.
- 409 «No hay profesionales libres»: si todos los profesionales de esa especialidad ya tienen una cita activa a esa hora, la API no acepta otra. Lo probé reservando dermatología tres veces para la misma hora: las dos primeras dieron 201 y la tercera, 409.
- Cuando la reserva sí se acepta, responde 201. Cardiología dura 45 minutos; dermatología y medicina general, 30.
- El servicio asigna el primer profesional disponible según el orden de su identificador. Para decidir si está libre, comprueba si tiene una cita activa que empiece exactamente a esa hora.

**Al cancelar:**

- 404 «La cita no existe»: no se encuentra una cita con ese identificador. Lo probé con la cita 999.
- 409 «La cita ya estaba cancelada»: no se puede cancelar otra vez una cita cancelada. Lo probé cancelando dos veces.
- 409 «La cita ya ha pasado»: no se puede cancelar una cita cuya hora de inicio ya pasó. No he podido probarlo desde la API porque tampoco me deja crear una cita en el pasado.
- 409 «Solo se puede cancelar con 24 horas de antelación»: si faltan menos de 24 horas para la cita, no permite cancelarla. Lo probé con una cita para el día siguiente.
- Si la cancelación se acepta, responde 204 y no devuelve contenido.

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

Me salen tres flechas rojas: la conexión a PostgreSQL, el envío por SMTP a Mailpit y la consulta al reloj del sistema. Las dos primeras necesitan servicios externos y la hora puede cambiar aunque yo no cambie el código. Ahora mismo `ServicioCitas` crea esas dependencias por su cuenta. Por eso una prueba no puede pasarle una base de datos, un servidor de correo o un reloj falsos; si no arranco Docker, la prueba falla al intentar usar los servicios reales. Esto se resolverá al separar e inyectar las dependencias en la Parte G.

### Cómo fue la sesión

El 3 de diciembre preparé el entorno y publiqué el repositorio. También abrí los PR de la plantilla y de Dependabot, protegí `main` y guardé E1, E2 y E2b. Me atasqué al principio porque en el Mac tenía Python 3.15 y el proyecto pide 3.12. También tuve problemas por tener el repo en una carpeta con espacios y por usar mi correo personal en Git, así que lo cambié a `noreply`. Al principio tampoco sabía mi código de clase.

El 8 de diciembre abrí y fusioné el PR #6 con la declaración de IA y las evidencias. Arranqué ReservaSalud, hice reservas, comprobé los SMS en Mailpit, guardé E3 y probé varias reglas con `curl`. Lo que me bloqueó fue que OrbStack no estaba arrancado después de reiniciar el equipo.

## Sesión 2 (Partes D a F)

## Sesión 3 (Partes G y H)

## Sesión 4 (Partes I y J)
