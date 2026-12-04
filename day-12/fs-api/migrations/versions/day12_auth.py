"""Add password hash, role and task ownership."""
from alembic import op
import sqlalchemy as sa
revision='day12_auth'
down_revision='2138310bb26b'
branch_labels=None
depends_on=None

def upgrade():
    with op.batch_alter_table('users') as batch:
        batch.add_column(sa.Column('password_hash',sa.String(255),nullable=True))
        batch.add_column(sa.Column('role',sa.String(20),nullable=False,server_default='employee'))
    with op.batch_alter_table('tasks') as batch:
        batch.add_column(sa.Column('owner_id',sa.Integer(),nullable=True))
        batch.create_foreign_key('fk_tasks_owner','users',['owner_id'],['id'])

def downgrade():
    with op.batch_alter_table('tasks') as batch:
        batch.drop_constraint('fk_tasks_owner',type_='foreignkey'); batch.drop_column('owner_id')
    with op.batch_alter_table('users') as batch:
        batch.drop_column('password_hash'); batch.drop_column('role')
