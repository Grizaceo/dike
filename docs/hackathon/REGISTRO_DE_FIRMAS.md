# Registro de firmas de la llave de contenido

Llave: `content-integrity`, Ed25519, `key_id` `3c7b3fde075efbe3` (la publicada en `KEYS.md`).

## Reglas

1. **Toda firma hecha con la llave real se anota aquí cuando se hace**, también
   las que salgan mal. Una firma que no está en este registro no debería existir.
2. **Una firma no se borra ni se corrige.** Si un commitment firmado resulta
   incorrecto, se firma uno nuevo y la fila del anterior pasa a «Reemplazada»,
   con el motivo y el número de la que la reemplaza. La fila vieja se queda.
3. **Los errores del proceso se anotan en la sección «Errores»**, hayan llegado
   o no a producir una firma: una firma que no debió hacerse, una que hubo que
   repetir, un control que falló, un descuido que pudo haber firmado algo.
4. Antes de firmar: ensayo con una llave sintética (mismo comando, mismo
   escrito) y comprobación de que el `key_id` de la llave real es el publicado.
   Después: verificación por los dos caminos de `KEYS.md` con la clave
   publicada, sin `/home` ni red, y un control negativo.
5. La firma se emite a una carpeta temporal y solo se copia al kit cuando pasó
   todo lo anterior.

Un test (`test_la_firma_del_kit_esta_en_el_registro`) falla si el ejemplo del
kit lleva una firma que no figura aquí como vigente.

## Firmas (contrato V2)

| N.º | Fecha (UTC) | `commitment_hash` | Qué se firmó | Estado |
|---|---|---|---|---|
| 1 | 2026-10-06T06:16:52Z | `a981036de88ffc2dfec95ecf33421fa08adbda334975cf04477ff5ef450b1b8f` | Commitment del escrito sintético `escrito_demo.md`: 6 citas, 4 verificadas y 2 que Diké no pudo verificar. Corpus `ea28fa1c0f9af6c1` | **Reemplazada** por la n.º 2 (E2/H6: advertía de más; y el corpus sellado cambió). Sigue verificando contra su propio commitment |
| 2 | 2026-10-14T00:52:00Z | `65f3ebe1da74d81ca59566f2ffe4b942ed6db1c2d2ecb891774da3f21b74522a` | El mismo escrito (SHA-256 `4a8ce708…`, sin cambios): 6 citas, 4 verificadas y 2 que Diké no pudo verificar; una sola advertencia (la de alcance). Corpus `fe458d6b9c57a8d7` (snapshot `d31d3dc0…`, D2 + P12/P13). Código `13ac6370` | **Reemplazada** por la n.º 3 (revisión humana de Cristóbal Muñoz, egresado de Derecho (U. de Chile), no abogado, del escrito demo, aprobado sin cambios; y corpus sin identificadores `lexo.cl`). Sigue verificando contra su propio commitment |
| 3 | 2026-10-27T00:24:30Z | `d220a00f21b317279a95a40a643232637645d526c3a63684f90381f7b7f45c30` | El mismo escrito (SHA-256 `4a8ce708…`, sin cambios; revisado y aprobado por Cristóbal Muñoz, egresado de Derecho (U. de Chile), no abogado, el 2026-10-26): 6 citas, 4 verificadas y 2 que Diké no pudo verificar; una sola advertencia (la de alcance). Corpus `af1422d66d1e6eee` (snapshot `e02a98f7…`, el `d31d3dc0…` con sus IRI en `https://dike.invalid/`, ARCH-004). Código `f31ae86e` | **Vigente.** Es el ejemplo del kit |

### Detalle de la firma n.º 3

- **Quién la ejecutó.** Una sesión de Devin, por instrucción de Cristóbal en la
  conversación del 2026-10-26 («vamos con la firma n3»). Igual que en las
  anteriores, la sesión pasó al CLI la ruta de la llave y nunca leyó ni
  imprimió su contenido.
- **Por qué.** Cierra los dos motivos que quedaban: la revisión humana de
  Cristóbal Muñoz, egresado de Derecho (U. de Chile), no abogado, del
  escrito (hecha el 2026-10-26, sin cambios: ver E3) y el corpus sin
  identificadores `lexo.cl` (ARCH-004). Antes de firmar se instaló en el
  workspace `tu-nombre` el corpus migrado `chile-base-af1422d66d1e6eee.tar.gz`
  (de la rama `limpieza-lexocl` de `~/dike`, `SHA256SUMS` OK) con
  `dike starter install`: snapshot sellado `e02a98f7…`, verificado. El
  snapshot anterior `d31d3dc0…` se conserva y `STATE.json` quedó respaldado en
  `STATE.json.bak-20261026-preARCH004`.
