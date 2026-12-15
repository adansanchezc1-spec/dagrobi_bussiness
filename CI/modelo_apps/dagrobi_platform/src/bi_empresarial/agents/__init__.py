"""Agentes declarativos de onboarding y personalización del tablero (sin código ejecutable)."""

from src.bi_empresarial.agents.customization import (
    DashboardCustomizationAgent,
    DashboardPatchProposal,
    PatchProposalError,
    apply_approved_patch,
)

__all__ = [
    "DashboardCustomizationAgent",
    "DashboardPatchProposal",
    "PatchProposalError",
    "apply_approved_patch",
]
