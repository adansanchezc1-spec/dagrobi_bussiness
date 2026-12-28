"""Auditable Ordered Migration of Non-Sales Jira Issues from CRM to DAG.

Keeps commercial deals (e.g., CRM-4 '[DEAL] [STATSOLBI] Advanced Gear — Ingeniería de Software')
exclusively in project CRM (Jira Ventas), while migrating all engineering Epics and tasks
into project DAG in strict logical and sequential identifier order.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from portal.bff.adapters.jira_cloud_adapter import JiraCloudAdapter  # noqa: E402
from portal.bff.config import load_settings  # noqa: E402

BACKUP_DIR = Path(
    r"C:\Users\ADAN\.gemini\antigravity\brain\a6e13a1a-fa1b-4f6e-879d-f2259f5e5a65\scratch"
)

PHASE_EPIC_RE = re.compile(r"Advanced Gear\s*·\s*(\d+)\s*·", re.IGNORECASE)
AG_CODE_RE = re.compile(r"^AG-(\d{3})\s*·\s*(.+)$", re.IGNORECASE)


def is_sales_deal_to_keep_in_crm(issue: dict[str, Any]) -> bool:
    fields = issue.get("fields", {})
    summary = str(fields.get("summary", ""))
    labels = {str(x).lower() for x in (fields.get("labels") or [])}
    if "[deal]" in summary.lower() or "crm-lead" in labels or "github-crm" in labels:
        return True
    if "advanced gear" in summary.lower() and "ingeniería de software" in summary.lower():
        return True
    return False


def map_status_to_dag_transition_name(crm_status: str) -> str | None:
    low = crm_status.strip().lower()
    if low in {"finalizada", "listo", "done", "cerrado", "closed"}:
        return "Listo"
    if low in {"en curso", "in progress"}:
        return "En curso"
    return None  # Default initial status in DAG is "Por hacer"


def run_migration() -> None:
    cfg = load_settings(reload_llm=True)
    jira = JiraCloudAdapter(
        base_url=cfg.jira_base_url,
        user_email=cfg.jira_user_email,
        api_token=cfg.jira_api_token,
        project_key=cfg.jira_project_key,
        issue_type=cfg.jira_issue_type,
        engineering_project_key=cfg.jira_engineering_project_key,
    )

    res = jira._request(
        "GET",
        "/rest/api/3/search/jql?jql=project%20%3D%20CRM%20ORDER%20BY%20key%20ASC"
        "&maxResults=100&fields=summary,description,status,issuetype,labels,parent,priority,assignee",
    )
    all_crm = res.get("issues", [])
    print(f"Fetched {len(all_crm)} total issues from project CRM.")

    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    backup_path = BACKUP_DIR / "crm_issues_backup_before_dag_migration.json"
    backup_path.write_text(json.dumps(all_crm, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved full JSON backup to {backup_path}")

    keep_in_crm: list[dict[str, Any]] = []
    to_migrate: list[dict[str, Any]] = []
    for issue in all_crm:
        if is_sales_deal_to_keep_in_crm(issue):
            keep_in_crm.append(issue)
        else:
            to_migrate.append(issue)

    print(f"Keeping in CRM (Ventas): {[i['key'] for i in keep_in_crm]}")
    print(f"Migrating to DAG (Ingeniería): {len(to_migrate)} issues")

    # Update CRM-4 brand prefix if it still says [STATSFIRMCO]
    for deal in keep_in_crm:
        old_sum = str(deal["fields"].get("summary", ""))
        if "[STATSFIRMCO]" in old_sum:
            new_sum = old_sum.replace("[STATSFIRMCO]", "[STATSOLBI]")
            jira._request(
                "PUT",
                f"/rest/api/3/issue/{deal['key']}",
                {"fields": {"summary": new_sum}},
            )
            print(f"Updated sales deal {deal['key']} summary -> {new_sum}")

    if not to_migrate:
        print("Nothing to migrate.")
        return

    # Classify & sort into strict sequential order:
    # 1. Master Plan (non-Epic, non-AG-XXX)
    # 2. General Discovery Epics (non-Phase Epics, sorted by original key)
    # 3. Phase Epics 0..8 sorted by phase number
    # 4. AG-XXX Tasks sorted by numeric AG code, renumbered consecutively within each phase
    master_plans: list[dict[str, Any]] = []
    discovery_epics: list[dict[str, Any]] = []
    phase_epics: list[tuple[int, dict[str, Any]]] = []
    ag_tasks: list[tuple[int, dict[str, Any]]] = []
    other_tasks: list[dict[str, Any]] = []

    for it in to_migrate:
        f = it["fields"]
        summary = str(f.get("summary", "")).strip()
        itype = str((f.get("issuetype") or {}).get("name", "Tarea"))
        m_phase = PHASE_EPIC_RE.search(summary)
        m_ag = AG_CODE_RE.match(summary)

        if itype == "Epic":
            if m_phase:
                phase_epics.append((int(m_phase.group(1)), it))
            else:
                discovery_epics.append(it)
        elif m_ag:
            ag_tasks.append((int(m_ag.group(1)), it))
        elif "plan maestro" in summary.lower():
            master_plans.append(it)
        else:
            other_tasks.append(it)

    discovery_epics.sort(key=lambda x: int(x["key"].split("-")[1]))
    phase_epics.sort(key=lambda x: x[0])
    ag_tasks.sort(key=lambda x: x[0])
    other_tasks.sort(key=lambda x: int(x["key"].split("-")[1]))

    # Renumber AG-XXX sequentially within each phase (e.g. Phase 0: AG-001..AG-009 without gap at 004;
    # and Phase 8 -> Phase 7 or keep phase digit matching its parent phase, sequential 1..N within phase!)
    phase_counters: dict[int, int] = {}
    prepared_ag_tasks: list[tuple[dict[str, Any], str, list[str]]] = []
    for raw_num, it in ag_tasks:
        phase_digit = raw_num // 100
        phase_counters[phase_digit] = phase_counters.get(phase_digit, 0) + 1
        seq_in_phase = phase_counters[phase_digit]
        new_ag_code = f"AG-{phase_digit}{seq_in_phase:02d}"
        f = it["fields"]
        old_summary = str(f.get("summary", "")).strip()
        m_ag = AG_CODE_RE.match(old_summary)
        clean_title = m_ag.group(2).strip() if m_ag else old_summary
        new_summary = f"{new_ag_code} · {clean_title}"

        old_labels = [str(lbl) for lbl in (f.get("labels") or [])]
        filtered_labels = [lbl for lbl in old_labels if not re.match(r"^ag-\d{3}$", lbl, re.I)]
        filtered_labels.append(new_ag_code.lower())
        prepared_ag_tasks.append((it, new_summary, sorted(set(filtered_labels))))

    ordered_execution: list[tuple[dict[str, Any], str, list[str]]] = []
    for it in master_plans:
        f = it["fields"]
        ordered_execution.append((it, str(f.get("summary", "")).strip(), list(f.get("labels") or [])))
    for it in discovery_epics:
        f = it["fields"]
        ordered_execution.append((it, str(f.get("summary", "")).strip(), list(f.get("labels") or [])))
    for _pnum, it in phase_epics:
        f = it["fields"]
        ordered_execution.append((it, str(f.get("summary", "")).strip(), list(f.get("labels") or [])))
    ordered_execution.extend(prepared_ag_tasks)
    for it in other_tasks:
        f = it["fields"]
        ordered_execution.append((it, str(f.get("summary", "")).strip(), list(f.get("labels") or [])))

    assert len(ordered_execution) == len(to_migrate), "Mismatch in ordered migration count!"

    old_to_new_key: dict[str, str] = {}
    created_records: list[dict[str, str]] = []

    # Step 1: Create all 75 issues sequentially in DAG (Epics are created before child tasks!)
    for idx, (it, final_summary, final_labels) in enumerate(ordered_execution, start=1):
        old_key = it["key"]
        f = it["fields"]
        itype_name = str((f.get("issuetype") or {}).get("name", "Tarea"))
        if itype_name not in {"Epic", "Tarea", "Historia", "Error", "Subtask"}:
            itype_name = "Tarea"

        desc_adf = f.get("description") or jira.to_adf(final_summary)
        payload_fields: dict[str, Any] = {
            "project": {"key": "DAG"},
            "summary": final_summary[:250],
            "issuetype": {"name": itype_name},
            "description": desc_adf,
            "labels": final_labels,
        }
        priority_name = (f.get("priority") or {}).get("name")
        if priority_name:
            payload_fields["priority"] = {"name": priority_name}

        old_parent_key = (f.get("parent") or {}).get("key")
        if old_parent_key and old_parent_key in old_to_new_key:
            payload_fields["parent"] = {"key": old_to_new_key[old_parent_key]}

        created = jira._request("POST", "/rest/api/3/issue", {"fields": payload_fields})
        new_key = str(created["key"])
        old_to_new_key[old_key] = new_key

        # Transition status if needed ("En curso" or "Listo")
        orig_status = str((f.get("status") or {}).get("name", ""))
        target_trans_name = map_status_to_dag_transition_name(orig_status)
        if target_trans_name:
            transitions = jira.get_transitions(new_key)
            match = next(
                (t for t in transitions if t["name"].strip().lower() == target_trans_name.lower()),
                None,
            )
            if match:
                jira.transition_issue(new_key, match["id"])

        created_records.append(
            {
                "order": idx,
                "old_key": old_key,
                "new_key": new_key,
                "type": itype_name,
                "status": orig_status,
                "summary": final_summary,
            }
        )
        print(f"[{idx:02d}/{len(ordered_execution)}] {old_key} -> {new_key} | {final_summary}")

    mapping_path = BACKUP_DIR / "crm_to_dag_ordered_mapping.json"
    mapping_path.write_text(json.dumps(created_records, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved mapping table ({len(created_records)} issues) to {mapping_path}")

    # Step 2: Delete migrated issues from CRM (children first, then Epics) so CRM stays clean for Sales
    children_first = [
        rec for rec in created_records if rec["type"] != "Epic"
    ] + [
        rec for rec in created_records if rec["type"] == "Epic"
    ]
    deleted_count = 0
    for rec in children_first:
        jira._request("DELETE", f"/rest/api/3/issue/{rec['old_key']}")
        deleted_count += 1
    print(f"Deleted {deleted_count} migrated engineering issues from CRM. CRM now holds only Sales deals.")


if __name__ == "__main__":
    run_migration()
