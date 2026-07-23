"""market_data

Revision ID: 77b50e299e73
Revises: 77b50e299e72
Create Date: 2026-07-19 13:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '77b50e299e73'
down_revision = '77b50e299e72'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 1. Create instruments table
    op.create_table(
        'instruments',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('symbol', sa.String(length=50), nullable=False),
        sa.Column('exchange', sa.String(length=20), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=True),
        sa.Column('instrument_type', sa.String(length=20), nullable=False),
        sa.Column('expiry', sa.DateTime(timezone=True), nullable=True),
        sa.Column('strike_price', sa.Float(), nullable=True),
        sa.Column('option_type', sa.String(length=5), nullable=True),
        sa.Column('tick_size', sa.Float(), nullable=False, server_default='0.05'),
        sa.Column('lot_size', sa.Integer(), nullable=False, server_default='1'),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('metadata_fields', sa.dialects.postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_instruments_symbol', 'instruments', ['symbol'])
    op.create_index('idx_instruments_exchange', 'instruments', ['exchange'])
    op.create_index('uq_instrument_symbol_exchange', 'instruments', ['symbol', 'exchange'], unique=True)

    # 2. Create ticks table
    op.create_table(
        'ticks',
        sa.Column('timestamp', sa.DateTime(timezone=True), nullable=False),
        sa.Column('instrument_id', sa.UUID(), nullable=False),
        sa.Column('last_price', sa.Float(), nullable=False),
        sa.Column('volume', sa.BigInteger(), nullable=False, server_default='0'),
        sa.Column('bid_price', sa.Float(), nullable=True),
        sa.Column('bid_qty', sa.Integer(), nullable=True),
        sa.Column('ask_price', sa.Float(), nullable=True),
        sa.Column('ask_qty', sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(['instrument_id'], ['instruments.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('timestamp', 'instrument_id')
    )
    op.create_index('idx_ticks_instrument_time', 'ticks', ['instrument_id', 'timestamp'], postgresql_using='btree')

    # Convert ticks to timescale hypertable if extension loaded
    op.execute("CREATE EXTENSION IF NOT EXISTS timescaledb CASCADE;")
    op.execute("SELECT create_hypertable('ticks', 'timestamp', if_not_exists => TRUE);")

    # 3. Create candles table
    op.create_table(
        'candles',
        sa.Column('timestamp', sa.DateTime(timezone=True), nullable=False),
        sa.Column('instrument_id', sa.UUID(), nullable=False),
        sa.Column('timeframe', sa.String(length=10), nullable=False),
        sa.Column('open', sa.Float(), nullable=False),
        sa.Column('high', sa.Float(), nullable=False),
        sa.Column('low', sa.Float(), nullable=False),
        sa.Column('close', sa.Float(), nullable=False),
        sa.Column('volume', sa.BigInteger(), nullable=False, server_default='0'),
        sa.ForeignKeyConstraint(['instrument_id'], ['instruments.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('timestamp', 'instrument_id', 'timeframe')
    )
    op.create_index('idx_candles_instrument_frame_time', 'candles', ['instrument_id', 'timeframe', 'timestamp'], postgresql_using='btree')

    # Convert candles to timescale hypertable
    op.execute("SELECT create_hypertable('candles', 'timestamp', if_not_exists => TRUE);")


def downgrade() -> None:
    # Downgrade hypertable is not strictly necessary through Alembic but we drop tables directly
    op.drop_table('candles')
    op.drop_table('ticks')
    op.drop_table('instruments')
