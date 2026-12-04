from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
app = FastAPI(title='Task CRUD practice')
class TaskIn(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    completed: bool = False
items = {}; next_id = 1
@app.get('/tasks')
def list_tasks(): return list(items.values())
@app.get('/tasks/{id}')
def get_task(id: int):
    if id not in items: raise HTTPException(404, 'Task not found')
    return items[id]
@app.post('/tasks', status_code=201)
def create_task(task: TaskIn):
    global next_id
    item = {'id': next_id, **task.model_dump()}; items[next_id] = item; next_id += 1
    return item
@app.put('/tasks/{id}')
def replace_task(id: int, task: TaskIn):
    get_task(id); items[id] = {'id': id, **task.model_dump()}; return items[id]
@app.delete('/tasks/{id}', status_code=204)
def delete_task(id: int):
    get_task(id); del items[id]
