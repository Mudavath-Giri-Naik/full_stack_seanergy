import {useEffect,useState,useCallback} from 'react';
import {api,message} from '../lib/api';
export function useResource<T>(path:string){
 const [data,setData]=useState<T|null>(null); const [loading,setLoading]=useState(true); const [error,setError]=useState(''); const [version,setVersion]=useState(0);
 const reload=useCallback(()=>setVersion(v=>v+1),[]);
 useEffect(()=>{const controller=new AbortController();setLoading(true);setError('');setData(null);
 api<T>(path,{signal:controller.signal}).then(v=>{if(!controller.signal.aborted)setData(v)}).catch(e=>{if(!controller.signal.aborted)setError(message(e))}).finally(()=>{if(!controller.signal.aborted)setLoading(false)});
 return ()=>controller.abort();},[path,version]);
 return {data,loading,error,reload};
}
