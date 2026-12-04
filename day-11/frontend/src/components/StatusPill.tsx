import type {ReactNode} from 'react';
export function StatusPill({children,done=false}:{children:ReactNode;done?:boolean}){
 return <span className={done?'pill pill-done':'pill'}>{done&&<span aria-hidden="true">{'\u2713 '}</span>}{children}</span>;
}
