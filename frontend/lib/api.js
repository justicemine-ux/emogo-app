const ROOT = (process.env.EXPO_PUBLIC_API_URL || '').replace(/\/+$/, '');
export function apiUrl(path='') { if (!ROOT.startsWith('https://')) throw Error('Missing EXPO_PUBLIC_API_URL. Build a preview APK after you set the deployed HTTPS API URL.'); return ROOT + path; }
export async function request(path, options={}) {
  const ctrl = new AbortController();
  const timer = setTimeout(()=>ctrl.abort(), 25000);
  try {
    const res = await fetch(apiUrl(path), { ...options, signal:ctrl.signal });
    const data = await res.json().catch(()=>({}));
    if(!res.ok) throw Error(data.detail || `Server HTTP ${res.status}`);
    return data;
  } catch(e) { if(e.name==='AbortError') throw Error('Network timeout. The free server may be waking up. Try again.'); throw e; }
  finally {clearTimeout(timer);}
}
export const sendJSON = (kind, payload) => request('/api/'+kind,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});
export async function sendVlog(uri,note='',participant_id='demo') {
  const form = new FormData();
  form.append('file',{uri,name:'emogo-one-second.mp4',type:'video/mp4'});
  form.append('participant_id',participant_id);
  form.append('note',note);
  return request('/api/vlogs',{method:'POST',body:form});
}
