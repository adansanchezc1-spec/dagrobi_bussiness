from logging.config import fileConfig
import os

from alembic import context
from sqlalchemy import engine_from_config, pool

from src.api.db import models as identity_models  # noqa: F401
from src.api.db.session import Base
from src.bi_empresarial.adapters import models as bi_models  # noqa: F401

config = context.config
if config.config_file_name:
    fileConfig(config.config_file_name)
database_url = os.getenv("DATABASE_URL", config.get_main_option("sqlalchemy.url"))
# Alembic reads this value through ConfigParser, where percent signs start interpolation.
config.set_main_option("sqlalchemy.url", database_url.replace("%", "%%"))
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    context.configure(url=config.get_main_option("sqlalchemy.url"), target_metadata=target_metadata,
                      literal_binds=True, dialect_opts={"paramstyle": "named"}, include_schemas=True)
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = engine_from_config(config.get_section(config.config_ini_section, {}),
                                     prefix="sqlalchemy.", poolclass=pool.NullPool)
    with connectable.connect() as connection:
        connection.exec_driver_sql("CREATE SCHEMA IF NOT EXISTS identity")
        connection.exec_driver_sql("CREATE SCHEMA IF NOT EXISTS analytics")
        connection.exec_driver_sql("CREATE SCHEMA IF NOT EXISTS finance")
        connection.exec_driver_sql("CREATE SCHEMA IF NOT EXISTS bi")
        connection.commit()
        context.configure(connection=connection, target_metadata=target_metadata, include_schemas=True)
        with context.begin_transaction():
            context.run_migrations()


run_migrations_offline() if context.is_offline_mode() else run_migrations_online()
