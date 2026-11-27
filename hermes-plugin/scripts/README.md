# Scripts curados para construir paquetes de normas por país

Un solo script, sin dependencias (solo biblioteca estándar de Python) y
**sin red**: vos descargás los textos de la fuente oficial de tu país y
el script los convierte en un paquete con la estructura que Diké usa
para citar con evidencia.

## Flujo en 4 pasos

```sh
cd hermes-plugin

# 1. Plantilla para tu país (completá los campos COMPLETAR)
python scripts/construir_paquete_normas.py scaffold --pais mx --salida mi-pais.json

# 2. Descargá los textos normativos de la fuente oficial de tu país
#    (respetando sus condiciones de uso) y dejálos en .txt/.md

# 3. Construí el paquete
python scripts/construir_paquete_normas.py build --config mi-pais.json --salida ./paquete-mi-pais

# 4. Validá el paquete antes de compartirlo
python scripts/construir_paquete_normas.py validate --paquete ./paquete-mi-pais
```

Si el directorio de salida ya tiene archivos, `build` se niega (para no
mezclar paquetes): usá `--force` solo si querés reconstruir encima.

## Qué hace el constructor (y qué no)

- Divide cada texto descargado en artículos con el patrón de tu país
  (`patron_articulo` en la configuración, por defecto `^Artículo (\d+)`).
- Escribe nodos `normas/`, `articulos/`, `vigencia/`, `provenance/` y
  `edges/` en JSON canónico (claves ordenadas, sin espacios extra).
- Calcula `textSha256` de cada artículo y la atestación de citabilidad
  (`CITABLE`), igual que el constructor chileno.
- Declara los conteos en `BUILD_REPORT.json` y sella cada archivo en
  `MANIFEST.json` con su hash. El validador recomputa el
  `manifestCoreSha256` (si alguien cambia la atribución en el MANIFEST,
  falla), exige que todo archivo en disco esté listado y rechaza rutas
  inseguras (`../`, absolutas).
- **No inventa textos**: si un archivo no tiene artículos, si un texto
  queda truncado o si falta la atribución de la fuente, falla con error.
- **No baja nada de internet** y no usa API keys.
- `articulos_file` debe quedar dentro del directorio de la config
  (rutas absolutas, `../` o symlinks que escapen del directorio se rechazan; una ruta absoluta dentro del directorio se admite): una
  config de un tercero no puede hacer que el constructor lea archivos
  locales arbitrarios.

## Ejemplo listo para probar

`../ejemplos/entrada-ejemplo/` trae un país ficticio ("País Ejemplo",
con textos inventados marcados como tales) para probar el flujo sin
tocar leyes reales:

```sh
python scripts/construir_paquete_normas.py build \
  --config ejemplos/entrada-ejemplo/config.json --salida /tmp/paquete-ejemplo
python scripts/construir_paquete_normas.py validate --paquete /tmp/paquete-ejemplo
```

## Límite conocido (importante)

El manifiesto que escribe este constructor es propio
(`dike-country-pack-manifest-v1`). El `dike starter install` actual
exige el manifiesto de BCN/LeyChile (endpoint y atribución de Chile),
así que **un paquete de otro país no entra todavía por esa vía** sin
extender el validador. Este script no lo disfraza: si querés usar tu
paquete dentro de Diké, el paso siguiente es generalizar el validador
del motor (trabajo aparte, con revisión). El paquete sí es válido por
sí mismo: nodos, hashes, conteos y referencias huérfanas se verifican
con `validate`.

## Chile

Para Chile seguí usando el corpus sellado que trae el plugin
(`corpus/chile-base-*.tar.gz`): es la fuente de verdad verificada. La
configuración chilena de referencia (códigos LeyChile) está en
`motor/lexo_cli/_vendor/tools/starter_graph/leychile_norms.v1.json` y
las materias en `motor/lexo_cli/starter/materias_catalog.v1.json`.
