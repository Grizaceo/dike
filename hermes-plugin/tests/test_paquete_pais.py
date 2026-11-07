"""Tests del constructor genérico de paquetes por país y del mapa de ejemplos."""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

PLUGIN = Path(__file__).resolve().parents[1]
EJEMPLO = PLUGIN / "ejemplos" / "entrada-ejemplo"


def _load_builder():
    spec = importlib.util.spec_from_file_location(
        "construir_paquete_normas", PLUGIN / "scripts" / "construir_paquete_normas.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


builder = _load_builder()


@pytest.fixture()
def paquete(tmp_path):
    out = tmp_path / "paquete-ejemplo"
    result = builder.build(EJEMPLO / "config.json", out, retrieved_at="2026-01-02T00:00:00Z")
    assert result["ok"] and result["normas"] == 2 and result["articulos"] == 5
    return out


def test_ejemplo_construye_y_valida(paquete):
    report = builder.validate(paquete)
    assert report == {"ok": True, "errors": []}
    rep = json.loads((paquete / "BUILD_REPORT.json").read_text(encoding="utf-8"))
    assert rep["articleCount"] == 5 and rep["normCount"] == 2
    man = json.loads((paquete / "MANIFEST.json").read_text(encoding="utf-8"))
    assert man["format"] == "dike-country-pack-manifest-v1"
    assert man["source"].startswith("Fuente oficial del País Ejemplo")


def test_hash_y_citabilidad_de_cada_articulo(paquete):
    for art in (paquete / "articulos").glob("*.json"):
        node = json.loads(art.read_text(encoding="utf-8"))
        assert node["textSha256"] == builder.sha_text(node["text"])
        assert node["citation"]["status"] == "CITABLE"


def test_scaffold_crea_plantilla(tmp_path):
    out = tmp_path / "mx.json"
    result = builder.scaffold("mx", out)
    cfg = json.loads(out.read_text(encoding="utf-8"))
    assert result["ok"] and cfg["pais"]["codigo"] == "mx"
    assert "COMPLETAR" in cfg["pais"]["nombre"]


def test_texto_truncado_falla(tmp_path):
    cfg = json.loads((EJEMPLO / "config.json").read_text(encoding="utf-8"))
    (tmp_path / "roto.txt").write_text("Artículo 1. Texto sin cierre de frase", encoding="utf-8")
    cfg["normas"] = [dict(cfg["normas"][0], articulos_file="roto.txt")]
    cfg_path = tmp_path / "cfg.json"
    cfg_path.write_text(json.dumps(cfg), encoding="utf-8")
    with pytest.raises(ValueError, match="truncado"):
        builder.build(cfg_path, tmp_path / "salida")


def test_sin_articulos_falla(tmp_path):
    cfg = json.loads((EJEMPLO / "config.json").read_text(encoding="utf-8"))
    (tmp_path / "vacio.txt").write_text("Preámbulo sin artículos.", encoding="utf-8")
    cfg["normas"] = [dict(cfg["normas"][0], articulos_file="vacio.txt")]
    cfg_path = tmp_path / "cfg.json"
    cfg_path.write_text(json.dumps(cfg), encoding="utf-8")
    with pytest.raises(ValueError, match="sin artículos"):
        builder.build(cfg_path, tmp_path / "salida")


def test_sin_atribucion_falla(tmp_path):
    cfg = json.loads((EJEMPLO / "config.json").read_text(encoding="utf-8"))
    cfg["pais"]["fuente_atribucion"] = ""
    cfg_path = tmp_path / "cfg.json"
    cfg_path.write_text(json.dumps(cfg), encoding="utf-8")
    with pytest.raises(ValueError, match="fuente_atribucion"):
        builder.build(cfg_path, tmp_path / "salida")


def test_manipulacion_del_paquete_se_detecta(paquete):
    art = sorted((paquete / "articulos").glob("*.json"))[0]
    node = json.loads(art.read_text(encoding="utf-8"))
    node["text"] = node["text"] + " Texto agregado en silencio."
    art.write_bytes(builder.canon(node))
    report = builder.validate(paquete)
    assert not report["ok"]
    assert any("textSha256" in e or "hash" in e for e in report["errors"])


def test_manifest_manipulado_se_detecta(paquete):
    man_path = paquete / "MANIFEST.json"
    man = json.loads(man_path.read_text(encoding="utf-8"))
    man["source"] = "Atribución falsa"
    man_path.write_bytes(builder.canon(man))
    report = builder.validate(paquete)
    assert not report["ok"]
    assert any("manifestCoreSha256" in e for e in report["errors"])


def test_archivo_extra_no_listado_se_detecta(paquete):
    (paquete / "nota-suelta.txt").write_text("no está en el MANIFEST", encoding="utf-8")
    report = builder.validate(paquete)
    assert not report["ok"]
    assert any("no listado" in e for e in report["errors"])


def test_reconstruir_sobre_directorio_no_vacio_falla(tmp_path):
    out = tmp_path / "salida"
    builder.build(EJEMPLO / "config.json", out, retrieved_at="2026-01-02T00:00:00Z")
    with pytest.raises(ValueError, match="no vacío"):
        builder.build(EJEMPLO / "config.json", out, retrieved_at="2026-01-02T00:00:00Z")
    # Con --force sí reconstruye y el paquete sigue validando.
    builder.build(EJEMPLO / "config.json", out, retrieved_at="2026-01-02T00:00:00Z", force=True)
    assert builder.validate(out) == {"ok": True, "errors": []}


def test_provenance_tiene_nodo_de_actividad(paquete):
    act = paquete / "provenance" / "build_activity.json"
    assert act.is_file()
    node = json.loads(act.read_text(encoding="utf-8"))
    assert node["@type"] == "prov:Activity"


def test_mapa_identificadores_es_chico_y_verificable():
    mapa = json.loads((PLUGIN / "ejemplos" / "mapa-identificadores.json").read_text(encoding="utf-8"))
    assert len(mapa["entradas"]) <= 12
    sys.path.insert(0, str(PLUGIN / "motor"))
    import dike_id
    from dike_id import registros
    for entrada in mapa["entradas"]:
        gid = entrada.get("gid_v2")
        if entrada["id"] == "ej-07":
            # Negativo real: bien formado pero slug no registrado (S2).
            assert gid and not dike_id.es_valido(gid, slugs=registros.slugs(), tribunales=registros.tribunales())
        elif entrada["id"] == "ej-08":
            # Negativo real: sufijo truncado, sin GID v2 (ambiguo, no se adivina).
            assert gid is None
        elif gid:
            # Incluye ej-09: su GID v2 normalizado (0011) sí es válido.
            assert dike_id.es_valido(gid, slugs=registros.slugs(), tribunales=registros.tribunales()), entrada["id"]
