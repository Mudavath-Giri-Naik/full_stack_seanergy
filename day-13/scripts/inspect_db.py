"""Print schema and SLA-relevant rows of a SQLite DB without credentials or hashes."""
import sqlite3, sys
con = sqlite3.connect(sys.argv[1])
q = lambda s: con.execute(s).fetchall()
print('alembic_version:', q('select version_num from alembic_version'))
print('tickets columns:', ', '.join(f"{r[1]} {r[2]}{' NOT NULL' if r[3] else ''}" for r in q('pragma table_info(tickets)')))
print('ticket count:', q('select count(*) from tickets')[0][0], '| comment count:', q('select count(*) from comments')[0][0])
cols = [r[1] for r in q('pragma table_info(tickets)')]
sel = 'id, priority, status' + (', created_at' if 'created_at' in cols else '')
for r in q(f'select {sel} from tickets order by id'): print('  ticket', r)
print('comments per ticket:', q('select ticket_id, count(*) from comments group by ticket_id'))
print('foreign_key_check:', q('pragma foreign_key_check'))
