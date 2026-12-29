"""Picture Showcasing Tool: the page. Normally started by watch.py; alone, start it in the folder where feed.py runs (port 8767). It only reads live/."""
import http.server,os,re,time
PORT=8767; seen=0   # seen: when a page last asked for the numbers
PAGE='''<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width"><title>Picture Showcasing Tool</title><style>
body{margin:0;padding:20px;background:#15171c;color:#f3efe6;font:16px system-ui}main{max-width:760px;margin:auto}header{display:flex;align-items:center;gap:12px;margin-bottom:20px}h1{font-size:22px;color:#f0b13c;margin:0;flex:1}
button{font:inherit;color:#f3efe6;background:#2b2e36;border:0;border-radius:8px;padding:9px 14px;cursor:pointer}button:hover{background:#3a3e49}button:focus-visible{outline:2px solid #f0b13c;outline-offset:2px}#add{background:#f0b13c;color:#15171c;font-weight:600}
#menu{background:#1f2229;border-radius:10px;padding:14px;margin-bottom:24px}#menu p{margin:0 0 10px}.r{display:flex;align-items:center;gap:12px;padding:7px 0}.r span{flex:1}.r small{color:#a9a698}
section{margin-bottom:30px}.t{display:flex;align-items:center;gap:10px}h2{font-size:17px;margin:0;font-weight:600;flex:1}h2 small{color:#a9a698;font-weight:500}.n{font-size:44px;font-weight:700;font-variant-numeric:tabular-nums}.n small{font-size:20px;color:#a9a698;font-weight:500}.m{font-size:20px;font-weight:600;color:#f3efe6;margin:12px 0 2px}.m b{color:#f0b13c;font-weight:600}.w{font-size:14px;color:#a9a698;margin:0 0 8px;font-variant-numeric:tabular-nums}.b{height:16px;background:#2b2e36;border-radius:8px;overflow:hidden;margin:8px 0}.b i{display:block;height:100%;background:#f0b13c;transition:width .6s}p{margin:6px 0;color:#c9c5b8}img{width:100%;border-radius:8px;margin-top:8px;display:block}[hidden]{display:none!important}</style>
<main><header><h1>Picture Showcasing Tool</h1><button id=add aria-expanded=false>+ Add project</button></header><div id=menu hidden></div><div id=list></div></main><script>
const K='pst-shown',$=i=>document.getElementById(i);let S=[],shown=null,hid={},gone=[],cards={};
try{shown=JSON.parse(localStorage.getItem(K));hid=JSON.parse(localStorage.getItem(K+'-hid'))||{};gone=JSON.parse(localStorage.getItem(K+'-gone'))||[]}catch(e){}
const save=()=>{try{localStorage.setItem(K,JSON.stringify(shown));localStorage.setItem(K+'-hid',JSON.stringify(hid));localStorage.setItem(K+'-gone',JSON.stringify(gone))}catch(e){}};
const el=(t,x,c)=>{const e=document.createElement(t);if(x!=null)e.textContent=x;if(c)e.className=c;return e};
const btn=(x,label,f)=>{const b=el('button',x);b.setAttribute('aria-label',label);b.onclick=f;return b};
function menu(){const m=$('menu'),rest=S.filter(j=>!shown.includes(j.id));m.replaceChildren(el('p',rest.length?'Choose a project to show:':'Every project is already shown.'));
 rest.forEach(j=>{const r=el('div',null,'r'),s=el('span',j.name+' ');s.append(el('small',j.test?j.kind:j.kind+', '+j.done+(j.need?' of '+j.need:' pictures')));r.append(s,btn('Add','Add '+j.name+' '+j.kind,()=>{shown.push(j.id);gone=gone.filter(x=>x!==j.id);save();draw();menu()}));m.append(r)})}
function card(j){const s=el('section'),t=el('div',null,'t'),h=el('h2',j.name+' ');h.append(el('small',j.kind));const c={s,b:null,n:el('div',null,'n'),i:el('i'),p:el('p'),m:el('p',null,'m'),w:el('p',null,'w'),img:el('img')};c.img.alt='Newest picture of '+j.name;
 c.h=btn('','Show or hide the picture',()=>{hid[j.id]=!hid[j.id];save();draw()});t.append(h,c.h,btn('\\u2715 Close','Close '+j.name+' '+j.kind,()=>{shown=shown.filter(x=>x!==j.id);gone.push(j.id);save();draw();if(!$('menu').hidden)menu()}));const b=el('div',null,'b');b.append(c.i);c.b=b;if(j.test)c.n.hidden=true;s.append(t,c.n,b,c.p,c.m,c.w,c.img);return c}
function draw(){const L=$('list'),J=shown.map(i=>S.find(j=>j.id===i)).filter(Boolean);for(const i in cards)if(!J.some(j=>j.id===i)){cards[i].s.remove();delete cards[i]}
 J.forEach(j=>{const c=cards[j.id]||(cards[j.id]=card(j)),p=j.need?Math.floor(100*j.done/j.need):0;if(!c.s.isConnected)L.append(c.s);c.b.hidden=!j.need;c.n.replaceChildren(j.done+' ',el('small',j.need?'of '+j.need+' pictures ('+p+'%)':'pictures'));c.i.style.width=p+'%';
 const ago=j.idle<60?j.idle+' seconds':j.idle<5400?Math.round(j.idle/60)+' min':Math.round(j.idle/3600)+' hours';c.p.textContent=j.test?'Newest test picture, made '+ago+' ago. '+j.done+' test pictures in the last 30 min.':!j.done?'Waiting for the first picture.':!j.need?(j.idle<=90?'Drawing now.':'No new picture for '+ago+'.'):j.done>=j.need?'All pictures are done.':j.min===null||j.idle>90?'Stopped. The last picture came '+(j.idle<5400?Math.round(j.idle/60)+' min':Math.round(j.idle/3600)+' hours')+' ago.':'Drawing now, about '+j.min+' min left.';c.m.hidden=!j.making;c.m.replaceChildren((j.idle<=90?'Frame making':'Last frame')+': ',el('b',j.making||''));
 const w=[];if(j.shots)w.push('Shot '+j.shot+' of '+j.shots);if(j.at!=null)w.push(Math.floor(j.at/60)+':'+String(Math.floor(j.at%60)).padStart(2,'0')+' in the video');if(j.frame!=null)w.push('frame '+j.frame);c.w.hidden=!w.length;c.w.textContent=w.join(' \u00b7 ');const u='/pic/'+j.id+'?'+j.last+j.done;if(c.u!==u){c.u=u;c.img.src=u}c.img.hidden=!!hid[j.id]||!j.last;c.h.textContent=hid[j.id]?'Show picture':'Hide picture'});
 let e=$('none');if(!J.length&&!e){e=el('p','No projects shown. Press "+ Add project".');e.id='none';L.append(e)}else if(J.length&&e)e.remove()}
$('add').onclick=()=>{const m=$('menu');m.hidden=!m.hidden;$('add').textContent=m.hidden?'+ Add project':'Close list';$('add').setAttribute('aria-expanded',!m.hidden);if(!m.hidden)menu()};
const want=new URLSearchParams(location.search).get('show');if(want){gone=gone.filter(x=>x!==want);if(Array.isArray(shown)&&!shown.includes(want))shown.unshift(want);history.replaceState(null,'','/')}
async function go(){try{S=await(await fetch('/state')).json();if(!Array.isArray(shown)){shown=S.filter(j=>j.idle<90).map(j=>j.id);save()}const fresh=S.filter(j=>j.idle<90&&!shown.includes(j.id)&&!gone.includes(j.id));if(fresh.length){fresh.forEach(j=>shown.push(j.id));save()}draw()}catch(e){}}go();setInterval(go,3000)</script></html>'''
class H(http.server.BaseHTTPRequestHandler):
    def log_message(s,*a): pass
    def do_GET(s):
        global seen
        q=s.path.split('?')[0]; c='text/html; charset=utf-8'; m=re.fullmatch(r'/pic/([A-Za-z0-9_-]+)',q)
        try:
            if q=='/state': seen=time.time(); b=open('live/state.json','rb').read(); c='application/json'
            elif m: b=open('live/'+m[1]+'.jpg','rb').read(); c='image/png' if b[:4]==b'\x89PNG' else 'image/webp' if b[8:12]==b'WEBP' else 'image/jpeg'
            elif q=='/ping': b=b'picture-showcasing-tool'; c='text/plain'
            elif q=='/': b=PAGE.encode()
            else: s.send_error(404); return
        except OSError: s.send_error(404); return
        s.send_response(200); s.send_header('Content-Type',c); s.send_header('Cache-Control','no-store'); s.end_headers(); s.wfile.write(b)
class Server(http.server.ThreadingHTTPServer): allow_reuse_address=os.name!='nt'; daemon_threads=True
if __name__=='__main__': Server(('127.0.0.1',PORT),H).serve_forever()
