"""Keep one revocable session per administrator."""

from alembic import op
import sqlalchemy as sa

revision = "0002_admin_sessions"
down_revision = "0001_catalogue"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "admin_sessions",
        sa.Column("admin_id", sa.Integer, sa.ForeignKey("administrators.id", ondelete="CASCADE"),
                  primary_key=True),
        sa.Column("token_digest", sa.String(64), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
    )


def downgrade():
    # Session state is disposable. Rolling back revokes all administrator sessions.
    op.drop_table("admin_sessions")
