#!/usr/bin/env python3
"""Construir y validar paquetes de normas por país (offline, sin red).

Es la versión curada y genérica del constructor del Starter Graph: toma
textos normativos que el usuario ya descargó de la fuente oficial de su
país y produce un paquete con la misma estructura de nodos que usa Diké
(normas / articulos / vigencia / provenance / edges), JSON canónico,
textSha256 por artículo y conteos declarados. No inventa textos: cada
artículo sale de un archivo de entrada o de un canon ya presente en la
configuración.

Uso:
  python construir_paquete_normas.py scaffold --pais XX --salida mi-pais.json
  python construir_paquete_normas.py build --config mi-pais.json --salida ./paquete
  python construir_paquete_normas.py validate --paquete ./paquete

Formato de configuración (ver ejemplos/pais-plantilla.json):
  {
    "pais": {"codigo": "xx", "nombre": "País Ejemplo",
             "fuente_atribucion": "Fuente oficial del País Ejemplo",
             "fuente_url": "https://…"},
    "patron_articulo": "^Artículo\\\\s+(\\\\d+)\\\\b",
    "normas": [{
      "slug": "codigo_ejemplo", "tipo": "codigo", "titulo": "…",
      "fuente_uri": "https://…/norma/1", "fuente_documento_url": "https://…",
      "vigente_desde": "2020-01-01",
      "articulos_file": "textos/codigo_ejemplo.txt",
      "o_articulos": [{"numero": 1, "texto": "…"}]
    }]
  }

Límites honestos:
- No baja nada de internet. La descarga la hace el usuario con las
  condiciones de uso de su fuente oficial.
- El MANIFEST que escribe es propio (`dike-country-pack-manifest-v1`),
  NO el manifiesto BCN/LeyChile. El `dike starter install` actual exige
  el manifiesto de BCN y rechazará un paquete de otro país hasta que el
  validador se extienda: este script no lo disfraza.
- Un paquete sin artículos, con texto truncado o con hash que no
  coincide es un error, no una advertencia silenciosa.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath

BASE_IRI = "https://dike.invalid/"
TERMINAL = (".", ":", ";", "!", "?", '"', "”", "»", ")", "]")
HEX = re.compile(r"^[0-9a-f]{64}$")


def canon(v) -> bytes:
    return json.dumps(v, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


def write_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(canon(value))


def sha_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def slug_seg(value: str) -> str:
    value = re.sub(r"[^a-z0-9]+", "_", value.lower()).strip("_")
    return value or "sin_nombre"


def split_articles(text: str, pattern: str) -> list[tuple[int, str]]:
    """Divide un texto corrido en (número, texto) por el patrón del país."""
    rx = re.compile(pattern, re.MULTILINE)
    hits = list(rx.finditer(text))
    if not hits:
        raise ValueError("sin artículos: el patrón no encontró ningún encabezado")
    out = []
    for i, hit in enumerate(hits):
        start = hit.start()
        end = hits[i + 1].start() if i + 1 < len(hits) else len(text)
        body = " ".join(text[start:end].split())
        try:
            num = int(hit.group(1))
        except (IndexError, ValueError) as exc:
            raise ValueError(f"encabezado sin número válido: {hit.group(0)!r}") from exc
        if num <= 0:
            raise ValueError(f"número de artículo no positivo: {num}")
        out.append((num, body))
    seen = set()
    for num, _ in out:
        if num in seen:
            raise ValueError(f"artículo duplicado en la entrada: {num}")
        seen.add(num)
    return out


def norm_id(pais: str, tipo: str, slug: str, year: str | None) -> str:
    base = f"{BASE_IRI}eli/{pais}/{tipo}/{slug}"
    return f"{base}/{year}" if year else base


def build(config_path: Path, out: Path, *, retrieved_at: str | None = None, force: bool = False) -> dict:
    if out.is_dir() and not force and any(p.is_file() for p in out.rglob("*")):
        raise ValueError(f"directorio de salida no vacío: {out} (usá --force para reconstruir)")
    cfg = json.loads(config_path.read_text(encoding="utf-8"))
    pais = cfg.get("pais") or {}
    code = slug_seg(str(pais.get("codigo", "")))
    if not code or code == "sin_nombre":
        raise ValueError("config: pais.codigo es obligatorio")
    for key in ("fuente_atribucion", "fuente_url"):
        if not str(pais.get(key, "")).strip():
            raise ValueError(f"config: pais.{key} es obligatorio (atribución de la fuente)")
    if str(pais["fuente_url"]).startswith(("http://", "https://")) is False:
        raise ValueError("config: pais.fuente_url debe ser una URL http(s)")
    pattern = cfg.get("patron_articulo", r"^Artículo\s+(\d+)\b")
    normas_cfg = cfg.get("normas") or []
    if not normas_cfg:
        raise ValueError("config: normas[] vacío")
    retrieved_at = retrieved_at or datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    dataset = str(cfg.get("dataset_version") or retrieved_at[:10])
    base_dir = config_path.parent

    for d in ("normas", "articulos", "vigencia", "provenance", "edges"):
        (out / d).mkdir(parents=True, exist_ok=True)

    prov_id = f"{BASE_IRI}prov/country-build/{sha_bytes((code + retrieved_at).encode())[:16]}"
    norm_count = art_count = edge_count = 0
    pack_codes = []

    for spec in normas_cfg:
        slug = slug_seg(str(spec.get("slug", "")))
        tipo = slug_seg(str(spec.get("tipo", "norma")))
        title = str(spec.get("titulo", "")).strip()
        if not title:
            raise ValueError(f"norma {slug}: titulo obligatorio")
        if not str(spec.get("fuente_uri", "")).strip():
            raise ValueError(f"norma {slug}: fuente_uri obligatoria (procedencia)")
        desde = str(spec.get("vigente_desde", "")).strip()
        try:
            datetime.strptime(desde, "%Y-%m-%d")
        except ValueError as exc:
            raise ValueError(f"norma {slug}: vigente_desde debe ser fecha ISO: {desde!r}") from exc
        year = spec.get("anio") or desde[:4]
        nid = norm_id(code, tipo, slug, str(year))
        pack_codes.append(slug)

        node = {
            "@id": nid, "@type": "LegalResource",
            "title": title, "slug": slug, "tipo": tipo,
            "jurisdiction": code,
            "sourceUri": spec["fuente_uri"],
            "sourceDocumentUrl": spec.get("fuente_documento_url") or spec["fuente_uri"],
            "temporal": {"from": desde, "to": None, "status": "VIGENTE",
                         "derivation": spec.get("derivacion_temporal") or "declarada en la configuración del paquete"},
            "provenance": {"@type": "prov:Entity", "wasDerivedFrom": spec["fuente_uri"],
                           "generatedAtTime": retrieved_at, "datasetVersion": dataset,
                           "wasGeneratedBy": prov_id},
        }
        write_json(out / "normas" / f"norma_{slug}.json", node)
        norm_count += 1
        write_json(out / "vigencia" / f"vigencia_norma_{slug}.json", {
            "@id": f"{nid}/vigencia", "@type": "TemporalWindow",
            "resource": nid, "from": desde, "to": None, "status": "VIGENTE",
            "derivation": node["temporal"]["derivation"]})

        if spec.get("o_articulos"):
            arts = [(int(a["numero"]), " ".join(str(a["texto"]).split())) for a in spec["o_articulos"]]
        elif spec.get("articulos_file"):
            # M1: el texto debe vivir dentro del directorio de la config.
            # Una ruta absoluta o con ../ (o un symlink que escape) haría
            # que el constructor leyera archivos locales arbitrarios de
            # quien ejecuta el build con una config de un tercero.
            base_resuelta = base_dir.resolve()
            entrada = (base_resuelta / str(spec["articulos_file"])).resolve()
            if not entrada.is_relative_to(base_resuelta):
                raise ValueError(
                    f"norma {slug}: articulos_file fuera del directorio de config: "
                    f"{spec['articulos_file']!r} (usá una ruta dentro de {base_resuelta})")
            text = entrada.read_text(encoding="utf-8")
            arts = split_articles(text, pattern)
        else:
            raise ValueError(f"norma {slug}: falta articulos_file u o_articulos")
        if not arts:
            raise ValueError(f"norma {slug}: cero artículos (paquete vacío no se sella)")

        for num, text in arts:
            if not text or not text.endswith(TERMINAL):
                raise ValueError(
                    f"norma {slug} art. {num}: texto truncado (no cierra la frase); "
                    "revisá la descarga antes de sellar")
            digest = sha_text(text)
            eid = f"art_{num:04d}"
            aid = f"{nid}/{eid}"
            write_json(out / "articulos" / f"articulo_{slug}_{eid}.json", {
                "@id": aid, "@type": "Article", "eId": eid, "isPartOf": nid,
                "label": str(num), "text": text, "textSha256": digest,
                "citation": {"status": "CITABLE", "completenessVerified": True,
                             "textSha256": digest,
                             "verificationMethod": f"texto de entrada {spec.get('articulos_file', 'config')}; cierre de frase verificado; obtenido {retrieved_at}"},
                "temporal": {"from": desde, "to": None, "status": "VIGENTE"},
                "provenance": {"@type": "prov:Entity", "wasDerivedFrom": spec["fuente_uri"],
                               "generatedAtTime": retrieved_at, "datasetVersion": dataset,
                               "retrievedAt": retrieved_at, "sourceLabel": f"Artículo {num}",
                               "wasGeneratedBy": prov_id}})
            art_count += 1
            edge_count += 1
            write_json(out / "edges" / f"edge_{edge_count:05d}_derived_from.json", {
                "@id": f"{BASE_IRI}edges/{sha_bytes(aid.encode())[:16]}",
                "@type": "Edge", "type": "DERIVED_FROM",
                "source": aid, "target": f"{BASE_IRI}prov/dataset/{dataset}"})

    write_json(out / "pack.json", {
        "@id": f"{BASE_IRI}packages/country/v1", "format": "dike-country-pack-v1",
        "pais": code, "includedNorms": pack_codes, "version": "1.0.0"})
    write_json(out / "provenance" / "build_activity.json", {
        "@id": prov_id, "@type": "prov:Activity",
        "generatedAtTime": retrieved_at, "datasetVersion": dataset,
        "wasDerivedFrom": pais["fuente_url"], "pais": code,
        "nota": "Actividad de construcción del paquete; los nodos citan esta actividad en wasGeneratedBy."})
    write_json(out / "BUILD_REPORT.json", {
        "@id": f"{BASE_IRI}reports/country-build/{sha_bytes((code + retrieved_at).encode())[:16]}",
        "normCount": norm_count, "articleCount": art_count, "edgeCount": edge_count,
        "attribution": pais["fuente_atribucion"], "datasetVersion": dataset,
        "retrievedAt": retrieved_at,
        "nota": "Paquete genérico por país; no es un manifiesto BCN/LeyChile."})
    # MANIFEST propio: hash de cada archivo distribuible (excluye el propio).
    files = []
    for path in sorted(out.rglob("*")):
        if path.is_file() and path.name != "MANIFEST.json" and "__pycache__" not in path.parts:
            files.append({"path": path.relative_to(out).as_posix(),
                          "bytes": path.stat().st_size, "sha256": sha_file(path)})
    core = {"@id": f"{BASE_IRI}packages/country/v1/manifest",
            "format": "dike-country-pack-manifest-v1", "packageVersion": "1.0.0",
            "source": pais["fuente_atribucion"],
            "dataSource": {"endpoint": pais["fuente_url"], "datasetVersion": dataset,
                           "retrievedAt": retrieved_at},
            "files": files}
    core["manifestCoreSha256"] = sha_text(canon(core).decode("utf-8"))
    write_json(out / "MANIFEST.json", core)
    return {"ok": True, "normas": norm_count, "articulos": art_count,
            "edges": edge_count, "salida": str(out)}


def validate(pack: Path) -> dict:
    errors: list[str] = []
    if not (pack / "MANIFEST.json").is_file():
        return {"ok": False, "errors": ["falta MANIFEST.json"]}
    man = json.loads((pack / "MANIFEST.json").read_text(encoding="utf-8"))
    if man.get("format") != "dike-country-pack-manifest-v1":
        errors.append("MANIFEST no es de este formato (¿paquete BCN u otro?)")
    core = {k: v for k, v in man.items() if k != "manifestCoreSha256"}
    if man.get("manifestCoreSha256") != sha_bytes(canon(core)):
        errors.append("manifestCoreSha256 no coincide (MANIFEST manipulado o corrupto)")
    # M2: el paquete no puede contener symlinks: validate() sigue los
    # enlaces al leer/hashear y copytree los materializaría, con lo que
    # un paquete artesanal podría colar contenido externo al MANIFEST.
    for p in sorted(pack.rglob("*")):
        if p.is_symlink():
            errors.append(f"symlink dentro del paquete: {p.relative_to(pack)}")
    for name in ("pack.json", "BUILD_REPORT.json", "MANIFEST.json"):
        f = pack / name
        if f.is_file() and f.read_bytes() != canon(json.loads(f.read_text(encoding="utf-8"))):
            errors.append(f"JSON no canónico: {name}")
    nodes: dict[str, dict] = {}
    for d in ("normas", "articulos", "vigencia", "provenance"):
        for f in sorted((pack / d).glob("*.json")) if (pack / d).is_dir() else []:
            try:
                n = json.loads(f.read_text(encoding="utf-8"))
            except Exception as exc:  # noqa: BLE001
                errors.append(f"JSON inválido {f.name}: {exc}"); continue
            if f.read_bytes() != canon(n):
                errors.append(f"JSON no canónico: {f.relative_to(pack)}")
            if n.get("@id") in nodes:
                errors.append(f"@id duplicado: {n.get('@id')}")
            nodes[n.get("@id", "")] = n
    edges = []
    for f in sorted((pack / "edges").glob("*.json")) if (pack / "edges").is_dir() else []:
        e = json.loads(f.read_text(encoding="utf-8")); edges.append(e)
        if e.get("type") not in {"CONTAINS", "DERIVED_FROM", "MODIFIES"}:
            errors.append(f"edge de tipo no permitido: {e.get('@id')}")
        for side in ("source", "target"):
            # target puede ser el nodo de dataset (externo al paquete)
            if side == "source" and e.get(side) not in nodes:
                errors.append(f"edge huérfano en source: {e.get('@id')}")
    report_path = pack / "BUILD_REPORT.json"
    if report_path.is_file():
        rep = json.loads(report_path.read_text(encoding="utf-8"))
        disk = {"normCount": len(list((pack / "normas").glob("*.json"))),
                "articleCount": len(list((pack / "articulos").glob("*.json"))),
                "edgeCount": len(edges)}
        for k, v in disk.items():
            if rep.get(k) != v:
                errors.append(f"BUILD_REPORT.{k}={rep.get(k)} != disco={v}")
    for n in nodes.values():
        if n.get("@type") == "Article":
            t = n.get("text", "")
            if not t.strip().endswith(TERMINAL):
                errors.append(f"artículo truncado: {n.get('@id')}")
            if n.get("textSha256") != sha_text(t):
                errors.append(f"textSha256 no coincide: {n.get('@id')}")
            if n.get("isPartOf") not in nodes:
                errors.append(f"isPartOf huérfano: {n.get('@id')}")
            c = n.get("citation") or {}
            if c.get("status") != "CITABLE" or c.get("completenessVerified") is not True:
                errors.append(f"artículo no citable: {n.get('@id')}")
    listed: set[str] = set()
    for item in man.get("files", []):
        rel = item.get("path", "") if isinstance(item, dict) else ""
        pp = PurePosixPath(rel)
        if not rel or pp.is_absolute() or ".." in pp.parts:
            errors.append(f"ruta insegura en MANIFEST: {rel!r}")
            continue
        listed.add(rel)
        p = pack / rel
        if not p.is_file():
            errors.append(f"archivo del MANIFEST ausente: {rel}")
        elif sha_file(p) != item.get("sha256") or p.stat().st_size != item.get("bytes"):
            errors.append(f"hash/tamaño no coincide: {rel}")
    on_disk = {p.relative_to(pack).as_posix() for p in pack.rglob("*")
               if p.is_file() and p.name != "MANIFEST.json" and "__pycache__" not in p.parts}
    for extra in sorted(on_disk - listed):
        errors.append(f"archivo en disco no listado en MANIFEST: {extra}")
    for missing in sorted(listed - on_disk):
        errors.append(f"archivo del MANIFEST no está en el paquete: {missing}")
    return {"ok": not errors, "errors": errors}


def scaffold(pais: str, salida: Path) -> dict:
    cfg = {
        "pais": {"codigo": pais, "nombre": "COMPLETAR: nombre del país",
                 "fuente_atribucion": "COMPLETAR: atribución exigida por la fuente oficial",
                 "fuente_url": "COMPLETAR: URL pública de la fuente oficial"},
        "patron_articulo": r"^Artículo\s+(\d+)\b",
        "dataset_version": "COMPLETAR: fecha de la versión descargada (AAAA-MM-DD)",
        "normas": [{
            "slug": "COMPLETAR_slug_minusculas", "tipo": "COMPLETAR: codigo|ley|…",
            "titulo": "COMPLETAR: título oficial",
            "fuente_uri": "COMPLETAR: URI de la norma en la fuente",
            "fuente_documento_url": "COMPLETAR: URL del documento oficial",
            "vigente_desde": "COMPLETAR: AAAA-MM-DD",
            "anio": "COMPLETAR: año de la norma",
            "articulos_file": "COMPLETAR: ruta al .txt descargado"}]}
    write_json(salida, cfg)
    return {"ok": True, "plantilla": str(salida),
            "nota": "Completá los campos COMPLETAR y descargá los textos de la fuente oficial antes de build."}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build"); b.add_argument("--config", type=Path, required=True)
    b.add_argument("--salida", type=Path, required=True)
    b.add_argument("--force", action="store_true", help="reconstruir sobre un directorio de salida no vacío")
    v = sub.add_parser("validate"); v.add_argument("--paquete", type=Path, required=True)
    s = sub.add_parser("scaffold"); s.add_argument("--pais", required=True)
    s.add_argument("--salida", type=Path, required=True)
    a = ap.parse_args(argv)
    try:
        if a.cmd == "build":
            print(json.dumps(build(a.config, a.salida, force=a.force), ensure_ascii=False, indent=2))
        elif a.cmd == "validate":
            r = validate(a.paquete)
            print(json.dumps(r, ensure_ascii=False, indent=2))
            if not r["ok"]:
                return 1
        else:
            print(json.dumps(scaffold(a.pais, a.salida), ensure_ascii=False, indent=2))
    except (ValueError, FileNotFoundError, KeyError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, indent=2))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
