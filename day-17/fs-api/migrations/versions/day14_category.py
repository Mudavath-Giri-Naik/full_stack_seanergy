from alembic import op
import sqlalchemy as sa
revision='day14_category'
down_revision='day13_sla'
branch_labels=None
depends_on=None
def upgrade(): op.add_column('tickets',sa.Column('category',sa.String(20),nullable=False,server_default='other'))
def downgrade():
    with op.batch_alter_table('tickets') as batch: batch.drop_column('category')
