import {memo} from 'react';import type {Task} from '../lib/api';
export const TaskCard=memo(function TaskCard({task}:{task:Task}){return <li className="task-card"><strong>{task.title}</strong><span className="pill">{task.completed?'Completed':'Pending'}</span></li>});
