# R03 — Contrato objetivo UMJ–grafo–evidencia–versión

**Estado:** propuesta documental con ejemplos ejecutables. No es contrato universal, componente graduado, parche de producto ni aprobación de R03. No conecta runtime, Hermes, modelos, corpus, DB ni circuito de promoción. Los ejemplos son ficticios y su comprobador no se importa desde el producto.

## Autoridad y alcance

La decisión D01 de R02 ratifica `/home/gris96/dike` como destino documental, **sin migración ni graduación**. D02 mantiene una referencia versionada provisional al revisor, D03 mantiene el ejemplo de IndexO como candidato opcional y L01 mantiene bloqueada la redistribución de componentes sin declaración. Aquí sólo se agregan documentos y código de comprobación original; no se copian fuentes del taller ni de review-graph.

Base de esta propuesta: `r02-cierre/HANDOFF_R03.md`, `r02-cierre/decision-propietario.json`, `contrato/README.md`, `contrato/brechas-pendientes.md`, `B_RECONCILIACION_PADRE.md`, `C_reejecucion_padre.json` y decisiones D01–L01, conservados en el expediente local `audits/continuacion-r01-r03-20261126/` del perfil del taller. Son contexto de diseño, no dependencia de ejecución ni datos redistribuidos aquí. Véase también `../../VISION.md`.

## 1. Identidad, versión y procedencia

- **Identidad lógica:** distingue el objeto a través del tiempo; no depende del nombre del archivo ni del número de versión. Los IDs `FICT-*` sólo pertenecen al espacio sintético de este ejemplo. No se altera ni normaliza un GID de entrada para hacerlo coincidir con otro dialecto.
- **Versión:** revisión inmutable de ese objeto. Cambiar contenido normativo, semántica o endpoints exige nueva versión; una corrección de identidad exige un mapeo trazable, nunca sustitución silenciosa. `unit_id + version + content_sha256` identifica el contenido exacto utilizado.
- **Localizador:** `source_id`, `path_or_url`, rango de líneas y hash de fuente. El hash del contenido de la unidad no equivale al hash del documento fuente. En producción debe definirse la representación de bytes/texto y el alcance del hash para cada fuente.
- **Procedencia de relación:** ID/versiones de endpoints, tipo, significado y evidencia del vínculo, además de origen de extracción y revisión donde el consumidor los soporte. Dos fuentes selladas no prueban por sí mismas que la relación entre ellas sea correcta.
- **Separación de formatos:** no se impone Algebra-UMJ-prototipo ni LegalKernel. Un consumidor puede proyectar tipos propios, pero debe declarar correspondencias y pérdidas. Sin puente validado entre GID de disposición y GID de artículo, no se afirma equivalencia.

## 2. Capas que no se colapsan

| Capa conceptual del ejemplo | Qué contiene | Qué no autoriza |
|---|---|---|
| `PERSONAL_HYPOTHESIS` | Hipótesis y relaciones de trabajo de una persona | Topología aprobada o conclusión material por mera etiqueta |
| `REVIEW_CANDIDATE` | Propuesta sometida a revisión, con procedencia | Canonicidad por estar listada, rankeada o aceptada en ámbito personal |
| `APPROVED_TOPOLOGY` | Relación revisada dentro del alcance de revisión declarado | Entrega canónica real: **APPROVED no canoniza** |
| `SEALED_SOURCE` | Captura identificada e íntegra de una fuente | Vigencia actual, verdad de toda afirmación o aprobación de relaciones |

Estas etiquetas son una **proyección documental local**, no nuevos enums de producto. `PENDING`, `LOCKED`, `REJECTED` y `EXPIRED` no pasan a topología aprobada. `PERSONAL_APPROVED` no equivale a aprobación del circuito canónico. El ejemplo sólo demuestra la selección de una relación declarada aprobada y fuentes separadas; no prueba que un humano efectivamente la revisó.

