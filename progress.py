"""Picture Showcasing Tool: the page. Normally started by watch.py; alone, start it in the folder where feed.py runs (port 8767). It only reads live/ and the finished pictures listed there."""
import http.server,json,os,re,time,urllib.parse
PORT=8767; seen=0   # seen: when a page last asked for the numbers
PAGE='''<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width"><title>Picture Showcasing Tool</title><style>
body{margin:0;padding:20px;background:#15171c;color:#f3efe6;font:16px system-ui}main{max-width:760px;margin:auto}header{display:flex;align-items:center;gap:12px;margin-bottom:20px}h1{font-size:22px;color:#f0b13c;margin:0;flex:1}
button{font:inherit;color:#f3efe6;background:#2b2e36;border:0;border-radius:8px;padding:9px 14px;cursor:pointer}button:hover{background:#3a3e49}button:focus-visible{outline:2px solid #f0b13c;outline-offset:2px}#add{background:#f0b13c;color:#15171c;font-weight:600}
#menu{background:#1f2229;border-radius:10px;padding:14px;margin-bottom:24px}#menu p{margin:0 0 10px}.r{display:flex;align-items:center;gap:12px;padding:7px 0}.r span{flex:1}.r small{color:#a9a698}
section{margin-bottom:30px}.t{display:flex;align-items:center;gap:10px}h2{font-size:17px;margin:0;font-weight:600;flex:1}h2 small{color:#a9a698;font-weight:500}.n{font-size:44px;font-weight:700;font-variant-numeric:tabular-nums}.n small{font-size:20px;color:#a9a698;font-weight:500}.m{font-size:20px;font-weight:600;color:#f3efe6;margin:12px 0 2px}.m b{color:#f0b13c;font-weight:600}.w{font-size:14px;color:#a9a698;margin:0 0 8px;font-variant-numeric:tabular-nums}.b{height:16px;background:#2b2e36;border-radius:8px;overflow:hidden;margin:8px 0}.b i{display:block;height:100%;background:#f0b13c;transition:width .6s}p{margin:6px 0;color:#c9c5b8}img{width:100%;border-radius:8px;margin-top:8px;display:block}.g{display:flex;align-items:center;gap:12px;margin:14px 0 8px;font-size:15px;color:#c9c5b8}.g span{flex:1}.g b{color:#f3efe6}select{font:inherit;color:#f3efe6;background:#2b2e36;border:0;border-radius:8px;padding:7px 10px;max-width:55%}
.k{width:100%;height:26px;margin:0;accent-color:#f0b13c;cursor:ew-resize;display:block}.f{overflow-x:auto;overflow-y:hidden;height:82px;margin-top:4px;scrollbar-color:#3a3e49 transparent;scrollbar-width:thin}.f div{position:relative;height:68px}.f img{position:absolute;top:3px;width:112px;height:63px;margin:0;object-fit:cover;border-radius:5px;background:#2b2e36;cursor:pointer}.f img.new{outline:2px solid #a9a698}.f img.on{outline:3px solid #f0b13c;z-index:1}select:focus-visible,.k:focus-visible{outline:2px solid #f0b13c;outline-offset:2px}[hidden]{display:none!important}</style>
<main><header><h1>Picture Showcasing Tool</h1><button id=add aria-expanded=false>+ Add project</button></header><div id=menu hidden></div><div id=list></div></main><script>
const K='pst-shown',$=i=>document.getElementById(i);let S=[],shown=null,hid={},gone=[],cards={};
try{shown=JSON.parse(localStorage.getItem(K));hid=JSON.parse(localStorage.getItem(K+'-hid'))||{};gone=JSON.parse(localStorage.getItem(K+'-gone'))||[]}catch(e){}
const save=()=>{try{localStorage.setItem(K,JSON.stringify(shown));localStorage.setItem(K+'-hid',JSON.stringify(hid));localStorage.setItem(K+'-gone',JSON.stringify(gone))}catch(e){}};
const el=(t,x,c)=>{const e=document.createElement(t);if(x!=null)e.textContent=x;if(c)e.className=c;return e};
const btn=(x,label,f)=>{const b=el('button',x);b.setAttribute('aria-label',label);b.onclick=f;return b};
function menu(){const m=$('menu'),rest=S.filter(j=>!shown.includes(j.id));m.replaceChildren(el('p',rest.length?'Choose a project to show:':'Every project is already shown.'));
 rest.forEach(j=>{const r=el('div',null,'r'),s=el('span',j.name+' ');s.append(el('small',j.test?j.kind:j.kind+', '+j.done+(j.need?' of '+j.need:' pictures')));r.append(s,btn('Add','Add '+j.name+' '+j.kind,()=>{shown.push(j.id);gone=gone.filter(x=>x!==j.id);save();draw();menu()}));m.append(r)})}
const TW=118,clock=t=>Math.floor(t/60)+':'+String(Math.floor(t%60)).padStart(2,'0');
function words(c,lead,x){c.m.hidden=!x.making&&!c.look;c.m.replaceChildren(lead+(x.making?': ':''),el('b',x.making||''));const w=[];if(x.shots)w.push('Shot '+x.shot+' of '+x.shots);if(x.at!=null)w.push(clock(x.at)+' in the video');if(x.frame!=null)w.push('frame '+x.frame);c.w.hidden=!w.length;c.w.textContent=w.join(' \u00b7 ')}
/* The strip: every finished frame side by side. Only the thumbnails on screen are loaded. */
function strip(c,j){const g=c.g={box:el('div'),say:el('span'),pick:el('select'),bar:el('input',null,'k'),view:el('div',null,'f'),row:el('div'),all:[],F:[],T:new Map(),shots:[],fps:24,key:'',x:null};
 const top=el('div',null,'g');g.pick.setAttribute('aria-label','Choose a scene');g.bar.type='range';g.bar.min=0;g.bar.setAttribute('aria-label','Go through the finished frames');top.append(g.say,g.pick);g.view.append(g.row);g.box.append(top,g.bar,g.view);
 const url=f=>'/frame/'+j.id+'/'+encodeURIComponent(f[1])+'?'+f[2];
 const about=f=>{if(!g.shots.length)return{frame:f[0]};const at=f[0]/g.fps;let k=0;g.shots.forEach((s,i)=>{if(s[1]<=at+1e-6)k=i});return{frame:f[0],making:g.shots[k][0],shot:k+1,shots:g.shots.length,at}};
 const paint=()=>{const a=Math.max(0,Math.floor(g.view.scrollLeft/TW)-2),z=Math.min(g.F.length,a+Math.ceil(g.view.clientWidth/TW)+5),keep=new Set();for(let i=a;i<z;i++){const f=g.F[i],u=url(f);keep.add(u);let e=g.T.get(u);if(!e){e=el('img');e.alt='Frame '+f[0];e.src=u;g.T.set(u,e);g.row.append(e)}e.style.left=i*TW+3+'px';e.className=c.look===f[1]?'on':f[1]===g.last?'new':''}for(const[u,e]of g.T)if(!keep.has(u)){e.remove();g.T.delete(u)}};
 const centre=i=>{g.view.scrollLeft=i*TW+TW/2-g.view.clientWidth/2};
 const look=(i,move)=>{const f=g.F[i];if(!f)return;c.look=f[1];g.bar.value=i;if(move)centre(i);c.img.src=url(f);words(c,'Looking at',about(f));paint()};
 const newest=()=>{const i=g.F.findIndex(f=>f[1]===g.last);return i<0?g.F.length-1:i};
 g.back=()=>{if(!c.look)return;c.look=null;c.u=null;g.x=null;const i=newest();g.bar.value=i;centre(i);paint();draw()};
 const under=()=>{if(g.x!=null)look(Math.min(g.F.length-1,Math.max(0,Math.floor((g.x-g.view.getBoundingClientRect().left+g.view.scrollLeft)/TW))))};
 g.bar.onpointermove=e=>{g.x=null;const r=g.bar.getBoundingClientRect(),i=Math.round((e.clientX-r.left-8)/(r.width-16)*(g.F.length-1));look(Math.min(g.F.length-1,Math.max(0,i)),true)};g.bar.oninput=()=>look(+g.bar.value,true);
 g.view.onpointermove=e=>{g.x=e.clientX;under()};g.view.onpointerleave=()=>{g.x=null};g.view.onscroll=()=>{under();paint()};
 g.box.onpointerleave=e=>{if(e.pointerType==='mouse')g.back()};g.bar.onblur=()=>g.back();
 const list=()=>{const v=g.pick.value;g.F=v?g.all.filter(f=>about(f).shot===+v):g.all;g.bar.max=Math.max(0,g.F.length-1);g.row.style.width=g.F.length*TW+'px';g.say.replaceChildren(el('b',(v?g.F.length:g.total)+' frames made'),v?' in this scene':'. Move the mouse over them.')};
 g.pick.onchange=()=>{c.look=null;c.u=null;list();const i=newest();g.bar.value=i;centre(i);paint();draw()};addEventListener('resize',paint);
 g.load=async j=>{g.total=j.done;const key=j.done+j.last;if(g.key===key||g.busy)return;g.busy=true;try{const r=await fetch('/frames/'+j.id);if(!r.ok)return;const d=await r.json();g.key=key;g.all=d.files;g.shots=d.shots;g.fps=d.fps||24;g.last=j.last;
  const n={};g.all.forEach(f=>{const s=about(f).shot;if(s)n[s]=(n[s]||0)+1});const v=g.pick.value,O=[['','All scenes']];g.shots.forEach((s,i)=>{if(n[i+1])O.push([i+1,(i+1)+'. '+s[0]+' ('+n[i+1]+')'])});if(document.activeElement!==g.pick){g.pick.replaceChildren(...O.map(([a,b])=>{const o=el('option',b);o.value=a;return o}));g.pick.value=n[v]?v:''}g.pick.hidden=O.length<2;
  g.box.hidden=!!hid[j.id]||!g.all.length;list();if(c.look){const i=g.F.findIndex(f=>f[1]===c.look);if(i>=0){g.bar.value=i;if(g.x==null)centre(i);else under()}}else{const i=newest();g.bar.value=i;centre(i)}paint()}catch(e){}finally{g.busy=false}};
 g.show=on=>{const was=g.box.hidden;g.box.hidden=!on||!g.all.length;if(was&&!g.box.hidden){centre(newest());paint()}};g.box.hidden=true;return g.box}
function card(j){const s=el('section'),t=el('div',null,'t'),h=el('h2',j.name+' ');h.append(el('small',j.kind));const c={s,b:null,n:el('div',null,'n'),i:el('i'),p:el('p'),m:el('p',null,'m'),w:el('p',null,'w'),img:el('img')};c.img.alt='Newest picture of '+j.name;
 c.h=btn('','Show or hide the picture',()=>{hid[j.id]=!hid[j.id];save();draw()});t.append(h,c.h,btn('\\u2715 Close','Close '+j.name+' '+j.kind,()=>{shown=shown.filter(x=>x!==j.id);gone.push(j.id);save();draw();if(!$('menu').hidden)menu()}));const b=el('div',null,'b');b.append(c.i);c.b=b;if(j.test)c.n.hidden=true;s.append(t,c.n,b,c.p,c.m,c.w,c.img);if(j.strip)s.append(strip(c,j));return c}
function draw(){const L=$('list'),J=shown.map(i=>S.find(j=>j.id===i)).filter(Boolean);for(const i in cards)if(!J.some(j=>j.id===i)){cards[i].s.remove();delete cards[i]}
 J.forEach(j=>{const c=cards[j.id]||(cards[j.id]=card(j)),p=j.need?Math.floor(100*j.done/j.need):0;if(!c.s.isConnected)L.append(c.s);c.b.hidden=!j.need;c.n.replaceChildren(j.done+' ',el('small',j.need?'of '+j.need+' pictures ('+p+'%)':'pictures'));c.i.style.width=p+'%';
 const ago=j.idle<60?j.idle+' seconds':j.idle<5400?Math.round(j.idle/60)+' min':Math.round(j.idle/3600)+' hours';c.p.textContent=j.test?'Newest test picture, made '+ago+' ago. '+j.done+' test pictures in the last 30 min.':!j.done?'Waiting for the first picture.':!j.need?(j.idle<=90?'Drawing now.':'No new picture for '+ago+'.'):j.done>=j.need?'All pictures are done.':j.min===null||j.idle>90?'Stopped. The last picture came '+(j.idle<5400?Math.round(j.idle/60)+' min':Math.round(j.idle/3600)+' hours')+' ago.':'Drawing now, about '+j.min+' min left.';if(!c.look)words(c,j.idle<=90?'Frame making':'Last frame',j);
 const u='/pic/'+j.id+'?'+j.last+j.done;if(!c.look&&c.u!==u){c.u=u;c.img.src=u}if(c.g){c.g.show(!hid[j.id]);c.g.load(j)}c.img.hidden=!!hid[j.id]||!j.last;c.h.textContent=hid[j.id]?'Show picture':'Hide picture'});
 let e=$('none');if(!J.length&&!e){e=el('p','No projects shown. Press "+ Add project".');e.id='none';L.append(e)}else if(J.length&&e)e.remove()}
$('add').onclick=()=>{const m=$('menu');m.hidden=!m.hidden;$('add').textContent=m.hidden?'+ Add project':'Close list';$('add').setAttribute('aria-expanded',!m.hidden);if(!m.hidden)menu()};
const want=new URLSearchParams(location.search).get('show');if(want){gone=gone.filter(x=>x!==want);if(Array.isArray(shown)&&!shown.includes(want))shown.unshift(want);history.replaceState(null,'','/')}
async function go(){try{S=await(await fetch('/state')).json();if(!Array.isArray(shown)){shown=S.filter(j=>j.idle<90).map(j=>j.id);save()}const fresh=S.filter(j=>j.idle<90&&!shown.includes(j.id)&&!gone.includes(j.id));if(fresh.length){fresh.forEach(j=>shown.push(j.id));save()}draw()}catch(e){}}go();setInterval(go,3000)</script></html>'''
def kind(b): return 'image/png' if b[:4]==b'\x89PNG' else 'image/webp' if b[8:12]==b'WEBP' else 'image/jpeg'
class H(http.server.BaseHTTPRequestHandler):
    def log_message(s,*a): pass
    def do_GET(s):
        global seen
        q=s.path.split('?')[0]; c='text/html; charset=utf-8'; m=re.fullmatch(r'/pic/([A-Za-z0-9_-]+)',q); n=re.fullmatch(r'/frames?/([A-Za-z0-9_-]+)(?:/([^/]+))?',q); keep='no-store'
        try:
            if q=='/state': seen=time.time(); b=open('live/state.json','rb').read(); c='application/json'
            elif m: b=open('live/'+m[1]+'.jpg','rb').read(); c=kind(b)
            elif n:
                with open('live/'+n[1]+'.frames',encoding='utf-8') as h: d=json.load(h)
                if n[2]:   # only pictures on the list can be asked for
                    f=urllib.parse.unquote(n[2])
                    if not any(x[1]==f for x in d['files']): s.send_error(404); return
                    b=open(os.path.join(d['dir'],f),'rb').read(); c=kind(b); keep='private, max-age=3600'
                else: d.pop('dir'); b=json.dumps(d).encode(); c='application/json'
            elif q=='/ping': b=b'picture-showcasing-tool'; c='text/plain'
            elif q=='/': b=PAGE.encode()
            else: s.send_error(404); return
        except OSError: s.send_error(404); return
        s.send_response(200); s.send_header('Content-Type',c); s.send_header('Cache-Control',keep); s.end_headers(); s.wfile.write(b)
class Server(http.server.ThreadingHTTPServer): allow_reuse_address=os.name!='nt'; daemon_threads=True
if __name__=='__main__': Server(('127.0.0.1',PORT),H).serve_forever()
