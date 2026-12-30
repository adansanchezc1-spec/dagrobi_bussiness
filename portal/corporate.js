/* Corporate case workspace. Uses the portal's existing session (zero window.prompt / window.confirm). */
(() => {
  const root = document.getElementById("corporate-workspace");
  if (!root) return;
  const $ = (id) => root.querySelector("#" + id);
  let catalog = {}, cases = [], selected = "";
  const notice = $("corp-notice");

  const api = async (path, options = {}) => {
    const headers = bffHeaders();
    if (options.body instanceof FormData) delete headers["Content-Type"];
    const response = await fetch("/admin-api/corporate" + path, { ...options, headers });
    if (!response.ok) {
      const detail = await response.json().catch(() => ({}));
      throw new Error(typeof detail.detail === "string" ? detail.detail : "Error " + response.status);
    }
    return response;
  };
  const post = async (path, body = {}) => (await api(path, { method: "POST", body: JSON.stringify(body) })).json();

  const el = (tag, value, parent) => {
    const node = document.createElement(tag);
    if (value != null) node.textContent = value;
    if (parent) parent.appendChild(node);
    return node;
  };
  const button = (parent, title, action, cls = "btn btn-outline btn-sm") => {
    const b = el("button", title, parent);
    b.type = "button";
    b.className = cls;
    b.onclick = () => perform(action);
    return b;
  };
  const inlineConfirmButton = (parent, label, confirmLabel, action) => {
    const wrap = el("span", null, parent);
    wrap.style.display = "inline-flex";
    wrap.style.gap = "0.35rem";
    const trigger = button(wrap, label, async () => {
      trigger.classList.add("hidden");
      confirmBtn.classList.remove("hidden");
      cancelBtn.classList.remove("hidden");
    });
    const confirmBtn = button(wrap, confirmLabel, async () => {
      confirmBtn.classList.add("hidden");
      cancelBtn.classList.add("hidden");
      trigger.classList.remove("hidden");
      await action();
    }, "btn btn-primary btn-sm hidden");
    const cancelBtn = button(wrap, "Cancelar", async () => {
      confirmBtn.classList.add("hidden");
      cancelBtn.classList.add("hidden");
      trigger.classList.remove("hidden");
    }, "btn btn-outline btn-sm hidden");
  };

  async function perform(action) {
    try {
      notice.textContent = "";
      await action();
    } catch (error) {
      notice.textContent = error.message;
    }
  }

  async function fillWithPanchaApi({ targetMode, draftKind = "", serviceType = "software", file, confirmed }) {
    if (!file) throw new Error("Selecciona un archivo PDF, DOCX, TXT o MD primero.");
    if (!confirmed) throw new Error("Marca la casilla de autorización para procesar con Gemini.");
    const fd = new FormData();
    fd.append("target_mode", targetMode);
    fd.append("draft_kind", draftKind);
    fd.append("service_type", serviceType);
    fd.append("external_processing_confirmed", "true");
    fd.append("file", file);
    const headers = bffHeaders();
    delete headers["Content-Type"];
    const res = await fetch("/admin-api/pancha/fill-corporate-fields", {
      method: "POST",
      headers,
      body: fd,
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.detail || `Error ${res.status}`);
    return data;
  }

  function applyCaseFieldsToCreateForm(fields = {}) {
    const form = $("corp-create");
    if (!form) return;
    for (const [k, v] of Object.entries(fields)) {
      if (v == null || String(v).trim() === "") continue;
      const input = form.elements[k];
      if (!input) continue;
      if (k === "units") {
        const up = String(v).toUpperCase();
        input.value = up.includes("DAGROBI") && up.includes("STATSOLBI")
          ? "STATSOLBI & DAGROBI"
          : (up.includes("DAGROBI") ? "DAGROBI" : "STATSOLBI");
      } else if (k === "service_type") {
        const low = String(v).toLowerCase();
        input.value = low.includes("dato") || low.includes("bi")
          ? "datos"
          : (low.includes("empres") || low.includes("consult") ? "empresarial" : "software");
      } else if (k === "contract_value") {
        const num = String(v).replace(/[^0-9.]/g, "");
        if (num) input.value = num;
      } else {
        input.value = String(v).trim();
      }
    }
  }

  $("corp-pancha-case-btn")?.addEventListener("click", () => perform(async () => {
    const fileInput = $("corp-pancha-case-file");
    const consent = $("corp-pancha-case-consent");
    const status = $("corp-pancha-case-status");
    const btn = $("corp-pancha-case-btn");
    btn.disabled = true;
    status.textContent = "Extrayendo datos con Pancha AI…";
    try {
      const data = await fillWithPanchaApi({
        targetMode: "case",
        file: fileInput?.files?.[0],
        confirmed: Boolean(consent?.checked),
      });
      applyCaseFieldsToCreateForm(data.fields || {});
      const count = Object.keys(data.fields || {}).length;
      status.textContent = `Listo: ${count} campo(s) completados desde ${data.filename}. Revisa y pulsa Crear expediente.`;
    } finally {
      btn.disabled = false;
    }
  }));

  async function refresh() {
    catalog = await (await api("/catalog")).json();
    cases = (await (await api("/cases")).json()).items;
    const select = $("corp-select");
    select.replaceChildren();
    el("option", "Seleccione expediente", select).value = "";
    for (const c of cases) {
      el("option", c.client + " · " + c.units + " · " + c.phase, select).value = c.id;
    }
    if (!selected && cases.length) selected = cases[0].id;
    select.value = selected;
    render();
  }

  function render() {
    const panel = $("corp-detail");
    panel.replaceChildren();
    const c = cases.find((x) => x.id === selected);
    if (!c) return;
    const path = "/cases/" + c.id;

    el("h3", c.client + " · Fase actual: " + c.phase, panel);
    el("p", "Terceros: " + c.third_party + " · Unidad: " + c.units + " · CRM: " + (c.crm_reference || "Sin vincular"), panel);

    const actionsRow = el("div", null, panel);
    actionsRow.className = "corp-row";

    // Inline editor for Links & Signers (replaces multi-step window.prompt)
    const linksBox = el("div", null, panel);
    linksBox.className = "hidden";
    linksBox.style.cssText = "background:#f4f7fb;border:1px solid #d4e1f0;border-radius:8px;padding:0.85rem;margin:0.5rem 0;";
    button(actionsRow, "Editar vínculos y firmantes ▾", async () => {
      linksBox.classList.toggle("hidden");
    });

    const linksForm = el("form", null, linksBox);
    linksForm.className = "corp-form";
    const linkDefs = [
      ["crm_reference", "Referencia CRM"],
      ["slack_channel", "Canal Slack Connect"],
      ["engineering_channel", "Canal interno de Ingeniería"],
      ["issuer_name", "Razón social emisora"],
      ["issuer_nit", "NIT verificado"],
      ["signer_name", "Firmante del emisor"],
      ["client_signer", "Firmante del cliente"],
      ["client_signer_role", "Cargo del firmante cliente"],
    ];
    for (const [k, labelText] of linkDefs) {
      const lbl = el("label", labelText, linksForm);
      const inp = el("input", null, lbl);
      inp.name = k;
      inp.value = c[k] || "";
    }
    const saveLinksBtn = el("button", "Guardar vínculos y firmantes", linksForm);
    saveLinksBtn.className = "btn btn-primary btn-sm";
    linksForm.onsubmit = (e) => {
      e.preventDefault();
      perform(async () => {
        const payload = Object.fromEntries(new FormData(linksForm).entries());
        await api(path + "/links", { method: "PUT", body: JSON.stringify(payload) });
        await refresh();
      });
    };

    if (c.jira_reference) {
      const jiraBadge = el("span", "Remisión Jira: " + c.jira_reference, actionsRow);
      jiraBadge.className = "badge badge-info";
    } else {
      inlineConfirmButton(actionsRow, "Remitir a Ingeniería en Jira", "Confirmar remisión Jira", async () => {
        await post(path + "/engineering");
        await refresh();
      });
    }
    button(actionsRow, "Avanzar fase →", async () => {
      await post(path + "/advance");
      await refresh();
    }, "btn btn-primary btn-sm");

    el("p", "Pendientes para avanzar de fase: " + (c.missing.join(", ") || "Ninguno (listo para avanzar)"), panel);

    // ==================== DOCUMENTOS DEL EXPEDIENTE + PANCHA AI AUTO-FILL ====================
    el("h4", "Documentos del expediente (Generar borrador Word o rellenar con Pancha AI)", panel);
    const draftForm = el("form", null, panel);
    draftForm.style.cssText = "background:#f8fafc;border:1px solid #dbe4f0;border-radius:8px;padding:0.85rem;margin-bottom:0.8rem;";

    const topDraftRow = el("div", null, draftForm);
    topDraftRow.className = "corp-row";
    const draftKind = el("select", null, topDraftRow);
    for (const [group, kinds] of Object.entries(catalog.groups || {})) {
      const optgroup = el("optgroup", null, draftKind);
      optgroup.label = group;
      for (const k of kinds) {
        el("option", k.replaceAll("_", " "), optgroup).value = k;
      }
    }
    const sprintLabel = el("label", "Sprint (0 si no aplica) ", topDraftRow);
    sprintLabel.className = "small";
    const draftSprint = el("input", null, sprintLabel);
    draftSprint.type = "number";
    draftSprint.min = 0;
    draftSprint.value = 0;
    draftSprint.style.width = "72px";

    // Pancha AI Auto-fill bar for the selected draft kind
    const panchaDraftRow = el("div", null, draftForm);
    panchaDraftRow.className = "corp-row";
    el("strong", "✨ Rellenar este borrador con Pancha AI:", panchaDraftRow).className = "small";
    const panchaDraftFile = el("input", null, panchaDraftRow);
    panchaDraftFile.type = "file";
    panchaDraftFile.accept = ".pdf,.docx,.txt,.md";
    panchaDraftFile.className = "small";
    const panchaDraftConsentLbl = el("label", null, panchaDraftRow);
    panchaDraftConsentLbl.className = "small";
    panchaDraftConsentLbl.style.cssText = "display:inline-flex;align-items:center;gap:0.3rem;";
    const panchaDraftConsent = el("input", null, panchaDraftConsentLbl);
    panchaDraftConsent.type = "checkbox";
    el("span", "Autorizo Gemini", panchaDraftConsentLbl);
    const panchaDraftStatus = el("span", "", panchaDraftRow);
    panchaDraftStatus.className = "small muted";

    const fields = el("div", null, draftForm);
    fields.className = "corp-form";
    const getDraftFieldList = () => {
      if (c.service_type === "empresarial" && (draftKind.value === "plan_sprint" || draftKind.value === "control_desarrollo")) {
        return ["Objetivo del servicio", "Actividades", "Entregables", "Seguimiento"];
      }
      return (catalog.fields && catalog.fields[draftKind.value]) || [];
    };
    const showFields = () => {
      fields.replaceChildren();
      for (const field of getDraftFieldList()) {
        const label = el("label", field, fields);
        const input = el("textarea", null, label);
        input.name = field;
        input.rows = 2;
      }
    };
    draftKind.onchange = showFields;
    showFields();

    button(panchaDraftRow, "Autocompletar campos con Pancha", async () => {
      panchaDraftStatus.textContent = "Analizando archivo con Pancha AI…";
      const res = await fillWithPanchaApi({
        targetMode: "draft",
        draftKind: draftKind.value,
        serviceType: c.service_type,
        file: panchaDraftFile.files?.[0],
        confirmed: panchaDraftConsent.checked,
      });
      let filledCount = 0;
      for (const [k, v] of Object.entries(res.fields || {})) {
        const area = fields.querySelector(`[name="${CSS.escape(k)}"]`);
        if (area && v) {
          area.value = v;
          filledCount += 1;
        }
      }
      panchaDraftStatus.textContent = `Listo: ${filledCount} campo(s) rellenados desde ${res.filename}.`;
    });

    const submitDraftRow = el("div", null, draftForm);
    submitDraftRow.className = "corp-row";
    const genBtn = el("button", "Generar borrador Word (.docx)", submitDraftRow);
    genBtn.type = "submit";
    genBtn.className = "btn btn-primary btn-sm";

    draftForm.onsubmit = (e) => {
      e.preventDefault();
      perform(async () => {
        const values = {};
        fields.querySelectorAll("textarea[name]").forEach((t) => {
          values[t.name] = t.value;
        });
        await post(path + "/drafts", { kind: draftKind.value, sprint: +draftSprint.value, values });
        await refresh();
      });
    };

    for (const d of c.documents) {
      const row = el("div", null, panel);
      row.className = "corp-row";
      el("span", d.name + " · " + d.kind + (d.sprint ? " · Sprint " + d.sprint : "") + " · " + d.status, row);
      button(row, "Descargar", async () => {
        const blob = await (await api(path + "/documents/" + d.id)).blob();
        const url = URL.createObjectURL(blob);
        const a = el("a");
        a.href = url;
        a.download = d.name;
        a.click();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
      });
      if (d.name.toLowerCase().endsWith(".docx")) {
        button(row, "PDF", async () => {
          const blob = await (await api(path + "/documents/" + d.id + "?format=pdf")).blob();
          const url = URL.createObjectURL(blob);
          const a = el("a");
          a.href = url;
          a.download = d.name.replace(/\.docx$/i, ".pdf");
          a.click();
          setTimeout(() => URL.revokeObjectURL(url), 1000);
        });
      }
      if (d.status === "borrador") {
        inlineConfirmButton(row, "Registrar revisión aprobada", "Confirmar revisión humana", async () => {
          await post(path + "/documents/" + d.id + "/approve");
          await refresh();
        });
      }
    }

    // Manual file attachment
    const form = el("form", null, panel);
    form.className = "corp-row";
    const kind = el("select", null, form);
    kind.required = true;
    for (const k of [...(catalog.document_types || []), "otro"]) {
      el("option", k, kind).value = k;
    }
    const file = el("input", null, form);
    file.type = "file";
    file.required = true;
    const uploadSprint = el("input", null, form);
    uploadSprint.type = "number";
    uploadSprint.min = 0;
    uploadSprint.value = 0;
    uploadSprint.title = "Sprint";
    uploadSprint.style.width = "72px";
    const upload = el("button", "Adjuntar revisado", form);
    upload.className = "btn btn-primary btn-sm";
    form.onsubmit = (event) => {
      event.preventDefault();
      perform(async () => {
        const data = new FormData();
        data.append("kind", kind.value);
        data.append("file", file.files[0]);
        data.append("sprint", uploadSprint.value);
        await api(path + "/documents", { method: "POST", body: data });
        await refresh();
      });
    };

    el("p", "Sprints completados: " + (c.completed_sprints.join(", ") || "Ninguno"), panel);
    button(panel, "Completar siguiente sprint", async () => {
      await post(path + "/sprints/" + (c.completed_sprints.length + 1) + "/complete");
      await refresh();
    });

    // ==================== HITOS DE FACTURACIÓN ====================
    el("h4", "Hitos de facturación (25% / 25% / 50%)", panel);
    if (!c.orders.length) el("p", "Sin órdenes registradas", panel);
    for (const o of c.orders) {
      const row = el("div", null, panel);
      row.className = "corp-row";
      el("span", "Hito " + o.milestone + ": " + o.amount + " COP · " + (o.invoice_reference || "Pendiente de facturación"), row);
      if (!o.invoice_reference) {
        const invInput = el("input", null, row);
        invInput.placeholder = "Ref. factura emitida (ej. FV-001)";
        invInput.style.width = "210px";
        button(row, "Vincular factura", async () => {
          const text = invInput.value.trim();
          if (!text) throw new Error("Escribe la referencia de la factura emitida.");
          await post(path + "/orders/" + o.milestone + "/invoice", { text });
          await refresh();
        }, "btn btn-primary btn-sm");
      }
    }
    const order = el("form", null, panel);
    order.className = "corp-row";
    const milestone = el("select", null, order);
    for (const [n, title] of [[1, "Hito 1 · 25% al 25%"], [2, "Hito 2 · 25% al 50%"], [3, "Hito 3 · 50% entrega aceptada"]]) {
      el("option", title, milestone).value = n;
    }
    const progress = el("input", null, order);
    progress.type = "number";
    progress.min = 0;
    progress.max = 100;
    progress.placeholder = "Avance %";
    progress.required = true;
    progress.style.width = "110px";
    const label = el("label", " Entrega aceptada ", order);
    const accepted = el("input", null, label);
    accepted.type = "checkbox";
    const createOrderBtn = el("button", "Crear orden", order);
    createOrderBtn.className = "btn btn-outline btn-sm";
    order.onsubmit = (e) => {
      e.preventDefault();
      perform(async () => {
        await post(path + "/orders", { milestone: +milestone.value, progress: +progress.value, accepted: accepted.checked });
        await refresh();
      });
    };

    // ==================== SOPORTE ====================
    el("h4", "Soporte técnico y confirmación comercial", panel);
    for (const t of c.tickets) {
      const row = el("div", null, panel);
      row.className = "corp-row";
      el("span", t.request + " · " + t.status + (t.resolution ? " · Resolución: " + t.resolution : ""), row);
      if (t.status === "ingenieria") {
        const resInput = el("input", null, row);
        resInput.placeholder = "Ficha de resolución técnica…";
        resInput.style.width = "240px";
        button(row, "Registrar resolución", async () => {
          const text = resInput.value.trim();
          if (!text) throw new Error("Escribe la ficha de resolución técnica.");
          await post(path + "/tickets/" + t.id + "/resolve", { text });
          await refresh();
        }, "btn btn-primary btn-sm");
      }
      if (t.status === "revision_comercial") {
        inlineConfirmButton(row, "Cerrar tras confirmación", "Confirmar cierre con cliente", async () => {
          await post(path + "/tickets/" + t.id + "/close");
          await refresh();
        });
      }
    }
    const newTicketForm = el("form", null, panel);
    newTicketForm.className = "corp-row";
    const ticketInput = el("input", null, newTicketForm);
    ticketInput.placeholder = "Nueva solicitud de soporte del cliente…";
    ticketInput.required = true;
    ticketInput.style.minWidth = "260px";
    const ticketBtn = el("button", "Registrar solicitud", newTicketForm);
    ticketBtn.className = "btn btn-outline btn-sm";
    newTicketForm.onsubmit = (e) => {
      e.preventDefault();
      perform(async () => {
        await post(path + "/tickets", { text: ticketInput.value.trim() });
        ticketInput.value = "";
        await refresh();
      });
    };

    // ==================== SLACK CONNECT & CANAL INGENIERÍA ====================
    if (c.slack_channel || c.engineering_channel) {
      el("h4", "Comunicación Slack del expediente", panel);
      const slackRow = el("div", null, panel);
      slackRow.className = "corp-row";
      const slackMsg = el("input", null, slackRow);
      slackMsg.placeholder = "Mensaje para Slack…";
      slackMsg.style.minWidth = "260px";
      if (c.slack_channel) {
        inlineConfirmButton(slackRow, "Enviar a Slack Connect (Cliente)", "Confirmar envío a cliente", async () => {
          if (!slackMsg.value.trim()) throw new Error("Escribe el mensaje antes de enviar.");
          await post(path + "/slack", { text: slackMsg.value.trim(), destination: "cliente" });
          slackMsg.value = "";
          notice.textContent = "Mensaje enviado a Slack Connect.";
        });
      }
      if (c.engineering_channel) {
        inlineConfirmButton(slackRow, "Enviar a Slack Ingeniería", "Confirmar envío interno", async () => {
          if (!slackMsg.value.trim()) throw new Error("Escribe el mensaje antes de enviar.");
          await post(path + "/slack", { text: slackMsg.value.trim(), destination: "ingenieria" });
          slackMsg.value = "";
          notice.textContent = "Mensaje enviado al canal interno de Ingeniería.";
        });
      }
    }
  }

  $("corp-select").onchange = () => {
    selected = $("corp-select").value;
    render();
  };
  $("corp-create").onsubmit = (e) => {
    e.preventDefault();
    perform(async () => {
      const data = Object.fromEntries(new FormData(e.target).entries());
      const c = await post("/cases", data);
      selected = c.id;
      e.target.reset();
      await refresh();
    });
  };
  $("corp-record").onsubmit = (e) => {
    e.preventDefault();
    perform(async () => {
      const data = Object.fromEntries(new FormData(e.target).entries());
      await post("/records", {
        kind: data.kind,
        data: {
          name: data.name,
          notes: data.notes,
          unit: data.unit,
          responsible: data.responsible,
          reference: data.reference,
        },
      });
      e.target.reset();
      await loadRecords();
    });
  };

  async function loadRecords() {
    const data = await (await api("/records")).json();
    const list = $("corp-records");
    list.replaceChildren();
    for (const r of data.items) {
      const row = el("div", null, list);
      row.className = "corp-row";
      el("span", [r.kind, r.name, r.unit, r.responsible, r.reference, r.notes, r.status].filter(Boolean).join(" · "), row);
      if (r.status === "borrador") {
        inlineConfirmButton(row, "Registrar aprobación", "Confirmar revisión", async () => {
          await post("/records/" + r.id + "/approve");
          await loadRecords();
        });
      }
    }
  }

  const refreshAll = () => perform(async () => {
    await refresh();
    await loadRecords();
  });

  document.addEventListener("corporate-refresh", refreshAll);
  document.addEventListener("corporate-prefill-case", (event) => {
    switchView("corporate");
    perform(async () => {
      await refresh();
      await loadRecords();
      applyCaseFieldsToCreateForm(event.detail || {});
      $("corp-create")?.scrollIntoView({ behavior: "smooth" });
    });
  });

  document.querySelectorAll('[data-view="corporate"]').forEach((b) => b.addEventListener("click", refreshAll));
  document.querySelectorAll("[data-open-corporate]").forEach((b) => b.addEventListener("click", () => {
    switchView("corporate");
  }));
  document.addEventListener("corporate-crm", (event) => {
    const issue = event.detail || {};
    switchView("corporate");
    perform(async () => {
      await refresh();
      await loadRecords();
      const reference = String(issue.number || issue.key || "");
      const existing = cases.find((c) => c.crm_reference === reference || (issue.html_url && c.crm_reference === issue.html_url));
      if (existing) {
        selected = existing.id;
        $("corp-select").value = selected;
        render();
      } else {
        $("corp-create").elements.crm_reference.value = reference;
        const rawTitle = String(issue.title || issue.summary || "");
        $("corp-create").elements.client.value = rawTitle.replace(/^(\[[^\]]+\]\s*)+/, "");
        $("corp-create").scrollIntoView({ behavior: "smooth" });
      }
    });
  });
})();
