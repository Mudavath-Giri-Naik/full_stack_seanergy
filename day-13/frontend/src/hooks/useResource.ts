import {useEffect,useRef,useState,useCallback} from 'react';
import {api,message} from '../lib/api';
// Fetches `path`; reload() refetches in the background and keeps the previous data visible
// (no blank flicker on the 30 s SLA refresh). Data is cleared only when the path changes.
export function useResource<T>(path:string){
 const [data,setData]=useState<T|null>(null); const [loading,setLoading]=useState(true); const [error,setError]=useState(''); const [version,setVersion]=useState(0);
 const lastPath=useRef(path); const hasData=useRef(false);
 const reload=useCallback(()=>setVersion(v=>v+1),[]);
 useEffect(()=>{const controller=new AbortController();const pathChanged=lastPath.current!==path;lastPath.current=path;
 if(pathChanged){hasData.current=false;setData(null)}
 setLoading(!hasData.current);setError('');
 api<T>(path,{signal:controller.signal}).then(v=>{if(!controller.signal.aborted){hasData.current=true;setData(v)}}).catch(e=>{if(!controller.signal.aborted)setError(message(e))}).finally(()=>{if(!controller.signal.aborted)setLoading(false)});
 return ()=>controller.abort();},[path,version]);
 return {data,loading,error,reload};
}
