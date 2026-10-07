from app.config import settings
from app.db.session import Base
from app.db import models  # noqa: F401  (needed so Alembic sees the tables)

config.set_main_option("sqlalchemy.url", settings.database_url)
target_metadata = Base.metadata