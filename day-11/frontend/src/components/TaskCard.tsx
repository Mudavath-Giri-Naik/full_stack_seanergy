import {memo} from 'react';
import type {Task} from '../lib/api';
import {StatusPill} from './StatusPill';
export const TaskCard=memo(function TaskCard({task}:{task:Task}){
 return <li className="task-card"><span className="task-title">{task.title}</span><StatusPill done={task.completed}>{task.completed?'Completed':'Pending'}</StatusPill></li>;
});
