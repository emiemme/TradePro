"""initial_schema

Revision ID: 001_initial_schema
Revises: 
Create Date: 2026-07-26 00:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = '001_initial_schema'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'users',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('email', sa.String(length=100), nullable=False),
        sa.Column('hashed_password', sa.String(length=255), nullable=False),
        sa.Column('role', sa.String(length=20), server_default='user'),
        sa.Column('is_active', sa.Boolean(), server_default='true'),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('email')
    )
    op.create_index('idx_users_email', 'users', ['email'])

    op.create_table(
        'sp500_recommendations',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('symbol', sa.String(length=10), nullable=False),
        sa.Column('recommendation', sa.String(length=50), nullable=False),
        sa.Column('overall_score', sa.Float(), nullable=False),
        sa.Column('confidence', sa.Float(), nullable=False),
        sa.Column('execution_date', sa.DateTime(), nullable=False),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('symbol', 'execution_date', name='uq_sp500_symbol_date')
    )
    op.create_index('idx_sp500_recommendations_symbol_date', 'sp500_recommendations', ['symbol', 'execution_date'])

    op.create_table(
        'eurostoxx50_recommendations',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('symbol', sa.String(length=10), nullable=False),
        sa.Column('recommendation', sa.String(length=50), nullable=False),
        sa.Column('overall_score', sa.Float(), nullable=False),
        sa.Column('confidence', sa.Float(), nullable=False),
        sa.Column('execution_date', sa.DateTime(), nullable=False),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('symbol', 'execution_date', name='uq_eurostoxx50_symbol_date')
    )
    op.create_index('idx_eurostoxx50_recommendations_symbol_date', 'eurostoxx50_recommendations', ['symbol', 'execution_date'])

    op.create_table(
        'swing_precision_scans',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('ticker', sa.String(length=20), nullable=False),
        sa.Column('status', sa.String(length=10), nullable=False),
        sa.Column('price', sa.Float(), nullable=False),
        sa.Column('sma50', sa.Float(), nullable=False),
        sa.Column('sma200', sa.Float(), nullable=False),
        sa.Column('rsi', sa.Float(), nullable=False),
        sa.Column('macd', sa.Float(), nullable=False),
        sa.Column('signal', sa.Float(), nullable=False),
        sa.Column('stop_loss', sa.Float(), nullable=False),
        sa.Column('scan_date', sa.Date(), nullable=False),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('ticker', 'scan_date', name='uq_swing_ticker_date')
    )
    op.create_index('idx_swing_precision_scans_date', 'swing_precision_scans', ['scan_date'])


def downgrade() -> None:
    op.drop_table('swing_precision_scans')
    op.drop_table('eurostoxx50_recommendations')
    op.drop_table('sp500_recommendations')
    op.drop_table('users')
