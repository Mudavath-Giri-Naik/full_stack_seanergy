export type Status = 'open'|'in_progress'|'resolved'|'closed';
export type Priority = 'low'|'medium'|'high';
export interface Task {id:number; title:string; completed:boolean; due_date:string|null}
export interface User {id:number; name:string; email:string; role: 'employee'|'agent'}
export interface TicketInput {title:string; description:string; priority:Priority; user_id:number}
export interface Ticket extends TicketInput {id:number; status:Status; created_at:string; due_at:string; overdue:boolean}
export interface Comment {id:number; ticket_id:number; user_id:number; body:string}
export interface Page {items:Ticket[]; total:number; offset:number; limit:number}
export const statuses:Status[]=['open','in_progress','resolved','closed'];
export const priorities:Priority[]=['low','medium','high'];
export const label=(s:string)=>s.replaceAll('_',' ').replace(/^./, c=>c.toUpperCase());
const base = import.meta.env.VITE_API_BASE_URL || '';
let token = '';
export function setToken(value:string){token=value;}
export async function api<T>(path:string, options:RequestInit={}):Promise<T>{
 const response=await fetch(`${base.replace(/\/$/,'')}${path}`,{...options,headers:{'Content-Type':'application/json',...(token?{Authorization:`Bearer ${token}`} : {}),...options.headers}});
 if(!response.ok){const body=await response.json().catch(()=>null); throw new Error(body?.detail && typeof body.detail==='string'?body.detail:`Request failed (${response.status})`)}
 return response.status===204 ? undefined as T : response.json();
}
export const message=(e:unknown)=>e instanceof Error?e.message:'Unexpected error';
