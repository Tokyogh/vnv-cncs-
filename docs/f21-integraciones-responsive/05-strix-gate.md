# F21 — Gate Strix

Fecha de revisión: 2026-11-04.

## Resultado

**DEPENDIENTE / NO EJECUTADO.** No se realizó pentesting automatizado con
Strix. Esta decisión evita transferir código, rutas, credenciales o resultados
a un proveedor no aprobado y evita iniciar una prueba ofensiva sin límites de
coste y parada.

## Evidencia de factibilidad

- proyecto oficial revisado: [`usestrix/strix`](https://github.com/usestrix/strix);
- versión observada: `strix-agent` 1.7.0;
- licencia declarada: Apache-2.0;
- runtime declarado: Python 3.12+ y Docker;
- requiere un modelo LLM mediante LiteLLM o un servidor local compatible;
- la telemetría remota puede desactivarse, pero se generan trazas locales de la
  ejecución;
- el ejecutable `strix` no está instalado en este entorno;
- `STRIX_LLM` y la credencial LLM no están configurados;
- no existe una aprobación documentada de proveedor, retención, transferencia
  de información ni presupuesto.

## Alcance preparado para una ejecución futura

1. stack QA efímero con PostgreSQL/Redis sintéticos;
2. target exclusivamente loopback y allowlist de rutas VINOVA;
3. SRI, SMTP externo, Meta y cualquier webhook real desactivados;
4. cuentas sintéticas por rol y sin datos personales;
5. límite de turnos, tiempo y coste;
6. telemetría remota desactivada y evidencia local privada;
7. procedimiento de parada que elimina contenedores y red QA;
8. revisión manual de cada hallazgo antes de modificar código;
9. ningún payload o vulnerabilidad sensible en Git público.

## Gates para ejecutar

- instalar y fijar versión/imagen por hash;
- elegir modelo local o proveedor aprobado;
- aprobar transferencia y retención de datos;
- emitir una credencial QA exclusiva si aplica;
- fijar presupuesto y límites;
- validar el target y el interruptor de parada;
- autorizar expresamente la ejecución con esos parámetros concretos.

Strix sería evidencia complementaria; no constituye certificación externa ni
sustituye pruebas RBAC, ownership, API, sesiones y archivos existentes.