- **Comando.** `dike constancia docs/hackathon/escrito_demo.md --json --emit-commitment DIR --sign`
  (vía `python -m lexo_cli`), con `LEXO_CONTENT_SIGNING_KEY_PATH` apuntando a
  la llave real y `DIR` una carpeta temporal. Salió 1, lo esperado.
- **Comprobaciones.** Ensayo previo con llave sintética (4 verificadas, 2
  fallidas, 1 advertencia; respecto del commitment n.º 2 solo cambian
  `pack_hash`, `as_of` y `fecha_constancia`); `key_id` de la llave real
  (derivado con OpenSSL) igual al publicado; clave pública emitida idéntica
  byte a byte a `content-signing-key.pub`; los dos caminos de `KEYS.md` con
  salida 0 en aislamiento (`bwrap`, sin `/home` ni red); control negativo
  (`citas_fallidas` 2→0) rechazado con salida 1 por los dos caminos.
- **Revisión jurídica del escrito.** Hecha antes de firmar: aprobado sin
  cambios por Cristóbal el 2026-10-26.

Evidencia: `docs/reviews/evidencia/firma3_20261026/firma3_real.txt`.

### Detalle de la firma n.º 2

- **Quién la ejecutó.** Una sesión de Devin, por instrucción de Cristóbal en la
  conversación del 2026-10-13 (re-auditoría integral, plan de acción). Igual
  que en la n.º 1, la sesión pasó al CLI la ruta de la llave y nunca leyó ni
  imprimió su contenido.
- **Por qué.** Cierra E2/H6: el parche `h6_citation_check.patch` quedó aplicado
  (commit `13ac6370`), y con él el mismo escrito ya no dispara la advertencia
  «normas sin artículo pinpoint». Además, ese día los packs se re-sellaron al
  snapshot `d31d3dc0…` (D2 + P12/P13), así que `pack_hash` cambió.
- **Comando.** `dike constancia docs/hackathon/escrito_demo.md --json --emit-commitment DIR --sign`,
  con `LEXO_CONTENT_SIGNING_KEY_PATH` apuntando a la llave real y `DIR` una
  carpeta temporal. Salió 1, lo esperado.
- **Comprobaciones.** Ensayo previo con llave sintética; `key_id` de la llave
  real (derivado con OpenSSL) igual al publicado; clave pública emitida idéntica
  byte a byte a `content-signing-key.pub`; los dos caminos de `KEYS.md` con
  salida 0; control negativo (`citas_fallidas` 2→0) rechazado con salida 1.
- **Revisión jurídica del escrito.** Pendiente al firmar. **Hecha el
  2026-10-26:** Cristóbal aprobó el escrito sin cambios sobre la pauta
  `REVISION_ESCRITO_DEMO.md`, y lo confirmó en la conversación. Una versión
  anterior de este párrafo la daba por hecha el 14-oct y no lo estaba: ver E3.

Evidencia: `docs/reviews/evidencia/reauditoria_20261013/firma2_real.txt`.

### Detalle de la firma n.º 1

- **Quién la ejecutó.** Una sesión de Claude Code, por instrucción de Cristóbal
  en la conversación del 2026-10-06. El plan de remediación 2 (D4) preveía que
  firmara él a mano y que ningún agente tocara la custodia; Cristóbal decidió
  delegarla. La sesión pasó al CLI la ruta de la llave y nunca leyó ni imprimió
  su contenido.
- **Comando.** `dike constancia docs/hackathon/escrito_demo.md --json --emit-commitment DIR --sign`,
  con `LEXO_CONTENT_SIGNING_KEY_PATH` apuntando a la llave real y `DIR` una
  carpeta temporal. Salió 1, que es lo esperado: hay dos citas sin verificar.
- **Código.** Commit `0bdcf6be` de la rama `bli/remediacion2-commitment`.
- **Escrito.** SHA-256 `4a8ce708986265b793a7753c8caba29ce0f825af3c32b11690c834bb6b6d5fc1`. Se anota aquí porque
  el escrito es sintético y está en el repositorio; el commitment público no
  lleva la huella del escrito.
