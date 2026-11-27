"""Comprobador PURO de un ejemplo documental cerrado, no API de producto.

No autentica, firma, edita, promueve ni entrega relaciones. El hash sólo vincula
contenido del ejemplo: cualquiera puede recalcularlo, no acredita autoridad.
"""
import hashlib
import json
import re
from datetime import date
from pathlib import Path


class RechazoEjemplo(ValueError):
    def __init__(self, code):
        self.code = code
        super().__init__(code)


def exigir(condition, code):
    if not condition:
        raise RechazoEjemplo(code)


def sha(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def fecha(value, code):
    exigir(isinstance(value, str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}', value), code)
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise RechazoEjemplo(code) from exc


def evidencia(ev):
    exigir(isinstance(ev, dict), 'EVIDENCE_INVALID')
    for field in ('source_id', 'path_or_url', 'claim_supported'):
        exigir(isinstance(ev.get(field), str) and bool(ev[field].strip()), 'EVIDENCE_INVALID')
    exigir(isinstance(ev.get('sha256'), str) and re.fullmatch(r'[0-9a-f]{64}', ev['sha256']), 'EVIDENCE_INVALID')
    exigir(type(ev.get('line_start')) is int and type(ev.get('line_end')) is int, 'EVIDENCE_INVALID')
    exigir(0 < ev['line_start'] <= ev['line_end'], 'EVIDENCE_INVALID')
    exigir(ev.get('source_type') == 'internal_doc', 'EVIDENCE_INVALID')


def binding(doc):
    """Proyección exclusivamente local, no identidad UMJ universal."""
    r = doc['relation']
    endpoints = {r['source_unit_id'], r['target_unit_id']}
    return {
        'relation': r,
        'units': [
            {key: u[key] for key in ('unit_id', 'version', 'content_sha256', 'evidence')}
            for u in sorted(doc['units'], key=lambda u: u['unit_id'])
            if u['unit_id'] in endpoints
        ],
    }


def comprobar(doc):
    exigir(doc.get('contract') == 'r03-documentary-example-v1' and doc.get('synthetic') is True, 'SIMULATION_ONLY')
    exigir(doc.get('decision_example', {}).get('authority') == 'SIMULATED_NOT_AUTHENTICATION', 'SIMULATION_ONLY')
    reference = fecha(doc.get('reference_date'), 'REFERENCE_DATE')
    r = doc['relation']
    exigir(r.get('layer') == 'APPROVED_TOPOLOGY' and r.get('review_status') == 'APPROVED', 'NOT_APPROVED_TOPOLOGY')
    exigir(type(r.get('version')) is int and r['version'] > 0, 'RELATION_VERSION')
    exigir(isinstance(r.get('relation_id'), str) and r['relation_id'].startswith('FICT-'), 'RELATION_ID')
    for key in ('edge_type', 'meaning', 'source_unit_id', 'target_unit_id'):
        exigir(isinstance(r.get(key), str) and bool(r[key].strip()), 'RELATION_CONTENT')
    units = {}
    for u in doc['units']:
        exigir(isinstance(u.get('unit_id'), str) and u['unit_id'].startswith('FICT-'), 'UNIT_ID')
        exigir(u['unit_id'] not in units, 'UNIT_ID_DUPLICATE')
        exigir(type(u.get('version')) is int and u['version'] > 0, 'UNIT_VERSION')
        exigir(u.get('layer') == 'SEALED_SOURCE', 'NOT_SEALED_SOURCE')
        exigir(isinstance(u.get('text'), str) and sha(u['text']) == u.get('content_sha256'), 'CONTENT_HASH')
        evidencia(u.get('evidence'))
        units[u['unit_id']] = u
    endpoint_ids = sorted({r['source_unit_id'], r['target_unit_id']})
    exigir(all(uid in units for uid in endpoint_ids), 'ENDPOINT_MISSING')
    evidencia(r.get('evidence'))
    start = fecha(r.get('valid_from'), 'INTERVAL_INVALID')
    end = fecha(r.get('valid_until'), 'INTERVAL_INVALID')
    exigir(start < end, 'INTERVAL_INVALID')
    digest = sha(json.dumps(binding(doc), sort_keys=True, separators=(',', ':'), ensure_ascii=False))
    exigir(digest == doc['decision_example'].get('binding_sha256'), 'BINDING_STALE')
    exigir(start <= reference < end, 'OUTSIDE_INTERVAL')
    support = doc.get('support', {})
    expected_versions = {'relations': {r['relation_id']: r['version']},
                         'units': {uid: units[uid]['version'] for uid in endpoint_ids}}
    exigir(support.get('relation_ids') == [r['relation_id']], 'SUPPORT_STALE')
    exigir(support.get('versions') == expected_versions, 'SUPPORT_STALE')
    exigir(support.get('unit_hashes') == {uid: units[uid]['content_sha256'] for uid in endpoint_ids}, 'SUPPORT_STALE')
    return {'status': 'EXAMPLE_VALID', 'unit_ids': endpoint_ids,
            'relation_ids': [r['relation_id']], 'reference_date': reference.isoformat(),
            'binding_sha256': digest, 'production_authorized': False}


def clasificar(fn):
    try:
        result = fn()
    except RechazoEjemplo as exc:
        return {'kind': 'REJECT_VALID', 'code': exc.code}
    except Exception as exc:
        return {'kind': 'ERROR', 'exception_type': type(exc).__name__}
    return {'kind': 'PASS', 'result': result}


if __name__ == '__main__':
    example = json.loads(Path(__file__).with_name('ejemplo.json').read_text())
    result = clasificar(lambda: comprobar(example))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result['kind'] == 'PASS' else 1)
