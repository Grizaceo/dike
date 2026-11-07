# Mapa de identificadores — ejemplo pequeño

Este es un mapa **de ejemplo**, no el registro completo. Sirve para
entender cómo funciona la identidad en Diké antes de mirar los 153
registros reales. La versión máquina-legible está en
`mapa-identificadores.json` (mismo contenido).

## Las cuatro capas

Cuando alguien escribe "art. 1° del Código Civil", el sistema recorre:

1. **Texto citado** — `art. 1° del Código Civil` (lenguaje natural).
2. **Alias legado** — `cc` (código corto heredado de los almacenes).
3. **Slug canónico** — `codigo_civil` (nombre estable en el registro).
4. **GID v2** — `cl.v2.norma.codigo_civil:art:0001` (identidad parseable).

El alias se expande con el registro; el GID se valida con la gramática.
Si un paso falla, el sistema **se abstiene**: no inventa un identificador.

## Tabla de ejemplos (verificados con `dike_id`)

| # | Cita en el texto | Alias | Slug canónico | GID v2 | Estado |
|---|---|---|---|---|---|
| 1 | art. 1° del Código Civil | `cc` | `codigo_civil` | `cl.v2.norma.codigo_civil:art:0001` | válido |
| 2 | art. 54 bis del Código del Trabajo | `ct` | `codigo_trabajo` | `cl.v2.norma.codigo_trabajo:art:0054_bis` | válido, sufijo latino |
| 3 | art. 1792-1 del Código Civil | `cc` | `codigo_civil` | `cl.v2.norma.codigo_civil:art:1792_1` | válido, subnúmero con `_` |
| 4 | art. 1° inc. 1 del Código del Trabajo | `ct` | `codigo_trabajo` | `cl.v2.norma.codigo_trabajo:art:0001:inc:01` | válido v2, no representable en runtime |
| 5 | Código Civil (sin artículo) | `cc` | `codigo_civil` | `cl.v2.norma.codigo_civil` | válido, raíz de norma |
| 6 | rol 1234-11 TC (inaplicabilidad) | — | — | `cl.v2.sentencia.tc.2011.ina_1234` | válido, sentencia |
| 7 | `codigo_del_trabajo` (forma incorrecta) | `ct` | `codigo_trabajo` | `cl.v2.norma.codigo_del_trabajo:art:0001` | **S2: slug no registrado** |
| 8 | art. 7 qua (sufijo truncado v1) | `cc` | `codigo_civil` | — | **ambiguo: no se adivina** |
| 9 | art. 11 (sin relleno) | `cc` | `codigo_civil` | `cl.v2.norma.codigo_civil:art:0011` | normalizable (clase `cambia`) |

## Cómo leer un GID

```
cl.v2.norma.<slug>[:ver:AAAAMMDD][:art:<etiqueta>[:inc:NN][:num:NN][:lit:<letra>]]
cl.v2.sentencia.<tribunal>.<año>.<tipo_rol>_<número>[:par:NN]
```

- La etiqueta de artículo es el número con relleno a 4 dígitos, más
  sufijos latinos con guion bajo: `0001`, `0054_bis`, `1792_1`.
- `bis`, `ter`, `quater`… son identidad (`suffixes.json`), no decoración.
- El prefijo `cl.` es Chile. Otro país usa su propio prefijo y su propio
  registro de slugs: ver `../scripts/construir_paquete_normas.py scaffold`.

## Regla de oro

**Formato no es identidad.** Un GID bien formado no acredita que la norma
exista, que esté vigente ni que diga lo que el escrito le atribuye. Eso lo
deciden los registros, el corpus con hash y la revisión humana. El ejemplo
7 lo demuestra: `codigo_del_trabajo` tiene formato perfecto y no existe
en el registro (`S2`).

## Registros completos (en el motor vendorizado)

- `motor/dike_id/_generated/registries/norms.json` — 153 normas
- `motor/dike_id/_generated/registries/aliases.json` — alias → slug
- `motor/dike_id/_generated/registries/courts.json` — tribunales y roles
- `motor/dike_id/_generated/registries/suffixes.json` — sufijos latinos
- `motor/dike_id/_generated/registries/unit-types.json` — tipos de unidad
- `motor/dike_id/_generated/grammar.json` — gramática dike-id 2.0.0
