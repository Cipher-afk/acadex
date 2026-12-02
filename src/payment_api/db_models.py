from sqlmodel import (
    SQLModel,
    Field,
    Column,
    String,
    BOOLEAN,
    text,
    DateTime,
    Relationship,
)
from sqlalchemy import Index
from datetime import date
import sqlalchemy.dialects.postgresql as pg
from typing import Optional, List
from uuid import uuid4


class User(SQLModel, table=True):
    __tablename__ = "users"
    __table_args__ = (
        # A portal account has at most ONE non-WhatsApp (Telegram / unlinked) row, plus any
        # number of WhatsApp rows ("wa:<phone>", each already unique via telegram_id).
        Index(
            "uq_users_user_id_non_whatsapp",
            "user_id",
            unique=True,
            postgresql_where=text("telegram_id IS NULL OR telegram_id NOT LIKE 'wa:%'"),
        ),
    )
    # Stored as text: migration 64322d78c780 converts this column to VARCHAR, and a
    # str value binds correctly against either a VARCHAR or a UUID column.
    user_uid: str = Field(
        default_factory=lambda: str(uuid4()),
        sa_column=Column(pg.VARCHAR, nullable=False, primary_key=True),
    )
    telegram_id: str|None = Field(
        sa_column=Column(pg.VARCHAR, nullable=True, unique=True, server_default=None)
    )
    # Not globally unique: one portal account can have a Telegram row AND WhatsApp rows
    # (subscriptions are synced across them). See uq_users_user_id_non_whatsapp above.
    user_id: str = Field(sa_column=Column(pg.VARCHAR, index=True, nullable=False))
    university: str = Field(
        sa_column=Column(pg.VARCHAR, server_default=None, nullable=True)
    )
    password: str = Field(
        sa_column=Column(pg.VARCHAR, nullable=True, server_default=None)
    )
    is_paid: bool = Field(sa_column=Column(pg.BOOLEAN, server_default=text("False")))
    level: int
    referrer: Optional[str] = Field(foreign_key="marketer.username", nullable=True)
    expiry: Optional[date] = Field(
        sa_column=Column(pg.DATE, nullable=True, server_default=None)
    )
    marketer: "Marketer" = Relationship(
        back_populates="users", sa_relationship_kwargs={"lazy": "selectin"}
    )


class Marketer(SQLModel, table=True):
    __tablename__ = "marketer"
    telegram_id: str = Field(
        sa_column=Column(pg.VARCHAR, nullable=False, primary_key=True)
    )
    username: str = Field(sa_column=Column(pg.VARCHAR, nullable=False, unique=True))
    password: str
    university: str = Field(sa_column=Column(pg.VARCHAR, server_default="FUO"))
    amount_paid: int = Field(default=0)
    subscribed: bool = Field(default=False)
    barred: bool = Field(sa_column=Column(pg.BOOLEAN, server_default=text("False")))
    users: List[User] = Relationship(
        back_populates="marketer", sa_relationship_kwargs={"lazy": "selectin"}
    )
