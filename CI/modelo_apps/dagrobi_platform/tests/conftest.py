"""Shared pytest configuration for DagroBI unit and integration suites."""

import os

# Keep legacy platform-admin regression tests deterministic without hardcoding emails in src/.
os.environ.setdefault("PLATFORM_ADMIN_EMAILS", "statsfirmco@gmail.com")
