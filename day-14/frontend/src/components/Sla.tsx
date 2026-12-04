import {useEffect} from 'react';
import {type Ticket} from '../lib/api';
import {useResource} from '../hooks/useResource';
import {Feedback} from './Feedback';
type Summary={total:number;active:number;overdue:number;completed:number};
export function SlaBadge({ticket}:{ticket:Ticket}){return <div><p>Due (UTC): <time dateTime={ticket.due_at}>{new Date(ticket.due_at).toISOString().replace('T',' ').slice(0,16)}</time></p><strong>{ticket.overdue?'Overdue':(['resolved','closed'].includes(ticket.status)?'Completed':'Within SLA')}</strong></div>}
export function SlaSummary(){const summary=useResource<Summary>('/tickets/sla-summary');useEffect(()=>{const timer=setInterval(summary.reload,30000);return ()=>clearInterval(timer)},[summary.reload]);return <section className="panel" aria-label="SLA dashboard"><h3>SLA dashboard</h3><Feedback {...summary} retry={summary.reload}/>{summary.data&&<div className="filters">{Object.entries(summary.data).map(([k,v])=><div key={k}><strong>{k[0].toUpperCase()+k.slice(1)}: </strong><span>{v}</span></div>)}</div>}</section>}
