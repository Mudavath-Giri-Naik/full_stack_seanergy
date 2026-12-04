"""Launch one command with private per-project local training credentials."""
import json, os, secrets, subprocess, sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
config=root/'.local-training.json'
if not config.exists():
    data={key:secrets.token_urlsafe(32) for key in ['JWT_SECRET','EMPLOYEE_PASSWORD','SECOND_EMPLOYEE_PASSWORD','AGENT_PASSWORD']}
    fd=os.open(config,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,'w') as f: json.dump(data,f,indent=2)
else: data=json.loads(config.read_text())
if len(sys.argv)<2: raise SystemExit('Usage: python scripts/local_env.py COMMAND [ARGS...]')
def dotenv():
    # Read the private, gitignored .env (e.g. GEMINI_API_KEY); values are never printed.
    path=root/'.env'; out={}
    if path.exists():
        for line in path.read_text(encoding='utf-8').splitlines():
            line=line.strip()
            if line and not line.startswith('#') and '=' in line:
                k,v=line.split('=',1); out[k.strip()]=v.strip().strip('"').strip("'")
    return out
env={**dotenv(),**os.environ,**data,'DATABASE_URL':'sqlite:///'+(root/'fs-api'/'day14_local.db').as_posix()}
raise SystemExit(subprocess.call(sys.argv[1:],env=env))