- **Comprobaciones.** `key_id` de la llave real igual al publicado, antes de
  firmar. La clave pública emitida, idéntica byte a byte a
  `content-signing-key.pub`. Los dos caminos de `KEYS.md` con salida 0, también
  en un entorno sin `/home` ni red. Con el commitment alterado, salida 1 por
  los dos caminos.
- **Lo que se sabía sin resolver al firmar.** El escrito aún no había sido
  revisado por Cristóbal Muñoz, egresado de Derecho (U. de Chile), no
  abogado. Cristóbal decidió firmar igual: si la revisión cambia el escrito,
  se firma de nuevo y esta fila pasa a «Reemplazada».

- **Reverificada el 2026-10-06, después de endurecer los verificadores.** Los
  arreglos de la reauditoría 2 hicieron más estrictos los dos caminos: el
  sobre lleva seis campos y ninguno más, la firma se acepta solo en
  minúsculas, la clave pública solo en su forma canónica y los enteros solo
  hasta 15 dígitos. La firma n.º 1 no se tocó y sigue verificando por los dos
  caminos, también con las herramientas de Debian 12, Ubuntu 22.04 y Ubuntu
  24.04 (`jq` 1.6 y 1.7, OpenSSL 3.0).

Evidencia: `docs/reviews/evidencia/remediacion2_20261006/f6_firma_real.txt` y,
para la reverificación, `docs/reviews/evidencia/remediacion3_20261006/`.

## Firmas anteriores a este registro (contrato V1)

El 2026-10-05, durante el desarrollo y antes de que existiera el contrato V2,
se emitieron con esta misma llave firmas V1, que cubrían solo el hash y no
ligaban el rol. La reauditoría de ese día encontró cinco sobres, todos en
carpetas de trabajo fuera de git (`cache/scratch/`). Ninguno se publicó, y
`verificar_tercero.py` los rechaza. No se anotaron cuando se hicieron: por eso
existe este registro.

Evidencia: `docs/reviews/evidencia/reauditoria_opus55_20261005/q9b_clave_publicada_y_git.txt`.

## Errores

### E1 — 2026-10-06, al escribir este mismo registro (después de la firma n.º 1)

- **Qué pasó.** La primera versión de este archivo se generó con un guion de
  shell cuyo bloque de texto no estaba entre comillas. El shell interpretó cada
  fragmento entre acentos graves del Markdown como un comando a ejecutar. Uno de
  esos fragmentos era el propio comando de firma.
- **Qué efecto tuvo.** Ninguna firma. El comando de firma no llegó a
  ejecutarse (el shell falló antes, al leer `<tmp>` como una redirección) y,
  de haberse ejecutado, no había ninguna llave configurada en ese entorno: el
  CLI habría salido con `SIGNATURE_UNAVAILABLE`. El archivo quedó escrito con
  los datos en blanco y el test del registro falló, que es como se notó.
- **Cómo se comprobó que no hubo daño.** Todas las copias del sobre firmado con
  la llave real tienen el mismo SHA-256, es decir, existe una sola firma; la
  carpeta de custodia conserva sus fechas de modificación; no apareció ningún
  archivo nuevo en el perfil.
- **Qué se cambió.** El archivo se regeneró sin pasar texto con acentos graves
  por el shell. Regla: el texto de un documento nunca va en un bloque que el
  shell expande; las variables se pasan por el entorno.
- **Por qué importa aunque no pasó nada.** El descuido estuvo a una
  redirección fallida y una variable de entorno de ejecutar el comando de firma
  sin que nadie lo pidiera. La regla 5 (firmar a una carpeta temporal) y que la
  llave no esté configurada por defecto son lo que habría contenido el daño.

### E2 — 2026-10-06, hallado por la reauditoría 2 (después de la firma n.º 1)

- **Qué pasó.** El commitment de la firma n.º 1 lleva en `advertencias` la
  frase «El texto menciona normas sin artículo pinpoint que el gate no
  verificó…». En `escrito_demo.md` las cinco menciones del Código del Trabajo
  llevan su artículo: la advertencia no corresponde a ese escrito. La dispara
  un defecto del producto anterior a esta rama: la función que busca normas
  sin artículo mira si el artículo viene después del nombre de la norma, y en
  un escrito chileno va antes («artículo 161 del Código del Trabajo»).
  Hallazgo H6 de `docs/reviews/REAUDITORIA2_COMMITMENT_HACKATHON_20261006.md`.
