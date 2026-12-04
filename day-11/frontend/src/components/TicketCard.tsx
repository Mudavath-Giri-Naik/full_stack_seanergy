import {label,type Ticket} from '../lib/api';
import {StatusPill} from './StatusPill';
export function TicketCard({ticket,onOpen}:{ticket:Ticket;onOpen:(id:number)=>void}){
 return <li className="ticket"><div><button className="link" onClick={()=>onOpen(ticket.id)}>#{ticket.id} {ticket.title}</button><p>{ticket.description}</p></div><StatusPill>{label(ticket.status)}</StatusPill><StatusPill>{label(ticket.priority)}</StatusPill></li>;
}
