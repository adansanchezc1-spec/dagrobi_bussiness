# Suite de Redes Sociales y Agente de Mercadeo B2B · DagroBI

**Empresa**: DagroBI Colombia · StatsFirm Colombia (`NIT 901.452.880-1` · `statsfirmco@gmail.com`)  
**Plataforma Tecnológica Base**: [`C:\Users\ADAN\OneDrive\Documentos\AgroStatsApp`](file:///C:/Users/ADAN/OneDrive/Documentos/AgroStatsApp) (`DagroBI · AgroStatsApp v3.2.0`)  
**Marco Metodológico**: **PDCO** (*Plan · Development · Control · Operations*) + **Política de Cero Datos Ficticios (ISO/IEC 25012 & DAMA-DMBOK 2)** + **Política de Cero Costos en Redes Sociales**  
**Fecha de Actualización**: `2026-12-02`  

---

## 1. Arquitectura de la Carpeta `social_networks/`

```mermaid
flowchart TD
    subgraph SUITE ["CARPETA: social_networks/ (Ecosistema Social B2B de DagroBIApp v3.0.0)"]
        A0["00-marketing-agent.md<br/>Agente de Mercadeo Estrategico B2B (AgroGrowth-AI)<br/>Reglas ISO/DAMA-BOK, Cero Costos en Redes, Tokens OKLCH e ICPs"]
        
        A1["01-social-media-master-plan.md<br/>Plan Maestro de Redes Sociales Omnicanal<br/>5 Pilares D1-D8, Calendario de 4 Semanas, UTMs y KPIs"]
        
        A2["02-facebook-page-blueprint.md<br/>Diseno de la Pagina Oficial de Facebook (@DagroBIColombia)<br/>Maqueta Visual, Portafolio de 8 Soluciones/Servicios, 5 Posts, Grupo y Messenger"]
        
        A3["03-instagram-profile-blueprint.md<br/>Diseno del Perfil Oficial de Instagram (@dagrobi.co)<br/>Bio SEO, 7 Highlights, Grid 9 Posts, 4 Guiones de Reels, 2 Carruseles y DMs"]
        
        A4["04-whatsapp-business-blueprint.md<br/>Diseno y Automatizacion de WhatsApp Business<br/>Portafolio de 10 Soluciones, Bot Consultivo, 15 Atajos y Boletin del Lunes"]
    end

    A0 -->|"Gobierna y planea"| A1
    A1 -->|"Despliega en cada canal"| A2 & A3 & A4
```

---

## 2. Índice de Documentos y Entregables

| # | Archivo | Fase PDCO | Contenido Principal |
|:---:|---|---|---|
| **00** | [**Agente de Mercadeo B2B (`00-marketing-agent.md`)**](00-marketing-agent.md) | `PLAN` | Especificación completa del agente **`AgroGrowth-AI`** en Markdown (YAML frontmatter + System Prompt): base de conocimiento de `AgroStatsApp v3.0.0`, exclusión estricta de operación de fincas/ganado, **Política de Cero Costos/Precios en Redes Sociales**, Política de Cero Datos Ficticios, tokens visuales OKLCH (`design_tokens.css`), matriz ICP y fórmulas de copywriting. |
| **01** | [**Plan Maestro de Redes Sociales (`01-social-media-master-plan.md`)**](01-social-media-master-plan.md) | `PLAN → CONTROL` | Arquitectura omnicanal sincronizada hacia `/register`, `/dashboard` y `/dashboard?tab=agent`, los **5 Pilares de Contenido (`D1–D8`, `DataMaster-AI`, `OLAP`, `01–05`)**, manual visual OKLCH, cadencia semanal, parrilla detallada de 4 semanas, enlaces UTM, estrategia de difusión B2B y tablero de KPIs. |
| **02** | [**Diseño de Página de Facebook (`02-facebook-page-blueprint.md`)**](02-facebook-page-blueprint.md) | `DEVELOPMENT` | Maqueta visual completa de **`DagroBI Colombia · Inteligencia Agroempresarial` (`@DagroBIColombia`)**, sección "Información", **Portafolio de 8 Soluciones y Servicios B2B (sin tarifas públicas)**, Publicación Fijada (*Pinned Post*), 4 publicaciones técnicas listas para copiar, estrategia de Grupo Privado, Facebook Lives y bot de Messenger. |
| **03** | [**Diseño de Perfil de Instagram (`03-instagram-profile-blueprint.md`)**](03-instagram-profile-blueprint.md) | `DEVELOPMENT` | Maqueta visual de **`@dagrobi.co`**, biografía SEO, estructura Bio-Link, **7 Historias Destacadas (*Highlights*)**, Grid de 9 publicaciones iniciales, **4 Guiones de Reels segundo a segundo**, **2 Carruseles de 7 slides** y automatización de DMs por palabra clave (`DATOS`, `IA`, `ARBITRAJE`, `ICA`, `SERVICIOS`). |
| **04** | [**Diseño de WhatsApp Business (`04-whatsapp-business-blueprint.md`)**](04-whatsapp-business-blueprint.md) | `OPERATIONS` | Maqueta del perfil verificado de **WhatsApp Business**, **Portafolio nativo con 10 soluciones y servicios (`AG-P01..P05` y `AG-S01..S05`, sin mostrar costos)**, flujo de bot conversacional con clasificación por operación y volumen, **15 respuestas rápidas (`/registro`, `/suite`, `/olap`, `/ia`, `/ica`, `/arbitraje`, `/clima`, `/ml`, `/servicios`, etc.)**, plantilla de *"El Boletín del Lunes 6:00 AM"* y 7 etiquetas CRM. |
| **05** | [**Plan Maestro de Diseño Gráfico y Prompts (`05-brand-design-plan-and-prompts.md`)**](05-brand-design-plan-and-prompts.md) | `PLAN → DEV` | Plan visual *Bio-Data Precision & Editorial Intelligence*, zonas seguras, paleta OKLCH sin tonos naranjas y **3 Prompts Maestros** (Logo Corporativo, Avatar Isotipo, Banner `16:9` y Plantillas de Carrusel `4:5`) producidos por el agente de Antigravity [**`AgroDesign-AI`**](../.agents/skills/agrostats-social-graphic-designer/SKILL.md). |
| **06** | [**Guiones Maestros de Video Avatar B2B (`06-avatar-video-scripts-b2b.md`)**](06-avatar-video-scripts-b2b.md) | `DEVELOPMENT` | Dirección de arte *Bone & Emerald* para avatar en video (HeyGen/Synthesia/ElevenLabs), **Guión Corporativo 60 s (`16:9`)**, **Guión Reel/Ads 30 s (`9:16`)**, **Guión WhatsApp 20 s** y **3 Hooks A/B** por segmento sin mencionar precios. |
| **ASSETS** | [**Activos de Marca Generados (`brand_assets/`)**](brand_assets/) | `DEVELOPMENT` | **Logo Oficial (`dagrobi-logo-official.png` `1024×1024`)**, **Avatar Isotipo Circular (`dagrobi-avatar-isotipo.png` `1024×1024`)**, **Banner Corporativo `16:9` (`dagrobi-banner-social.png`)**, **Portada Facebook (`dagrobi-banner-facebook-1640x856.png`)** y **Master Vectorial (`dagrobi-logo-master.svg`)**. |
