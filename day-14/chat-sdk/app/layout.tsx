import type {ReactNode} from 'react';
export default function Layout({children}:{children:ReactNode}){return <html lang="en"><body style={{fontFamily:'system-ui',maxWidth:760,margin:'40px auto',padding:16}}>{children}</body></html>}
