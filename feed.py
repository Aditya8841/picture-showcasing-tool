"""Picture Showcasing Tool: the numbers. Finds every film that has pictures and writes live/state.json and the newest pictures. Changes nothing in the films.  nohup python3 -u feed.py &"""
import glob,json,math,os,re,shutil,time
F=os.path.expanduser('~/Documents/VideoHub/films/'); os.makedirs('live',exist_ok=True); last={}
def one(film,kind):
    d=F+film+'/'+kind; V=json.load(open(F+film+'/voice.json')); n=int(V['dur']*24); p=sorted((os.path.getmtime(d+'/'+f),f) for f in os.listdir(d) if re.fullmatch(r'f_\d+\.jpg',f))
    if not p: return dict(id=film+'--'+kind,name=film.replace('-',' ').title(),kind='Full HD' if kind=='frames' else 'Preview',done=0,need=n,min=None,idle=round(time.time()-os.path.getmtime(d)),last='') if kind=='proxy' else None
    odd=sum(int(f[2:-4])%2 for _,f in p); st=2 if kind=='proxy' and odd<.2*len(p) else 1; need=len(set(range(0,n,st))|{math.ceil(c*24-1e-6) for c in V['cuts']}); now=time.time(); r=[t for t,_ in p if now-t<240]; sp=(r[-1]-r[0])/(len(r)-1) if len(r)>2 else None; done=min(len(p),need); i=film+'--'+kind
    if last.get(i)!=p[-1]: shutil.copyfile(d+'/'+p[-1][1],'live/tmp'); os.replace('live/tmp','live/'+i+'.jpg'); last[i]=p[-1]
    return dict(id=i,name=film.replace('-',' ').title(),kind='Full HD' if kind=='frames' else 'Preview',done=done,need=need,min=None if sp is None else math.ceil((need-done)*sp/60),idle=round(now-p[-1][0]),last=p[-1][1])
def tests(film):   # the newest test picture or sheet of a film
    P=[q for q in glob.glob(F+film+'/qa/*.jpg')+glob.glob(F+film+'/qa/*/f_*.jpg') if '/_sub/' not in q]
    if not P: return None
    q=max(P,key=os.path.getmtime); t=os.path.getmtime(q); now=time.time(); i=film+'--tests'
    if now-t<1: return old.get(i)   # still being written
    if last.get(i)!=(t,q): shutil.copyfile(q,'live/tmp'); os.replace('live/tmp','live/'+i+'.jpg'); last[i]=(t,q)
    d=dict(id=i,name=film.replace('-',' ').title(),kind='Test pictures',test=1,done=sum(now-os.path.getmtime(x)<1800 for x in P),need=0,min=None,idle=round(now-t),last=str(t)); old[i]=d; return d
old={}
for _ in range(9600):   # about 8 hours, then it stops by itself
    o=[]
    for film in sorted(os.listdir(F)):
        for kind in('proxy','frames'):
            try:
                if os.path.isdir(F+film+'/'+kind) and os.path.exists(F+film+'/voice.json'): q=one(film,kind); q and o.append(q)
            except Exception as e: print(film,kind,repr(e),flush=True)
    for film in sorted(os.listdir(F)):
        try:
            if os.path.exists(F+film+'/voice.json'): q=tests(film); q and o.append(q)
        except Exception as e: print(film,'tests',repr(e),flush=True)
    o.sort(key=lambda j:j['idle']); open('live/tmp2','w').write(json.dumps(o)); os.replace('live/tmp2','live/state.json'); time.sleep(3)
