# backend/migrations/versions/005_add_event_tables.py
"""Add event tables

Revision ID: 005
Revises: 004_add_guide_booking_tables.py
Create Date: 2024-01-16 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '005'
down_revision = '005_add_guide_booking_tables'
branch_labels = None
depends_on = None

def upgrade():
    # Create events table
    op.create_table('events',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('title', sa.String(), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('location', sa.String(), nullable=False),
        sa.Column('latitude', sa.Float(), nullable=True),
        sa.Column('longitude', sa.Float(), nullable=True),
        sa.Column('start_time', sa.DateTime(), nullable=False),
        sa.Column('end_time', sa.DateTime(), nullable=False),
        sa.Column('category', sa.String(), nullable=True),
        sa.Column('organizer', sa.String(), nullable=True),
        sa.Column('contact_info', sa.String(), nullable=True),
        sa.Column('ticket_price', sa.Float(), nullable=True),
        sa.Column('max_attendees', sa.Integer(), nullable=True),
        sa.Column('current_attendees', sa.Integer(), nullable=True),
        sa.Column('is_free', sa.Boolean(), nullable=True),
        sa.Column('is_featured', sa.Boolean(), nullable=True),
        sa.Column('image_url', sa.String(), nullable=True),
        sa.Column('created_by', sa.Integer(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['created_by'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_events_id'), 'events', ['id'], unique=False)

    # Create event_attendances table
    op.create_table('event_attendances',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('event_id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('attendance_status', sa.String(), nullable=True),
        sa.Column('registration_date', sa.DateTime(), nullable=True),
        sa.Column('special_requirements', sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(['event_id'], ['events.id'], ),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_event_attendances_id'), 'event_attendances', ['id'], unique=False)

    # Create event_reviews table
    op.create_table('event_reviews',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('event_id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('rating', sa.Integer(), nullable=True),
        sa.Column('review_text', sa.Text(), nullable=True),
        sa.Column('is_verified', sa.Boolean(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['event_id'], ['events.id'], ),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_event_reviews_id'), 'event_reviews', ['id'], unique=False)

def downgrade():
    # Drop all tables in reverse order
    op.drop_index(op.f('ix_event_reviews_id'), table_name='event_reviews')
    op.drop_table('event_reviews')
    
    op.drop_index(op.f('ix_event_attendances_id'), table_name='event_attendances')
    op.drop_table('event_attendances')
    
    op.drop_index(op.f('ix_events_id'), table_name='events')
    op.drop_table('events')
