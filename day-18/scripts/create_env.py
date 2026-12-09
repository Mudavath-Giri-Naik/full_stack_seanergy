from pathlib import Path
import secrets,os
p=Path(__file__).resolve().parents[1]/'.env'
keys=['POSTGRES_PASSWORD','JWT_SECRET','EMPLOYEE_PASSWORD','SECOND_EMPLOYEE_PASSWORD','AGENT_PASSWORD']
if p.exists():raise SystemExit('.env exists; not overwriting')
fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
with os.fdopen(fd,'w') as f:
    for k in keys:f.write(k+'='+secrets.token_hex(32)+'\n')
    f.write('LLM_PROVIDER=disabled\nLLM_APPROVED=0\nEMBEDDING_MODE=fixture\n')
print('Created private .env; values not printed.')
