from logging.config import fileConfig
from sqlalchemy import engine_from_config, pool
from alembic import context
import sys
import os

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

# Import all models to ensure they're registered
from models import Base
from models.user import User
from models.poi import POI
from models.gem import Gem
from models.gem_post import GemPost
from models.itinerary import Itinerary
from models.itinerary_item import ItineraryItem
from models.guide import Guide
from models.booking import Booking
from models.message import Message
from models.sos import SOSAlert
from models.post import Post
from models.comment import Comment
from models.like import Like
from models.follow import Follow
from models.badge import Badge
from models.user_badge import UserBadge
from models.leaderboard import Leaderboard
from models.event import Event
from models.notification import Notification
from models.payment import Payment
from models.review import Review
from models.post_comment import PostComment

# Alembic Config object
config = context.config

# Interpret the config file for Python logging
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Set target metadata
target_metadata = Base.metadata

def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()

def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
