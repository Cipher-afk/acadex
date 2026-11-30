"""Added some columns that help the user

Revision ID: 0f2c7b6b89ec
Revises: b5f7dfeae4a1
Create Date: 2026-11-30 22:03:12.322664

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import sqlmodel
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '0f2c7b6b89ec'
down_revision: Union[str, Sequence[str], None] = 'b5f7dfeae4a1'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    """Upgrade schema."""
    # new UUID column: add nullable, backfill, then lock it down
    op.add_column('users', sa.Column('user_uid', postgresql.UUID(as_uuid=True), nullable=True))
    op.execute("UPDATE users SET user_uid = gen_random_uuid()")
    op.alter_column('users', 'user_uid', nullable=False)
    op.alter_column('users', 'user_uid', server_default=sa.text('gen_random_uuid()'))

    # plain new columns
    op.add_column('users', sa.Column('university', sa.VARCHAR(), nullable=True))
    op.add_column('users', sa.Column('password', sa.VARCHAR(), nullable=True))

    # swap the primary key
    op.drop_constraint('users_pkey', 'users', type_='primary')
    op.create_primary_key('users_pkey', 'users', ['user_uid'])

    # the old key column is now free to be nullable
    op.alter_column('users', 'telegram_id', existing_type=sa.VARCHAR(), nullable=True)

    # keep these unique
    op.create_unique_constraint('users_user_id_key', 'users', ['user_id'])
    op.create_unique_constraint('users_telegram_id_key', 'users', ['telegram_id'])


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint('users_telegram_id_key', 'users', type_='unique')
    op.drop_constraint('users_user_id_key', 'users', type_='unique')

    op.drop_constraint('users_pkey', 'users', type_='primary')
    op.alter_column('users', 'telegram_id', existing_type=sa.VARCHAR(), nullable=False)
    op.create_primary_key('users_pkey', 'users', ['telegram_id'])

    op.drop_column('users', 'password')
    op.drop_column('users', 'university')
    op.drop_column('users', 'user_uid')
