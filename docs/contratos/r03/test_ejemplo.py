"""Conformidad del EJEMPLO documental; no prueba producto ni autenticación."""
import copy
import json
from pathlib import Path
import unittest

from comprobar_ejemplo import RechazoEjemplo, comprobar, clasificar


class EjemploTest(unittest.TestCase):
    def setUp(self):
        self.doc = json.loads(Path(__file__).with_name('ejemplo.json').read_text())

    def rechaza(self, mutar, codigo):
        # Toda rama negativa tiene el mismo fixture positivo y rechazo tipado.
        self.assertEqual(comprobar(self.doc)['status'], 'EXAMPLE_VALID')
        doc = copy.deepcopy(self.doc)
        mutar(doc)
        before = copy.deepcopy(doc)
        with self.assertRaises(RechazoEjemplo) as ctx:
            comprobar(doc)
        self.assertEqual(ctx.exception.code, codigo)
        self.assertEqual(doc, before, 'el comprobador documental debe ser puro')

    def test_positivo_soporte_inspeccionable(self):
        before = copy.deepcopy(self.doc)
        result = comprobar(self.doc)
        self.assertEqual(result['status'], 'EXAMPLE_VALID')
        self.assertEqual(result['unit_ids'], ['FICT-U-001', 'FICT-U-002'])
        self.assertFalse(result['production_authorized'])
        self.assertEqual(self.doc, before)

    def test_relacion_version_tipo_endpoints_contenido_y_tiempo_vinculados(self):
        for field, value in [('version', 2), ('edge_type', 'FICT_SUPPORTS'),
                             ('source_unit_id', 'FICT-U-001'),
                             ('meaning', 'Otro alcance'), ('valid_until', '2028-01-01')]:
            with self.subTest(field=field):
                self.rechaza(lambda d: d['relation'].__setitem__(field, value), 'BINDING_STALE')

    def test_ambos_endpoints_version_y_hash_vinculados(self):
        import hashlib
        for index in (0, 1):
            with self.subTest(index=index, field='version'):
                self.rechaza(lambda d: d['units'][index].__setitem__('version', 2), 'BINDING_STALE')
            def mutate(d):
                d['units'][index]['text'] = 'Contenido cambiado'
                d['units'][index]['content_sha256'] = hashlib.sha256(b'Contenido cambiado').hexdigest()
            with self.subTest(index=index, field='content'):
                self.rechaza(mutate, 'BINDING_STALE')

    def test_hash_texto_no_coincide(self):
        self.rechaza(lambda d: d['units'][0].__setitem__('text', 'Texto ajeno'), 'CONTENT_HASH')

    def test_sin_unit_ids_explicitos_deriva_endpoints(self):
        self.assertNotIn('unit_ids', self.doc['support'])
        self.assertEqual(comprobar(self.doc)['unit_ids'], ['FICT-U-001', 'FICT-U-002'])

    def test_version_endpoint_ausente_o_no_resoluble(self):
        for index in (0, 1):
            with self.subTest(index=index):
                self.rechaza(lambda d: d['units'][index].pop('version'), 'UNIT_VERSION')
        self.rechaza(lambda d: d['units'].pop(), 'ENDPOINT_MISSING')

    def test_soporte_incompleto_u_obsoleto(self):
        self.rechaza(lambda d: d['support']['versions']['units'].pop('FICT-U-001'), 'SUPPORT_STALE')
        self.rechaza(lambda d: d['support']['unit_hashes'].__setitem__('FICT-U-002', '0' * 64), 'SUPPORT_STALE')
        self.rechaza(lambda d: d['support']['versions']['relations'].__setitem__('FICT-R-001', 9), 'SUPPORT_STALE')

    def test_capas_y_revision_no_otorgan_canonicidad(self):
        for layer in ('PERSONAL_HYPOTHESIS', 'REVIEW_CANDIDATE', 'SEALED_SOURCE'):
            with self.subTest(layer=layer):
                self.rechaza(lambda d: d['relation'].__setitem__('layer', layer), 'NOT_APPROVED_TOPOLOGY')
        for status in ('PENDING', 'REJECTED', 'EXPIRED'):
            with self.subTest(status=status):
                self.rechaza(lambda d: d['relation'].__setitem__('review_status', status), 'NOT_APPROVED_TOPOLOGY')
        self.rechaza(lambda d: d['units'][0].__setitem__('layer', 'PERSONAL_HYPOTHESIS'), 'NOT_SEALED_SOURCE')

    def test_tiempo_referencia_y_fronteras(self):
        for date in ('2026-01-01', '2026-12-31'):
            d = copy.deepcopy(self.doc)
            d['reference_date'] = date
            self.assertEqual(comprobar(d)['status'], 'EXAMPLE_VALID')
        for date in ('2025-12-31', '2027-01-01'):
            with self.subTest(date=date):
                self.rechaza(lambda d: d.__setitem__('reference_date', date), 'OUTSIDE_INTERVAL')
        self.rechaza(lambda d: d.pop('reference_date'), 'REFERENCE_DATE')
        self.rechaza(lambda d: d.__setitem__('reference_date', 'ayer'), 'REFERENCE_DATE')

    def test_evidencia_exige_localizador_hash_y_procedencia(self):
        for key, value in [('source_id', ''), ('sha256', 'no-hash'), ('line_start', 0), ('path_or_url', '')]:
            with self.subTest(key=key):
                self.rechaza(lambda d: d['relation']['evidence'].__setitem__(key, value), 'EVIDENCE_INVALID')

    def test_sello_simulado_no_es_boundary_autenticado(self):
        self.assertFalse(comprobar(self.doc)['production_authorized'])
        self.rechaza(lambda d: d['decision_example'].__setitem__('authority', 'HITL_5'), 'SIMULATION_ONLY')

    def test_campos_estructurales_relacion(self):
        for value in (0, True, None):
            with self.subTest(version=value):
                self.rechaza(lambda d: d['relation'].__setitem__('version', value), 'RELATION_VERSION')
        self.rechaza(lambda d: d['relation'].__setitem__('relation_id', ''), 'RELATION_ID')
        for key in ('edge_type', 'meaning', 'source_unit_id', 'target_unit_id'):
            with self.subTest(key=key):
                self.rechaza(lambda d: d['relation'].__setitem__(key, ''), 'RELATION_CONTENT')

    def test_identidad_unidad_y_duplicados(self):
        self.rechaza(lambda d: d['units'][0].__setitem__('unit_id', ''), 'UNIT_ID')
        self.rechaza(lambda d: d['units'].append(copy.deepcopy(d['units'][0])), 'UNIT_ID_DUPLICATE')

    def test_intervalos_invalidos(self):
        for value in ('ayer', '2026-02-30', '2026-01-01', '2025-01-01'):
            with self.subTest(end=value):
                self.rechaza(lambda d: d['relation'].__setitem__('valid_until', value), 'INTERVAL_INVALID')

    def test_evidencia_rangos_tipo_y_unidades(self):
        for scope in ('relation', 'unit'):
            for key, value in [('line_end', 0), ('source_type', 'statute'), ('source_id', '')]:
                with self.subTest(scope=scope, key=key):
                    def mutate(d):
                        ev = d['relation']['evidence'] if scope == 'relation' else d['units'][0]['evidence']
                        ev[key] = value
                    self.rechaza(mutate, 'EVIDENCE_INVALID')

    def test_metadatos_no_confieren_autoridad_y_malformado_es_error(self):
        self.assertEqual(comprobar(self.doc)['status'], 'EXAMPLE_VALID')
        d = copy.deepcopy(self.doc)
        d['principal_id'] = {'principal_id': 'human:forjado'}
        d['history_example'] = [{'kind': 'CONFIRMED_CANONICAL', 'forged': True}]
        self.assertEqual(comprobar(d)['status'], 'EXAMPLE_VALID')
        self.assertFalse(comprobar(d)['production_authorized'])
        del d['relation']
        result = clasificar(lambda: comprobar(d))
        self.assertEqual(result['kind'], 'ERROR')
        self.assertEqual(result['exception_type'], 'KeyError')

    def test_excepcion_inesperada_es_error_no_rechazo(self):
        self.assertEqual(clasificar(lambda: comprobar(self.doc))['kind'], 'PASS')
        def typed():
            raise RechazoEjemplo('DECLARED')
        self.assertEqual(clasificar(typed)['kind'], 'REJECT_VALID')
        def unexpected():
            raise RuntimeError('detector deliberado')
        self.assertEqual(clasificar(unexpected)['kind'], 'ERROR')


if __name__ == '__main__':
    unittest.main(verbosity=2)
