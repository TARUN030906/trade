"""chart_workspace

Revision ID: 77b50e299e74
Revises: 77b50e299e73
Create Date: 2026-07-19 14:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '77b50e299e74'
down_revision = '77b50e299e73'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 1. Create workspace_layouts table
    op.create_table(
        'workspace_layouts',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('user_id', sa.UUID(), nullable=False),
        sa.Column('workspace_id', sa.UUID(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False, server_default='Default Layout'),
        sa.Column('layout_type', sa.String(length=30), nullable=False, server_default='single'),
        sa.Column('panes_config', sa.dialects.postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column('preferences', sa.dialects.postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['workspace_id'], ['workspaces.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )

    # 2. Create chart_drawings table
    op.create_table(
        'chart_drawings',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('workspace_layout_id', sa.UUID(), nullable=False),
        sa.Column('symbol', sa.String(length=50), nullable=False),
        sa.Column('exchange', sa.String(length=20), nullable=False),
        sa.Column('drawing_type', sa.String(length=30), nullable=False),
        sa.Column('element_data', sa.dialects.postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
        sa.ForeignKeyConstraint(['workspace_layout_id'], ['workspace_layouts.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_chart_drawings_symbol', 'chart_drawings', ['symbol'])

    # 3. Create chart_annotations table
    op.create_table(
        'chart_annotations',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('workspace_layout_id', sa.UUID(), nullable=False),
        sa.Column('symbol', sa.String(length=50), nullable=False),
        sa.Column('exchange', sa.String(length=20), nullable=False),
        sa.Column('text', sa.Text(), nullable=False),
        sa.Column('position', sa.dialects.postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
        sa.ForeignKeyConstraint(['workspace_layout_id'], ['workspace_layouts.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_chart_annotations_symbol', 'chart_annotations', ['symbol'])


def downgrade() -> None:
    op.drop_table('chart_annotations')
    op.drop_table('chart_drawings')
    op.drop_table('workspace_layouts')
