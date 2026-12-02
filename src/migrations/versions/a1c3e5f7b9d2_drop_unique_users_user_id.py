"""Drop unique constraint on users.user_id

One portal account can have several channel rows (Telegram + WhatsApp), so
user_id must not be unique. telegram_id stays the unique channel identity.

Revision ID: a1c3e5f7b9d2
Revises: 64322d78c780
Create Date: 2026-12-01 22:00:00.000000

"""
from typing import Sequence, Union

from alembic import op


revision: str = 'a1c3e5f7b9d2'
down_revision: Union[str, Sequence[str], None] = '64322d78c780'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("ALTER TABLE users DROP CONSTRAINT IF EXISTS users_user_id_key")
    op.execute("CREATE INDEX IF NOT EXISTS ix_users_user_id ON users (user_id)")
    # At most one non-WhatsApp row per portal account (WhatsApp rows are unique by telegram_id).
    # If this fails, duplicates already exist. Find them with:
    #   SELECT user_id, count(*) FROM users
    #   WHERE telegram_id IS NULL OR telegram_id NOT LIKE 'wa:%'
    #   GROUP BY user_id HAVING count(*) > 1;
    op.execute(
        "CREATE UNIQUE INDEX IF NOT EXISTS uq_users_user_id_non_whatsapp ON users (user_id) "
        "WHERE telegram_id IS NULL OR telegram_id NOT LIKE 'wa:%'"
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS uq_users_user_id_non_whatsapp")
    op.execute("DROP INDEX IF EXISTS ix_users_user_id")
    # Re-adding UNIQUE could fail if multi-channel rows exist, so it is not restored.