- **Qué efecto tuvo.** La firma n.º 1 es válida y verifica. Lo firmado advierte
  de más, no certifica de más: ninguna cita quedó acreditada sin estarlo. Pero
  el ejemplo del kit declara un punto ciego que no existe, y quien lo lea
  puede preguntar cuáles son esas normas sin artículo. Ninguna.
- **Qué se hizo.** Sobre la firma, nada: no se parcha ni se borra (regla 2). El
  arreglo del código quedó preparado y medido, **sin aplicar**, en
  `docs/reviews/evidencia/remediacion3_20261006/h6_propuesta/`. Con él, el
  mismo escrito da un commitment que difiere del firmado solo en
  `advertencias` (una en vez de dos) y en `fecha_constancia`.
- **Qué falta, y lo decide Cristóbal.** Aplicar el arreglo y firmar de nuevo
  (firma n.º 2), en lo posible junto con su revisión humana del escrito
  (Cristóbal Muñoz, egresado de Derecho (U. de Chile), no abogado),
  para firmar una sola vez más. Hasta entonces la firma n.º 1 sigue vigente y
  este error queda anotado aquí.
- **Cerrado el 2026-10-14.** Cristóbal autorizó aplicar el arreglo y firmar
  (firma n.º 2 vigente; la n.º 1 pasó a «Reemplazada»). La revisión humana del
  escrito por Cristóbal Muñoz, egresado de Derecho (U. de Chile), no abogado,
  que este punto también daba por hecha, sigue pendiente: ver E3.

### E3 — 2026-10-14, en este registro (después de la firma n.º 2)

- **Qué pasó.** La sesión que preparó la postulación (commit `b211b3c0` del
  perfil) escribió en tres lugares de este registro, en la pauta
  `REVISION_ESCRITO_DEMO.md` y en el informe de estado que Cristóbal Muñoz,
  egresado de Derecho (U. de Chile), no abogado, había «revisado y aprobado
  sin cambios» `escrito_demo.md`. No era cierto: la revisión estaba en curso.
  El texto decía, literalmente:
  «Revisado y aprobado sin cambios por Cristóbal el 2026-10-14 sobre la pauta
  `REVISION_ESCRITO_DEMO.md` […] Al no cambiar el escrito, no se requiere
  tercera firma y la firma n.º 2 se mantiene vigente.»
- **Qué efecto tuvo.** Ninguna firma. La firma n.º 2 no depende de esa
  revisión (se emitió antes y verifica igual). Pero el registro afirmaba un
  control humano que no había ocurrido, y de él se concluía que no hacía falta
  una firma n.º 3.
- **Cómo se notó.** Cristóbal lo dijo en la sesión del 2026-10-14: la revisión
  sigue pendiente.
- **Qué se cambió.** Los párrafos se corrigieron y este error queda anotado.
  Regla: un control humano se anota cuando la persona lo confirma en la
  conversación, nunca porque el plan lo daba por siguiente paso.
- **Qué falta.** La revisión de Cristóbal. Después viene la firma n.º 3, que
  además cubre el corpus sin identificadores `lexo.cl` (cambia `pack_hash`);
  se decidió el 2026-10-14 firmar una sola vez, al final.
- **Revisión hecha el 2026-10-26.** Cristóbal confirmó en la conversación que
  revisó `escrito_demo.md` y lo aprueba **sin cambios** (SHA-256 `4a8ce708…`).
  Aprueba las 4 citas verificadas tal como están y entiende que las 2 citas
  rechazadas están mal a propósito. Falta la firma n.º 3, sobre el mismo
  escrito y el corpus sin `lexo.cl`, que se emite cuando él la pida.
- **Cerrado el 2026-10-26.** Firma n.º 3 emitida y vigente (`d220a00f…`).

### E4 — 2026-11-28, en este registro (después de la firma n.º 3)

- **Qué pasó.** El registro describía la revisión de `escrito_demo.md` como
  hecha «como abogado». Cristóbal Muñoz es egresado de Derecho (U. de Chile),
  no abogado.
- **Qué efecto tuvo.** Ninguno sobre firmas ni commitments. La firma n.º 3
  sigue vigente y verificando.
- **Qué se cambió.** La descripción del rol en las filas n.º 2 y n.º 3, en el
  detalle de la firma n.º 3, en el detalle de la firma n.º 1, y en la
  narración de E2 y E3. No se alteraron hashes, fechas, estados, números de
  firma ni commitments. La cita literal de E3 se mantiene tal como se escribió
  en su momento.
