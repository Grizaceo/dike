"""Fixes de la revisión de seguridad: M1 (config no lee fuera de su
directorio), M2 (validate rechaza symlinks en el paquete) y L1 (padre
symlink ya no rechaza archivos legítimos; el componente final sigue sin
seguirse)."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

PLUGIN = Path(__file__).resolve().parents[1]
EJEMPLO = PLUGIN / "ejemplos" / "entrada-ejemplo"


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


builder = _load("construir_paquete_normas", PLUGIN / "scripts" / "construir_paquete_normas.py")
adapter = _load("dike_adapter", PLUGIN / "__init__.py")


def _cfg_con_articulos(tmp_path, articulos_file, nombre="cfg.json"):
    # La config vive en su propio directorio: todo lo que cuelga de
    # tmp_path pero fuera de config/ es "fuera del directorio de config".
    cfg_dir = tmp_path / "config"
    cfg_dir.mkdir(exist_ok=True)
    cfg = json.loads((EJEMPLO / "config.json").read_text(encoding="utf-8"))
    cfg["normas"] = [dict(cfg["normas"][0], articulos_file=articulos_file)]
    path = cfg_dir / nombre
    path.write_text(json.dumps(cfg), encoding="utf-8")
    return path


def test_m1_ruta_absoluta_fuera_de_config_se_rechaza(tmp_path):
    fuera = tmp_path / "fuera"
    fuera.mkdir()
    (fuera / "x.txt").write_text("Artículo 1. Texto de prueba.\n", encoding="utf-8")
    cfg = _cfg_con_articulos(tmp_path, str(fuera / "x.txt"))
    with pytest.raises(ValueError, match="fuera del directorio de config"):
        builder.build(cfg, tmp_path / "salida")


def test_m1_traversal_con_puntos_se_rechaza(tmp_path):
    cfg = _cfg_con_articulos(tmp_path, "../entrada-ejemplo/codigo_ejemplo.txt")
    with pytest.raises(ValueError, match="fuera del directorio de config"):
        builder.build(cfg, tmp_path / "salida")


def test_m1_symlink_que_escapa_se_rechaza(tmp_path):
    real = tmp_path / "real"
    real.mkdir()
    (real / "x.txt").write_text("Artículo 1. Texto de prueba.\n", encoding="utf-8")
    cfg_dir = tmp_path / "config"
    cfg_dir.mkdir(exist_ok=True)
    (cfg_dir / "enlace.txt").symlink_to(real / "x.txt")
    cfg = _cfg_con_articulos(tmp_path, "enlace.txt")
    with pytest.raises(ValueError, match="fuera del directorio de config"):
        builder.build(cfg, tmp_path / "salida")


def test_m2_symlink_en_paquete_se_rechaza(tmp_path):
    out = tmp_path / "paquete"
    builder.build(EJEMPLO / "config.json", out, retrieved_at="2026-01-02T00:00:00Z")
    assert builder.validate(out) == {"ok": True, "errors": []}
    un_articulo = sorted((out / "articulos").glob("*.json"))[0]
    (out / "articulos" / "enlace.json").symlink_to(un_articulo)
    report = builder.validate(out)
    assert not report["ok"]
    assert any("symlink" in e for e in report["errors"])


def test_l1_padre_symlink_ya_no_rechaza(tmp_path):
    real = tmp_path / "real"
    real.mkdir()
    (real / "escrito.md").write_text("art. 1 del Código Civil.\n", encoding="utf-8")
    enlace = tmp_path / "enlace"
    enlace.symlink_to(real, target_is_directory=True)
    texto = adapter._texto_input({"ruta": str(enlace / "escrito.md")})
    assert texto.strip() == "art. 1 del Código Civil."


def test_l1_archivo_symlink_sigue_rechazado(tmp_path):
    real = tmp_path / "real.md"
    real.write_text("art. 1 del Código Civil.\n", encoding="utf-8")
    link = tmp_path / "link.md"
    link.symlink_to(real)
    with pytest.raises(ValueError, match="without symlinks"):
        adapter._texto_input({"ruta": str(link)})

