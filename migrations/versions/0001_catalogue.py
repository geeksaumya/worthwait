"""Create catalogue, provenance and price history

Revision ID: 0001_catalogue
Create Date: 2026-12-17 12:51:06.380357

"""
from alembic import context, op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '0001_catalogue'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('administrators',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('username', sa.String(length=100), nullable=False),
        sa.Column('password_hash', sa.Text(), nullable=False),
        sa.Column('is_active', sa.Boolean(create_constraint=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("password_hash LIKE 'scrypt:%$%$%'", name='ck_admin_password_hash'),
        sa.CheckConstraint('length(trim(username)) > 0', name='ck_admin_username'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('username')
    )
    op.create_table('datasets',
        sa.Column('id', sa.Integer(), autoincrement=False, nullable=False),
        sa.Column('kind', sa.String(length=12), nullable=False),
        sa.CheckConstraint("kind IN ('synthetic', 'real')", name='ck_dataset_kind'),
        sa.CheckConstraint('id = 1', name='ck_dataset_singleton'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('kind')
    )
    op.create_table('products',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.Text(), nullable=False),
        sa.Column('category', sa.Text(), nullable=False),
        sa.Column('name_key', sa.Text(), sa.Computed('lower(name)', persisted=True), nullable=False),
        sa.Column('category_key', sa.Text(), sa.Computed('lower(category)', persisted=True), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('brand', sa.String(length=120), nullable=True),
        sa.Column('image_url', sa.Text(), nullable=True),
        sa.Column('is_active', sa.Boolean(create_constraint=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint('length(trim(category)) > 0', name='ck_product_category'),
        sa.CheckConstraint('length(trim(name)) > 0', name='ck_product_name'),
        sa.CheckConstraint('updated_at >= created_at', name='ck_product_timestamps'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_products_name_key', 'products', ['name_key'])
    op.create_index('ix_products_category_key', 'products', ['category_key'])

    op.create_table('sellers',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=180), nullable=False),
        sa.Column('website_url', sa.Text(), nullable=True),
        sa.Column('is_active', sa.Boolean(create_constraint=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint('length(trim(name)) > 0', name='ck_seller_name'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_table('sources',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('dataset_kind', sa.String(length=12), nullable=False),
        sa.Column('source_type', sa.String(length=16), nullable=False),
        sa.Column('reference', sa.Text(), nullable=True),
        sa.Column('reuse_status', sa.String(length=16), nullable=False),
        sa.CheckConstraint("(dataset_kind = 'synthetic' AND source_type = 'manual') OR (reference IS NOT NULL AND length(trim(reference)) > 0)", name='ck_source_reference'),
        sa.CheckConstraint("reuse_status IN ('pending', 'approved', 'revoked')", name='ck_source_status'),
        sa.CheckConstraint("source_type IN ('manual', 'csv', 'approved_api')", name='ck_source_type'),
        sa.ForeignKeyConstraint(['dataset_kind'], ['datasets.kind'], ondelete='RESTRICT'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_table('variants',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('product_id', sa.Integer(), nullable=False),
        sa.Column('variant_key', sa.String(length=160), nullable=False),
        sa.Column('attributes', sa.JSON(), nullable=False),
        sa.CheckConstraint('length(trim(variant_key)) > 0', name='ck_variant_key'),
        sa.ForeignKeyConstraint(['product_id'], ['products.id'], ondelete='RESTRICT'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('product_id', 'variant_key', name='uq_product_variant')
    )
    op.create_table('listings',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('variant_id', sa.Integer(), nullable=False),
        sa.Column('seller_id', sa.Integer(), nullable=False),
        sa.Column('seller_sku', sa.String(length=180), nullable=False),
        sa.Column('canonical_url', sa.Text(), nullable=True),
        sa.Column('is_active', sa.Boolean(create_constraint=True), nullable=False),
        sa.CheckConstraint('length(trim(seller_sku)) > 0', name='ck_listing_sku'),
        sa.ForeignKeyConstraint(['seller_id'], ['sellers.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['variant_id'], ['variants.id'], ondelete='RESTRICT'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('canonical_url'),
        sa.UniqueConstraint('seller_id', 'seller_sku', name='uq_listing_seller_sku')
    )
    op.create_index('ix_listings_variant_id', 'listings', ['variant_id'])

    integer_checks = []
    if op.get_context().dialect.name == 'sqlite':
        integer_checks.append(sa.CheckConstraint(
            "typeof(price_paise) = 'integer' AND typeof(mrp_paise) IN ('null', 'integer') "
            "AND typeof(shipping_paise) IN ('null', 'integer')",
            name='ck_sqlite_integer_paise',
        ))

    op.create_table('price_observations',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('listing_id', sa.Integer(), nullable=False),
        sa.Column('source_id', sa.Integer(), nullable=False),
        sa.Column('price_paise', sa.BigInteger(), nullable=False),
        sa.Column('mrp_paise', sa.BigInteger(), nullable=True),
        sa.Column('shipping_paise', sa.BigInteger(), nullable=True),
        sa.Column('currency', sa.String(length=3), nullable=False),
        sa.Column('price_basis', sa.String(length=24), nullable=False),
        sa.Column('availability', sa.String(length=16), nullable=False),
        sa.Column('observed_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('invalidated_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('invalidated_by_id', sa.Integer(), nullable=True),
        sa.Column('invalidation_reason', sa.Text(), nullable=True),
        sa.CheckConstraint("availability IN ('in_stock', 'out_of_stock', 'unknown')", name='ck_availability'),
        sa.CheckConstraint("currency = 'INR'", name='ck_observation_currency'),
        sa.CheckConstraint("price_basis IN ('excluding_shipping', 'including_shipping')", name='ck_price_basis'),
        *integer_checks,
        sa.CheckConstraint(
            '(invalidated_at IS NULL AND invalidated_by_id IS NULL AND invalidation_reason IS NULL) '
            'OR (invalidated_at IS NOT NULL AND invalidated_at >= created_at AND invalidated_by_id '
            'IS NOT NULL AND invalidation_reason IS NOT NULL AND length(trim(invalidation_reason)) > 0)',
            name='ck_observation_invalidation',
        ),
        sa.CheckConstraint('mrp_paise >= 0', name='ck_mrp_nonnegative'),
        sa.CheckConstraint('observed_at <= created_at', name='ck_observation_time'),
        sa.CheckConstraint('price_paise > 0', name='ck_price_positive'),
        sa.CheckConstraint('shipping_paise >= 0', name='ck_shipping_nonnegative'),
        sa.ForeignKeyConstraint(['invalidated_by_id'], ['administrators.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['listing_id'], ['listings.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['source_id'], ['sources.id'], ondelete='RESTRICT'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_listing_observed_at', 'price_observations', ['listing_id', 'observed_at'])
    op.create_index('ix_price_observations_source_id', 'price_observations', ['source_id'])
    op.create_index(
        'uq_current_observation', 'price_observations',
        ['listing_id', 'currency', 'price_basis', 'observed_at'],
        unique=True,
        sqlite_where=sa.text('invalidated_at IS NULL'),
        postgresql_where=sa.text('invalidated_at IS NULL'),
    )

    _protect_history()


def _protect_history():
    # Make corrections append-only even for bulk statements outside the ORM.
    measures = (
        "id", "listing_id", "source_id", "price_paise", "mrp_paise", "shipping_paise",
        "currency", "price_basis", "availability", "observed_at", "created_at",
    )
    if op.get_context().dialect.name == "sqlite":
        changed = " OR ".join(f"OLD.{key} IS NOT NEW.{key}" for key in measures)
        op.execute("""
            CREATE TRIGGER require_approved_source BEFORE INSERT ON price_observations
            WHEN NOT EXISTS (
                SELECT 1 FROM sources WHERE id = NEW.source_id AND reuse_status = 'approved'
            )
            BEGIN SELECT RAISE(ABORT, 'An approved source is required'); END
        """)
        op.execute(f"""
            CREATE TRIGGER keep_measurements BEFORE UPDATE ON price_observations
            WHEN OLD.invalidated_at IS NOT NULL OR NEW.invalidated_at IS NULL OR {changed}
            BEGIN SELECT RAISE(ABORT, 'Only a first invalidation is allowed'); END
        """)
        op.execute("""
            CREATE TRIGGER keep_history BEFORE DELETE ON price_observations
            BEGIN SELECT RAISE(ABORT, 'Historical observations cannot be deleted'); END
        """)
        return

    changed = " OR ".join(f"OLD.{key} IS DISTINCT FROM NEW.{key}" for key in measures)
    op.execute(f"""
        CREATE FUNCTION protect_price_history() RETURNS trigger
        LANGUAGE plpgsql AS $$
        BEGIN
            IF TG_OP = 'DELETE' THEN
                RAISE EXCEPTION 'Historical observations cannot be deleted' USING ERRCODE = '23514';
            ELSIF TG_OP = 'INSERT' THEN
                PERFORM 1 FROM sources
                    WHERE id = NEW.source_id AND reuse_status = 'approved' FOR SHARE;
                IF NOT FOUND THEN
                    RAISE EXCEPTION 'An approved source is required' USING ERRCODE = '23514';
                END IF;
            ELSIF OLD.invalidated_at IS NOT NULL OR NEW.invalidated_at IS NULL OR {changed} THEN
                RAISE EXCEPTION 'Only a first invalidation is allowed' USING ERRCODE = '23514';
            END IF;
            RETURN NEW;
        END;
        $$
    """)
    op.execute("""
        CREATE TRIGGER guard_price_history BEFORE INSERT OR UPDATE OR DELETE
        ON price_observations FOR EACH ROW EXECUTE FUNCTION protect_price_history()
    """)


def downgrade():
    if context.is_offline_mode():
        raise RuntimeError("A live connection is required to verify the catalogue is empty.")

    tables = (
        'price_observations', 'listings', 'variants', 'sources', 'sellers',
        'products', 'datasets', 'administrators',
    )
    connection = op.get_bind()
    if connection.dialect.name == 'postgresql':
        # Prevent a concurrent writer between the emptiness check and the drops.
        connection.exec_driver_sql('LOCK TABLE ' + ', '.join(tables) + ' IN ACCESS EXCLUSIVE MODE')
    for name in tables:
        if connection.scalar(sa.select(1).select_from(sa.table(name)).limit(1)):
            raise RuntimeError("Refusing to downgrade a populated catalogue. Restore a backup.")
    for name in tables:
        op.drop_table(name)
    if connection.dialect.name == 'postgresql':
        op.execute('DROP FUNCTION protect_price_history()')
