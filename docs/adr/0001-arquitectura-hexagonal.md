# ADR-0001: Separar citas-api con puertos y adaptadores

- **Estado:** Propuesta
- **Fecha:** 2026-12-10
- **Decisores:** Autor del servicio, revisor asignado y profesor como Tech Lead

## Contexto

He medido 431 líneas y solo había una prueba al empezar. La función reservar tiene V(G) 13 y cancelar 5. El hotspot de servicio_citas.py puntúa 240, frente a 15 de main.py, y Marta hizo 8 de los 10 commits del servicio (bus factor del 80 %).

Además, ServicioCitas accede directamente a PostgreSQL, envía correo por SMTP y consulta el reloj del sistema. Esto hace difícil probar las reglas de negocio sin arrancar Docker y vuelve inestables las pruebas que dependen de la hora. En C.5 también confirmé una inyección SQL en historial; la corregiré en su propio cambio, primero con una prueba que reproduzca el fallo. Las mediciones están en docs/lab2-bitacora.md y en las evidencias E4 y E5.

## Opciones consideradas

1. **Puertos y adaptadores.** El dominio y los casos de uso dependen de interfaces; PostgreSQL, SMTP y el reloj quedan en adaptadores que puedo sustituir por dobles en las pruebas.
2. **Capas clásicas sin inversión de dependencias.** Ordenaría el código por capas, pero si el servicio sigue creando la base de datos y el cliente SMTP, probar los casos de uso seguiría necesitando esos servicios.
3. **Mantener el diseño y probar solo de extremo a extremo.** Requeriría menos cambios ahora, pero cada prueba seguiría necesitando la API y sus servicios reales; además, tardaría más en dar feedback.
4. **No hacer nada.** Evitaría el coste inmediato, pero dejaría igual la complejidad, el hotspot, el bus factor y la falta de pruebas aisladas.
5. **Reescribir desde cero.** Permitiría empezar con otra estructura, pero tendría más riesgo y trabajo que refactorizar paso a paso un servicio cuyo comportamiento ya estoy caracterizando.

## Decisión

He elegido puertos y adaptadores. Mantendré las reglas y el comportamiento actual mientras muevo las dependencias a adaptadores y las selecciono desde un único punto de composición. Así podré probar los casos de uso con dobles y dejar PostgreSQL y SMTP para las pruebas de integración. La corrección de la inyección SQL queda separada de esta refactorización.

## Consecuencias

- **A favor:** los casos de uso se pueden probar sin Docker; queda más claro qué es regla de negocio y qué es infraestructura; la arquitectura se podrá comprobar con import-linter.
- **Lo que acepto pagar:** al principio habrá más archivos, interfaces y código de adaptación, y tendré que mantener las pruebas de arquitectura y los dobles.
- **Cómo sabré si me equivoqué:** revisaré esta decisión si, al terminar la Parte G, las pruebas unitarias todavía necesitan Docker, import-linter detecta algún contrato roto, las pruebas de caracterización dejan de pasar por cambios de comportamiento, o alguna función nueva o modificada supera V(G) 7.
