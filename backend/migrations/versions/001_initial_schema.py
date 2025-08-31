"""
Initial schema migration

Revision ID: 001_initial_schema
Revises: 
Create Date: 2024-01-15 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from geoalchemy2 import Geometry

# revision identifiers
revision = '001_initial_schema'
down_revision = None
branch_labels = None
depends_on = None

def upgrade() -> None:
    # Create POIs table
    op.create_table('pois',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('category', sa.String(length=100), nullable=True),
        sa.Column('lat', sa.Float(), nullable=False),
        sa.Column('lng', sa.Float(), nullable=False),
        sa.Column('address', sa.Text(), nullable=True),
        sa.Column('opening_hours', sa.String(length=255), nullable=True),
        sa.Column('entry_fee', sa.String(length=100), nullable=True),
        sa.Column('contact_info', sa.String(length=255), nullable=True),
        sa.Column('website', sa.String(length=255), nullable=True),
        sa.Column('image_url', sa.String(length=500), nullable=True),
        sa.Column('location', Geometry(geometry_type='POINT', srid=4326), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create indexes
    op.create_index('idx_pois_category', 'pois', ['category'])
    op.create_index('idx_pois_name', 'pois', ['name'])
    op.create_index('idx_pois_location', 'pois', ['location'], postgresql_using='gist')

def downgrade() -> None:
    # Drop indexes
    op.drop_index('idx_pois_location', table_name='pois')
    op.drop_index('idx_pois_name', table_name='pois')
    op.drop_index('idx_pois_category', table_name='pois')
    
    # Drop table
    op.drop_table('pois')
