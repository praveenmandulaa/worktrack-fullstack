export class ApiError extends Error { constructor(public status:number,message:string){super(message)} }
export async function api<T>(path:string, token='', init:RequestInit={}):Promise<T>{
 const headers=new Headers(init.headers); if(token)headers.set('Authorization',`Bearer ${token}`); if(init.body && !headers.has('Content-Type'))headers.set('Content-Type','application/json');
 const response=await fetch('/api'+path,{...init,headers});
 if(response.status===204)return undefined as T;
 const data=await response.json().catch(()=>null);
 if(!response.ok){const d=data?.detail;throw new ApiError(response.status,typeof d==='string'?d:Array.isArray(d)?d.map(x=>`${(x.path??x.loc??[]).join('.')}: ${x.message??x.msg??'Invalid value'}`).join('; '):`Request failed (${response.status})`)}
 return data as T;
}
