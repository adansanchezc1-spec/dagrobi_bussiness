# Puertas de calidad y estado verificable

## Comandos

```powershell
python -m compileall -q src
python -m pytest --cov=src --cov-report=term-missing --cov-fail-under=80
docker compose --env-file .env -f infra/docker-compose.yml config
docker compose --env-file .env -f infra/docker-compose.yml up --build --wait
```

## Criterios de aceptación

- Ingestor: páginas completas, timeout, reintento, fallo visible, persistencia idempotente y ningún registro de ejemplo.
- Curaduría: deduplicación estable; normalización de alias solo cuando el catálogo está declarado; ausencia de códigos DIVIPOLA inventados.
- Auth: cuenta pending, correo de verificación, token de un solo uso/expiración, login antes y después de confirmar, JWT inválido/vencido.
- Dashboard: endpoints requieren bearer; cada uno de D1–D8 muestra trazabilidad o vacío justificado; OLAP pagina y exporta el conjunto completo.
- Cobertura ≥80%; p95 <150 ms; calidad crítica ≥98% únicamente para campos y fuente donde exista denominador verificable.
- HCI: teclado, foco visible, estados loading/ready/partial/empty/stale/error, contraste WCAG 2.2 AA y revisión de heurísticas Nielsen.

## Estado actual

Las pruebas están definidas como requisito, pero no se considera aprobado ningún umbral hasta ejecutar CI con dependencias instaladas, PostgreSQL real de prueba y evidencia almacenada.
