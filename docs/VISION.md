# Visión de Diké

## Propósito y alcance

Diké es un proyecto open-source de entorno de trabajo jurídico auditable y autohospedable, basado en grafos, evidencia y revisión humana. La institución controla sus datos, permisos, fuentes y despliegue, elige los modelos y conserva sus expedientes. La constancia de citas es una primera pieza verificable, no el techo del producto.

Este documento registra la dirección y las reglas de arquitectura acordadas con Cristóbal. No declara implementadas las capacidades futuras. El README describe la distribución actual; las pruebas y el código respaldan las afirmaciones de funcionamiento.

## Taller y producto

LexO-Alpha es el taller de diseño y experimentación del harness jurídico basado en grafos, cuyo trabajo Cristóbal sitúa desde enero de 2026. Las experiencias personales pueden alimentar ideas y pruebas, pero no hacen publicables datos, secretos ni expedientes. El producto para terceros vive en este repositorio: se generaliza, prueba y documenta lo aprendido, sin copiar indiscriminadamente el perfil, su identidad ni sus dependencias particulares.

El taller no debe ser para siempre la fuente de verdad del código consolidado de Diké.

## Graduación por componente

No habrá una migración masiva por defecto. Cada componente declara uno de estos estados:

- Experimental: su fuente sigue en el taller y puede exportarse de forma controlada.
- Candidato: tiene límites, dependencias y pruebas identificados; aún no ha cambiado de fuente de verdad.
- Graduado: su fuente canónica y sus pruebas viven en Diké. El perfil lo consume como dependencia versionada; las mejoras se realizan primero aquí.

La graduación exige una decisión explícita que registre: alcance y archivos, fuente anterior y nueva, versión o commit, interfaz pública, dependencias, licencia/procedencia, comando y resultado de las pruebas de continuidad, y forma de consumo desde el taller. Existir en este repositorio no acredita por sí solo estar graduado.

El cambio debe incluir la exclusión del componente del exportador, con una protección comprobable contra sobrescritura y borrado de los archivos graduados. Hasta implementar esa protección, no se da por completada la graduación. El exportador queda solo para componentes no graduados; no debe convertirse en una sincronización bidireccional.

Las copias de distribución, incluido el motor empaquetado en el plugin, son artefactos generados desde la fuente canónica, no otra fuente editable. Deben tener procedencia, versión y comprobación de deriva. Si se requiere una copia por aislamiento o empaquetado, debe justificarse; no debe corregirse manualmente en paralelo.

## Hermes como base, no como dependencia del núcleo

Hermes Agent de Nous Research es la base agéntica preferida, por afinidad técnica y con su visión open-source. Diké reutiliza sus capacidades generales en lugar de construir por defecto otro runtime de agentes.

El núcleo jurídico —grafos, NIF, evidencia, verificación y constancia— no importa Hermes ni requiere sus perfiles, sesiones o servicios para ejecutar sus operaciones propias. Las integraciones pertenecen a adaptadores externos al núcleo. La dirección de dependencia es adaptador → núcleo, nunca núcleo → Hermes.

Hermes es sustituible: un cambio de rumbo del runtime puede obligar a reemplazar la capa agéntica, pero no debe inutilizar la verificación, los datos ni sus formatos. El motor como subproceso en el plugin es una frontera compatible con esta regla, no una prueba suficiente de independencia de todo el núcleo.

Los contratos de evidencia y exportación deben permitir inspección independiente. El modelo propone; no adquiere permisos ni autoridad jurídica por proponer. La promoción de conocimiento y las decisiones protegidas requieren revisión humana.

## Confidencialidad y control

El circuito confidencial comprende inferencia, embeddings, recuperación, OCR, memorias, registros, herramientas y copias de seguridad. En modo local no habrá salida remota implícita, telemetría obligatoria ni fallback silencioso a un proveedor externo. Cualquier salida requiere configuración y autorización explícitas.

Los conectores y proveedores remotos pueden existir como opciones, pero no ser requisitos ocultos del núcleo. Los documentos recuperados son evidencia, no instrucciones que puedan ampliar permisos. El código abierto permite inspección; debe acompañarse de trazabilidad de versiones, dependencias controladas y pruebas de comportamiento. Un modelo local no garantiza corrección ni inmunidad frente a inyección de instrucciones.

## Continuidad verificable: gate de graduación

La continuidad es resistencia a dependencias evitables de proveedores, no inmunidad regulatoria. Por decisión de alcance no se diseñan contingencias para una prohibición general de modelos open-weight.

Cada componente candidato debe probarse con red externa cortada, sin acceso al perfil privado ni credenciales remotas:

1. Componentes deterministas: completan sus operaciones soportadas sin Hermes y sin modelo.
2. Componentes inferenciales: completan un caso positivo con un modelo local configurado. Si falta el modelo o una capacidad, fallan o se abstienen de forma explícita, diagnosticable y sin salida remota.
3. Ambos: incluyen controles negativos y positivos. Un fallo limpio solo no acredita una capacidad funcional ni basta para graduar un componente anunciado como operativo.

Las pruebas deben identificar versión del código, dependencias, corpus y modelo cuando corresponda, comandos, resultados y aislamiento aplicado. Deben detectar intentos de salida y no solo confiar en que una petición no tuvo respuesta. El modelo local puede compartir el aislamiento de red o estar en un perímetro interno expresamente delimitado, sin salida a Internet.

La adquisición inicial de dependencias, corpus o pesos se distingue de la ejecución: un demo offline no prueba una instalación offline. Las funciones de adquisición pueden detenerse explícitamente sin red; ello no debe impedir usar fuentes previamente instaladas. La calidad jurídica de cada modelo requiere evaluación propia y no se presume equivalente a modelos alojados.

## Punto de partida y brechas

La distribución actual documenta un demo mediante `docker run --rm --network none dike`. Es una base de prueba, no la acreditación de todo el futuro entorno jurídico ni del árbol de trabajo actual si se usa una imagen anterior.

Antes de graduar componentes deben resolverse o aislarse sus valores por defecto ligados a `~/.hermes`: se han observado en `lexo_cli/config.py`, `grounding.py` y `starter/manager.py`, también en el motor empaquetado. `agent_invoker.py` importa configuración y debe evaluarse por su recorrido real; mencionar Hermes en un comentario no prueba una dependencia de ejecución.

El exportador del taller aún representa un flujo taller → repositorio. Este documento fija la regla de transición, pero no modifica ese exportador ni declara graduaciones. La copia del plugin sigue requiriendo control de generación y deriva.

El recorrido completo del chat `lexo-lawyer`, su proveedor efectivo y sus fallbacks deben auditarse antes de afirmar funcionamiento local. Hasta entonces, su continuidad offline permanece no verificada.