En el circuito real, `ReviewStatus` y `PromotionStatus` son ejes distintos. Se exige revisión humana y controles propios de review-graph/Ventana C. `EXPORTED`, `INSERTED`, entrega durable y confirmación por lectura exacta no deben deducirse de un booleano `promoted`. La verificación final exige ID, identidad, evidencia, versión y read-back del destino exacto. Nada de eso se ejecuta aquí.

## 3. Semántica y tiempo

La relación ficticia `FICT_EXCEPTS` va de la unidad que describe la excepción hacia la regla exceptuada. `meaning` hace explícito su alcance: **no simétrica, no transitiva** y sin traducción automática a una relación jurídica real. Un adaptador deberá declarar para cada tipo sus extremos admisibles, dirección, condiciones, excepciones e inferencias permitidas; un texto de evidencia no puede ampliar esos permisos.

El ejemplo usa intervalo **[valid_from, valid_until)** y `reference_date` explícita con fechas ISO. El límite inicial está incluido y el final excluido. Este intervalo expresa aplicabilidad **del vínculo ficticio**, no vigencia universal de normas chilenas ni fecha de publicación/entrada en vigor. Tiempo jurídico, tiempo de captura y tiempo de revisión deben conservarse separados en una integración. Falta de fecha, incertidumbre o conflicto temporal requieren laguna tipada, no vigencia supuesta.

## 4. Binding de decisión y soporte dependiente

El ejemplo define un digest SHA-256 sobre JSON UTF-8 con `sort_keys=True`, `separators=(',', ':')`, `ensure_ascii=False`:

1. Relación completa del ejemplo: ID, versión, tipo, extremos, significado, intervalo, evidencia y estados.
2. Endpoints ordenados por `unit_id`: ID, versión, hash de contenido y evidencia de cada uno.

`history_example` y campos extra como `principal_id` quedan fuera del binding y se ignoran: ni su presencia ni su alteración se validan como autoridad. Un documento malformado puede producir `ERROR`, nunca rechazo válido por excepción inesperada.

Es una receta **cerrada del ejemplo**, no canonicalización interoperable universal. Cambiar cualquiera de esos campos exige recomputar binding y, en el sistema objetivo, **obtener nueva decisión del boundary autorizado**, no simplemente recalcular el hash. Un hash no autentica ni firma: cualquier persona puede recomputarlo.

`decision_example.authority = SIMULATED_NOT_AUTHENTICATION` es advertencia, no credencial. No se acepta como sustituto `HITL_5`: ese gate del runtime protege `nif_patch`, no promoción LKG. Ni un dict con `principal_id`, ni un objeto que tenga `.actor`, ni el prefijo `human:` prueban autenticación. B1 requiere boundary real o inyección controlada expresamente autorizada; este comprobador no implementa ninguno.

El soporte conserva versiones de relación y **todos sus endpoints**, incluso sin `unit_ids` explícitos. Conserva también hashes de unidades. Un endpoint desconocido o sin versión impide soporte aparentemente completo. El resultado siempre devuelve `production_authorized: false`.

## 5. Cambios, historia y atomicidad requeridos

Contrato de escritura objetivo, **no implementado por estos archivos**:

1. Validar identidad autenticada, autorización, argumentos y versiones esperadas **antes** de cualquier mutación.
2. Preparar nueva versión y evento con actor, razón, ID estable, versiones/hashes antes y después, fecha, relaciones y soportes afectados.
3. Confirmar conjuntamente nueva versión, degradación/revalidación de dependientes e historial; si algo falla, conservar snapshot completo anterior. Un log de éxito sin transición válida no basta.
4. Mantener la revisión antigua ligada a su contenido histórico. No trasladarla automáticamente a la nueva versión.
5. Notas no cambian topología ni autoridad. Ediciones no promueven. Las relaciones personales permanecen fuera de topología aprobada.
6. Al cambiar UMJ/relación, declarar obsoleto el soporte dependiente y exigir revisión/decisión pertinente. Invalidar una caché del resolver no acredita este comportamiento.

