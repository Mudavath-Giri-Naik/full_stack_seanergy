export type TaskFilter='all'|'pending'|'completed';
interface Props{filter:TaskFilter;onChange:(f:TaskFilter)=>void;shown:number;total:number}
export function TaskFilterBar({filter,onChange,shown,total}:Props){
 return <div className="filter-bar" role="group" aria-label="Task filters">
  <div><label htmlFor="task-filter">Task status</label>
  <select id="task-filter" value={filter} onChange={e=>onChange(e.target.value as TaskFilter)}><option value="all">All</option><option value="pending">Pending</option><option value="completed">Completed</option></select></div>
  <p role="status" className="filter-count">Showing {shown} of {total} tasks</p>
 </div>;
}
