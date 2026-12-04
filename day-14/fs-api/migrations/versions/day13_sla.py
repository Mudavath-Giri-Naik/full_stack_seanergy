"""Track SLA start in UTC; legacy rows begin at migration time."""
from alembic import op
import sqlalchemy as sa
from day13.sla import utcnow
revision='day13_sla'
down_revision='day12_auth'
branch_labels=None
depends_on=None
def upgrade():
    op.add_column('tickets',sa.Column('created_at',sa.DateTime(),nullable=True))
    tickets=sa.table('tickets',sa.column('created_at',sa.DateTime()))
    op.execute(tickets.update().where(tickets.c.created_at.is_(None)).values(created_at=utcnow()))
    with op.batch_alter_table('tickets') as batch:
        batch.alter_column('created_at',existing_type=sa.DateTime(),nullable=False)
def downgrade():
    with op.batch_alter_table('tickets') as batch: batch.drop_column('created_at')
