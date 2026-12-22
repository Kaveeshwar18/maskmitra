"""Runs the migrations, which are the steps that create and change the tables.

Create or update the tables:   .venv/bin/alembic upgrade head
After changing models.py:      .venv/bin/alembic revision --autogenerate -m "what changed"
"""

import logging

from alembic import context

from app.core.settings import load_env_file
from app.db.engine import get_engine
from app.db.models import Base

load_env_file()
logging.basicConfig(format="%(message)s")
logging.getLogger("alembic.runtime.migration").setLevel(logging.INFO)  # says what it is doing

with get_engine().connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
