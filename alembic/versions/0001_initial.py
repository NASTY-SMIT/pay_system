"""initial

Revision ID: 0001
Revises:
Create Date: 2026-04-09 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None

# пароли хранятся в открытом виде только здесь — для справки
# user@example.com: userpassword123
USER_PASSWORD_HASH = "$2b$12$iX5Z9BZSTiaObGnS3yqJ0O/q4zc2wEBfRpzx7xmM5Lwm9tO2v1wN6"
# admin@example.com: adminpassword123
ADMIN_PASSWORD_HASH = "$2b$12$/C5Grp//RlH3wBVs2GcMMOpJ5QQjlkhXy6YSMqfT/9MFu0RsFopRO"


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("full_name", sa.String(255), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email"),
    )

    op.create_table(
        "admins",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("full_name", sa.String(255), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email"),
    )

    op.create_table(
        "accounts",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("balance", sa.Numeric(12, 2), nullable=False, server_default="0"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "payments",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("transaction_id", sa.UUID(), nullable=False),
        sa.Column("account_id", sa.Integer(), nullable=True),
        sa.Column("user_id", sa.Integer(), nullable=True),
        sa.Column("amount", sa.Numeric(12, 2), nullable=False),
        sa.ForeignKeyConstraint(["account_id"], ["accounts.id"]),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("transaction_id"),
    )

    op.execute(
        f"""
        INSERT INTO users (email, password_hash, full_name)
        VALUES ('user@example.com', '{USER_PASSWORD_HASH}', 'Test User')
        """
    )

    op.execute(
        """
        INSERT INTO accounts (user_id, balance)
        VALUES (1, 0)
        """
    )

    op.execute(
        f"""
        INSERT INTO admins (email, password_hash, full_name)
        VALUES ('admin@example.com', '{ADMIN_PASSWORD_HASH}', 'Test Admin')
        """
    )


def downgrade() -> None:
    op.drop_table("payments")
    op.drop_table("accounts")
    op.drop_table("admins")
    op.drop_table("users")
