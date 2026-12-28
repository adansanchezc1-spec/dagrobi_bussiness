# ADR-004: Arquitectura de IA Segura (Chatbot Comercial P01 + RAG pgvector + Tools Backend)

- **Fecha:** 2026-12-24
- **Estado:** Propuesto (Actualizado v2.0 con integración P01 y P09)
- **Fase PDCO:** `PLAN → DEVELOPMENT`

## Contexto
La Sección 4.1 del alcance exige respuesta automática por chatbot comercial integrada directamente en `P01_Gestion_Comercial` (junto con captura de leads desde redes sociales y consentimiento `CP-PO-01` / Ley 1581), además de un asistente interno autenticado sobre documentos vigentes (`P09` / `QHSE-F-00`) y datos operativos en vivo.

## Decisión
1. Centralizar todas las interacciones de IA tras un **AI Gateway** desacoplado del proveedor LLM.
2. Integrar el **Chatbot Público** directamente con `P01` (precalificación, FAQ pública, registro en `COM-F-02` tras validar `CP-PO-01`, y handoff a asesor comercial).
3. Usar **PostgreSQL + `pgvector`** para RAG documental sincronizado con `P09_Gestion_Documental` (indexando solo versiones vigentes de `QHSE-F-00` con pre-filtro ACL y retiro inmediato de obsoletos).
4. Resolver consultas transaccionales y borradores de acción únicamente mediante **Tools Backend tipadas** con confirmación humana explícita y prohibición absoluta de SQL libre o aprobaciones autónomas (`SP-01` sigue siendo estrictamente humano).

## Consecuencias
- **Positivas:** Cumplimiento de Ley 1581 / `CP-PO-01` / `ADM-PO-03`, cero fuga entre canal público e interno, auditoría completa y libertad para cambiar de proveedor LLM.
- **Trade-offs:** Requiere mantener sincronizada la reindexación RAG ante cada publicación en `P09` y ejecutar suite adversarial en CI/Staging.
