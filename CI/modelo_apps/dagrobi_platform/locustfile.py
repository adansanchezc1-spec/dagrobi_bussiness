"""Pruebas de carga Locust para DagroBI API adaptable multi-tenant."""

from __future__ import annotations

import os

from locust import HttpUser, between, task


class DagroBiUser(HttpUser):
    """Simula usuarios consultando salud, KPIs determinísticos y DashboardSpec."""

    wait_time = between(1.0, 3.0)

    def on_start(self) -> None:
        token = os.getenv("LOCUST_BEARER_TOKEN", "").strip()
        self.headers = {"Authorization": f"Bearer {token}"} if token else {}

    @task(3)
    def health_live(self) -> None:
        self.client.get("/api/v1/health/live", name="health_live")

    @task(2)
    def fetch_kpis(self) -> None:
        if not self.headers:
            return
        self.client.get("/api/v1/bi/kpis?period=acumulado", headers=self.headers, name="bi_kpis")

    @task(2)
    def fetch_dashboard_spec(self) -> None:
        if not self.headers:
            return
        self.client.get(
            "/api/v1/bi/dashboard/spec?period=acumulado&perfil=gerencia",
            headers=self.headers,
            name="bi_dashboard_spec",
        )

    @task(1)
    def fetch_hr_kpis(self) -> None:
        if not self.headers:
            return
        self.client.get(
            "/api/v1/bi/hr/kpis?period=acumulado", headers=self.headers, name="bi_hr_kpis"
        )
