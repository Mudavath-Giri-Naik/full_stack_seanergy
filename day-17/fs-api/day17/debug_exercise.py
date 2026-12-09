from fastapi import FastAPI,HTTPException
app=FastAPI(title='Isolated breakpoint exercise')
@app.get('/debug/priority/{priority}')
def priority(priority:str,broken:bool=False):
    hours={'high':24,'medium':48,'low':72}
    key=priority.upper() if broken else priority.lower() # conditional breakpoint here: broken and priority == 'high'
    if key not in hours:raise HTTPException(500,'Unknown priority key')
    return {'hours':hours[key]}

from fastapi.middleware.cors import CORSMiddleware
app.add_middleware(CORSMiddleware,allow_origins=['http://localhost:5173','http://127.0.0.1:5173'],allow_methods=['GET'],allow_headers=['*'])
