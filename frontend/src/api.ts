import {errorText} from './session.mjs';
type Tokens={access:string;refresh:string};
let tokens:Tokens|null=null;let refreshing:Promise<void>|null=null;let generation=0;
export function setTokens(t:Tokens|null){generation++;tokens=t;window.dispatchEvent(new Event('session'));}
export function signedIn(){return !!tokens;}
export function refreshToken(){return tokens?.refresh;}
async function request(path:string,method:string,body:unknown,access?:string){return fetch(path.startsWith('/api/')?path:'/api/auth/'+path,{method,headers:{'Content-Type':'application/json',...(access?{Authorization:`Bearer ${access}`}:{})},body:body===undefined?undefined:JSON.stringify(body)});}
async function decode(r:Response){if(r.status===204)return null;const d=await r.json().catch(()=>null);if(!r.ok)throw new Error(errorText(d)||`HTTP ${r.status}`);return d;}
export async function api(path:string,method='GET',body?:unknown,auth=true):Promise<any>{let r=await request(path,method,body,auth?tokens?.access:undefined);if(r.status===401&&auth&&tokens){if(!refreshing){const g=generation;const refresh=tokens.refresh;refreshing=(async()=>{try{const t=await decode(await request('refresh/','POST',{refresh}));if(g===generation)tokens=t;}catch(e){if(g===generation)setTokens(null);throw e;}finally{refreshing=null;}})();}await refreshing;if(!tokens)throw new Error('Session expired');r=await request(path,method,body,tokens.access);}return decode(r);}

export async function logout(){await api("profile/");if(tokens)await api("logout/","POST",{refresh:tokens.refresh});}
