import {useState} from 'react';
import {api,message} from '../lib/api';
type Hit={id:number;title:string;description:string;score:number};
export function SimilarTickets({query,exclude}:{query:string;exclude?:number}){
 const [items,setItems]=useState<Hit[]|null>(null),[error,setError]=useState(''),[busy,setBusy]=useState(false);
 async function find(){setBusy(true);setError('');setItems(null);try{const r=await api<{items:Hit[]}>('/knowledge/similar',{method:'POST',body:JSON.stringify({query,exclude_ticket_id:exclude})});setItems(r.items)}catch(e){setError(message(e))}finally{setBusy(false)}}
 return <section className="panel"><h3>Similar resolved tickets</h3><button type="button" disabled={busy||!query.trim()} onClick={find}>{busy?'Searching…':'Find similar tickets'}</button>{error&&<p role="alert">{error}</p>}{items&&<ul>{items.map(x=><li key={x.id}><strong>#{x.id} {x.title}</strong><p>{x.description}</p><p>Cosine similarity: {x.score.toFixed(3)}</p></li>)}</ul>}{items?.length===0&&<p>No resolved tickets found.</p>}</section>
}