`history_example` es sólo un evento ilustrativo; el comprobador no valida almacenamiento, autenticidad ni atomicidad de historia. Los tests de pureza prueban que **el comprobador** no modifica su entrada, no que el producto edite atómicamente. El positivo de edición y el negativo de snapshot íntegro B5 deben ejercerse en el adaptador autorizado antes de cerrar ese requisito.

## 6. Correspondencias reales y adiciones locales

| Concepto | Fuente inspeccionada | Diferencia del ejemplo |
|---|---|---|
| EvidenceRef | `shared/schemas/validation_contracts.py:21–30` | Se reutilizan los nombres de sus siete campos. El tipo actual admite hash/offsets ausentes y siete tipos de fuente; este ejemplo cerrado exige hash, líneas positivas y sólo `internal_doc` (no valida fuentes jurídicas reales). No se cambia el modelo. |
| Procedencia de candidato | `lexo_cli/pichanga/models.py:21–60` | `Candidate` aporta unit/doc IDs, extremos, extractor, offsets y text_hash. Las versiones y capas documentales no son campos descubiertos en ese tipo. |
| Estados personales | `lexo_cli/pichanga/models.py:10–18` | `PERSONAL_APPROVED` sigue separado del review canónico. |
| Revisión y entrega | referencia provisional `review_graph/models.py:15–20,39–53` | No hay import obligatorio: tablas y semántica documentales; no se copia ese módulo ni se acredita su licencia por analogía. |
| Contexto inspeccionable | `lexo_cli/nif_studio/executor.py`, `PlanExecution` | Este ejemplo es un artefacto separado, no se añade al executor ni a EvidenceRef. |
| Identidad, versiones, digest, intervalo y soporte del ejemplo | **Adición documental local** | No se atribuyen a un contrato UMJ universal ni a capacidad ya integrada. |

## 7. Ejecución y cobertura

Desde la raíz de Diké, con Python stdlib, sin instalaciones:

```bash
python -B docs/contratos/r03/comprobar_ejemplo.py
python -B -m unittest discover -s docs/contratos/r03 -p 'test_ejemplo.py' -v
```

La salida positiva es `EXAMPLE_VALID`, con IDs y digest inspeccionables, **siempre sin autorización de producción**. Los tests usan mutaciones sintéticas, control positivo por rama y rechazo tipado. El detector deliberado clasifica una excepción inesperada como `ERROR`, no abstención/rechazo válido. No hay skips ni expectedFailure en esta suite.

| Acceptance del roadmap | Evidencia aportada aquí | Límite |
|---|---|---|
| Identidades/localizadores/procedencia | Dos unidades, relación, EvidenceRef, versiones y digest; controles positivos y de modificación | No hay puente de identidades real ni verificación de bytes de fuente remota |
| Hipótesis/candidato/aprobado/fuente sellada | Tabla, ejemplo y negativos de capas/estados | Sin revisión humana ni entrega real |
| Semántica/temporalidad/revisión/cambios | Significado dirigido, intervalos y tests de fronteras; rechazo de binding/soporte obsoleto; historia objetivo descrita | Escritura/historial atómico y promoción todavía sin implementar/verificar |

**B1–B5 siguen pendientes en el adaptador histórico.** Los verdes de esta suite no son su reparación. Las corridas del baseline deben separar éxito normal, expectedFailure, error y unexpectedSuccess; no sumar todo como controles conformes. El RED inicial de esta suite es fallo de descubrimiento por módulo aún inexistente, no doce rechazos de dominio.

## 8. Gate pendiente

Antes de autorizar reparación: acordar consumidor, boundary de identidad/revisión, representación de versión/hash y alcance de cambios. Después: RED/GREEN B1–B5 sin xfail/skip, positivos reales de cada rama, snapshot completo, procedencia efectiva de imports y detector de excepciones. Para integración se requiere además comprobar la entrega real con read-back. Esta entrega no autoriza R04, migración, cambio de fuente, graduación, modelos, servicios, reindexado ni recursos adicionales.
