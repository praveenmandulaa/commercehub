export function errorText(data){if(typeof data==='string')return data;if(!data)return 'Request failed';return Object.entries(data).map(([k,v])=>`${k}: ${Array.isArray(v)?v.join(', '):typeof v==='object'?JSON.stringify(v):v}`).join('; ')}
export function hasSession(tokens){return Boolean(tokens?.access && tokens?.refresh)}
