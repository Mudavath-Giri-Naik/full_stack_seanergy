"""Live localhost check of triage/summarize contract and role boundaries. Run via scripts/local_env.py; never prints tokens or passwords."""
import os,json,urllib.request,urllib.parse,urllib.error
B=os.getenv('API_URL','http://127.0.0.1:8000')
def req(path,data=None,tok=None,form=False):
    h={}; body=None
    if tok: h['Authorization']='Bearer '+tok
    if data is not None:
        if form: body=urllib.parse.urlencode(data).encode(); h['Content-Type']='application/x-www-form-urlencoded'
        else: body=json.dumps(data).encode(); h['Content-Type']='application/json'
    try:
        r=urllib.request.urlopen(urllib.request.Request(B+path,body,h)); return r.status,json.loads(r.read() or b'null')
    except urllib.error.HTTPError as e: return e.code,None
tok=lambda u,p: req('/token',{'username':u,'password':os.environ[p]},form=True)[1]['access_token']
agent=tok('agent@example.test','AGENT_PASSWORD'); emp=tok('anita@example.test','EMPLOYEE_PASSWORD')
print('POST /ai/triage no token ->',req('/ai/triage',{'title':'VPN','description':'x'})[0])
print('POST /ai/triage employee ->',req('/ai/triage',{'title':'VPN','description':'x'},emp)[0])
s,b=req('/ai/triage',{'title':'VPN','description':'Call +91 98765 43210'},agent)
print('POST /ai/triage agent ->',s); print(' keys:',sorted(b)); print(' mode:',b['mode'],'| suggestion:',b['suggestion'],'| message:',b['message'])
print(' metrics keys:',sorted(b['metrics'])); print(' provider/attempts/valid/tokens:',b['metrics']['provider'],b['metrics']['attempts'],b['metrics']['valid'],b['metrics']['input_tokens'],b['metrics']['output_tokens'])
print('POST /summarize employee ->',req('/summarize',{'text':'x'},emp)[0])
print('POST /summarize agent (provider disabled) ->',req('/summarize',{'text':'x'},agent)[0])
print('(bearer tokens and passwords intentionally not printed)')
