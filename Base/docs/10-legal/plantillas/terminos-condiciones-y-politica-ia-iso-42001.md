# Términos y Condiciones de Uso y Política de Gobierno de IA (ISO/IEC 42001)
**Entidad:** DagroBI & StatsolBI (`NIT 1019606600-1`)  
**Alcance:** Portal Corporativo, Suite Contable, `AgroStatsApp` y **Pancha AI Business**  
**Versión:** `3.1` · **Fecha:** `2026-12-25`

---

## 1. Términos Generales de Uso
- El acceso al Hub Corporativo (`/admin/`) es estrictamente privado y sujeto a credenciales personales bajo RBAC alineado a los 8 roles BPMN (`DIR`, `DA`, `PF`, `DS`, `DO`, `CI`, `BI`, `HR-FIN`).
- Queda prohibido compartir credenciales, extraer datos de terceros sin autorización o eludir controles de segregación de funciones (SoD).

## 2. Política de Inteligencia Artificial Responsable — Pancha AI Business (ISO/IEC 42001)
1. **Supervisión Humana Obligatoria (*Human-in-the-Loop*):** Pancha AI Business **nunca** ejecuta acciones de escritura (crear tickets en Jira/Linear/CRM, emitir facturas o enviar correos) sin aprobación explícita del usuario autenticado.
2. **Minimización de Datos:** No se envían contraseñas, tokens ni datos personales sensibles de Ley 1581 en prompts hacia proveedores LLM externos (DeepSeek/Qwen).
3. **Trazabilidad Auditable:** Toda propuesta, aprobación o rechazo de acción IA queda registrada con marca de tiempo, usuario y resultado (`/admin-api/pancha/audit`).
4. **Cero Alucinación Financiera:** Los cálculos contables, tributarios (DIAN) y de partida doble son ejecutados exclusivamente por motores deterministas auditados (`domain/`), nunca por inferencia probabilística del LLM.
