"""Attribute new measurements without rebuilding the guarded price table."""

from alembic import context, op
import sqlalchemy as sa

revision = "0003_observation_recorders"
down_revision = "0002_admin_sessions"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "observation_recorders",
        sa.Column("observation_id", sa.Integer, sa.ForeignKey("price_observations.id",
                  ondelete="RESTRICT"), primary_key=True),
        sa.Column("admin_id", sa.Integer, sa.ForeignKey("administrators.id",
                  ondelete="RESTRICT"), nullable=False),
    )
    if op.get_context().dialect.name == "sqlite":
        for operation in ("UPDATE", "DELETE"):
            op.execute(f"""
                CREATE TRIGGER preserve_recorder_{operation.lower()}
                BEFORE {operation} ON observation_recorders
                BEGIN SELECT RAISE(ABORT, 'Recorder attribution is immutable'); END
            """)
    else:
        op.execute("""
            CREATE FUNCTION protect_recorder() RETURNS trigger LANGUAGE plpgsql AS $$
            BEGIN
                RAISE EXCEPTION 'Recorder attribution is immutable' USING ERRCODE = '23514';
            END;
            $$
        """)
        op.execute("""
            CREATE TRIGGER preserve_recorder BEFORE UPDATE OR DELETE ON observation_recorders
            FOR EACH ROW EXECUTE FUNCTION protect_recorder()
        """)


def downgrade():
    if context.is_offline_mode():
        raise RuntimeError("A live connection is required to check recorder attribution.")
    connection = op.get_bind()
    postgres = connection.dialect.name == "postgresql"
    if postgres:
        connection.exec_driver_sql("LOCK TABLE observation_recorders IN ACCESS EXCLUSIVE MODE")
    if connection.scalar(sa.select(1).select_from(sa.table("observation_recorders")).limit(1)):
        raise RuntimeError("Refusing to drop recorder attribution. Restore a backup.")
    op.drop_table("observation_recorders")
    if postgres:
        op.execute("DROP FUNCTION protect_recorder()")
