import React from 'react';import {createRoot} from 'react-dom/client';
function Exercise(){const [result,setResult]=React.useState('');const [broken,setBroken]=React.useState(true);
function calculate(){const hours={high:24,medium:48,low:72};const priority='high';const key=broken?priority.toUpperCase():priority.toLowerCase();setResult(String(hours[key as keyof typeof hours]));}
async function network(){try{const r=await fetch('http://localhost:8017/debug/'+(broken?'missing':'priority/high'));setResult('HTTP '+r.status+' '+await r.text())}catch(e){setResult(String(e))}}
return <main><h1>Day 17 breakpoint exercise</h1><label><input type="checkbox" checked={broken} onChange={e=>setBroken(e.target.checked)}/>Enable isolated defect</label><button onClick={calculate}>Calculate SLA</button><button onClick={network}>Network request</button><pre>{result}</pre></main>}
createRoot(document.getElementById('root')!).render(<Exercise/>);
