"""Initial tables

Revision ID: 0001
Revises: 
Create Date: 2024-01-01 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = '0001'
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    op.create_table(
        'property',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('name', sa.String(128), nullable=False),
        sa.Column('address', sa.String(256)),
        sa.Column('metadata', postgresql.JSONB, nullable=True),
    )
    op.create_table(
        'tenant',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('name', sa.String(128), nullable=False),
        sa.Column('contact', sa.String(128)),
    )
    op.create_table(
        'lease',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('property_id', sa.Integer, sa.ForeignKey('property.id')),
        sa.Column('unit_id', sa.Integer, nullable=True),
        sa.Column('tenant_id', sa.Integer, sa.ForeignKey('tenant.id')),
        sa.Column('start_date', sa.Date),
        sa.Column('end_date', sa.Date),
        sa.Column('rent_amount', sa.Numeric(12,2)),
        sa.Column('status', sa.String(32)),
    )
    op.create_table(
        'unit',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('property_id', sa.Integer, sa.ForeignKey('property.id')),
        sa.Column('unit_number', sa.String(32)),
        sa.Column('tenant_id', sa.Integer, sa.ForeignKey('tenant.id'), nullable=True),
        sa.Column('lease_id', sa.Integer, sa.ForeignKey('lease.id'), nullable=True),
    )
    op.create_table(
        'event',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('received_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('event_time', sa.DateTime(timezone=True)),
        sa.Column('source', sa.String(32)),
        sa.Column('vendor_event_id', sa.String(64)),
        sa.Column('type', sa.String(64)),
        sa.Column('payload', postgresql.JSONB),
        sa.Column('property_id', sa.Integer, sa.ForeignKey('property.id'), nullable=True),
        sa.Column('lease_id', sa.Integer, sa.ForeignKey('lease.id'), nullable=True),
        sa.Column('tenant_id', sa.Integer, sa.ForeignKey('tenant.id'), nullable=True),
        sa.UniqueConstraint('source', 'vendor_event_id', name='uq_event_source_vendor_event_id')
    )
    op.create_table(
        'payment',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('lease_id', sa.Integer, sa.ForeignKey('lease.id')),
        sa.Column('amount', sa.Numeric(12,2)),
        sa.Column('currency', sa.String(8)),
        sa.Column('paid_at', sa.DateTime(timezone=True)),
        sa.Column('source_event_id', sa.Integer, sa.ForeignKey('event.id')),
    )
    op.create_table(
        'aggregate',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('bucket_start', sa.DateTime(timezone=True)),
        sa.Column('bucket_interval', sa.String(16)),
        sa.Column('metric', sa.String(64)),
        sa.Column('value', sa.Numeric(16,4)),
        sa.Column('extra', postgresql.JSONB),
    )
    op.create_table(
        'alertrule',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('name', sa.String(128)),
        sa.Column('metric', sa.String(64)),
        sa.Column('operator', sa.String(8)),
        sa.Column('threshold', sa.Numeric(16,4)),
        sa.Column('window_seconds', sa.Integer),
        sa.Column('enabled', sa.Boolean, default=True),
    )
    op.create_table(
        'alert',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('rule_id', sa.Integer, sa.ForeignKey('alertrule.id')),
        sa.Column('triggered_at', sa.DateTime(timezone=True)),
        sa.Column('value', sa.Numeric(16,4)),
        sa.Column('payload', postgresql.JSONB),
        sa.Column('status', sa.String(32)),
    )
    op.create_index('ix_event_event_time', 'event', ['event_time'])
    op.create_index('ix_lease_start_date', 'lease', ['start_date'])
    op.create_index('ix_lease_end_date', 'lease', ['end_date'])

def downgrade():
    op.drop_index('ix_lease_end_date', table_name='lease')
    op.drop_index('ix_lease_start_date', table_name='lease')
    op.drop_index('ix_event_event_time', table_name='event')
    op.drop_table('alert')
    op.drop_table('alertrule')
    op.drop_table('aggregate')
    op.drop_table('payment')
    op.drop_table('event')
    op.drop_table('unit')
    op.drop_table('lease')
    op.drop_table('tenant')
    op.drop_table('property')
