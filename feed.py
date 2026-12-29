"""Picture Showcasing Tool: the numbers. Finds every film that has pictures and writes live/state.json and the newest pictures.
Changes nothing in the films. Normally started by watch.py; alone:  nohup python3 -u feed.py &"""
import glob, json, math, os, re, shutil, time, zlib

DEFAULT = '~/Documents/VideoHub/films'
PICTURE = re.compile(r'(.*?)(\d+)\.(jpe?g|png|webp)', re.I)
SKIP = {'node_modules', 'live', '__pycache__', 'venv', 'qa', 'tmp', 'temp', 'snaps', 'thumb'}   # not the pictures of a video
last, old = {}, {}


def folder():
    """The videos folder: PST_FILMS, else config.json next to this file, else the default."""
    f = os.environ.get('PST_FILMS')
    if not f:
        try:
            with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'config.json'), encoding='utf-8') as c:
                f = json.load(c)['films']
        except (OSError, ValueError, KeyError):
            f = DEFAULT
    return os.path.abspath(os.path.expanduser(f))


def make_id(text):
    s = re.sub(r'[^A-Za-z0-9_-]', '-', text)
    return s if s == text else '%s-%08x' % (s[-60:], zlib.crc32(text.encode()))


def title(text):
    return text.replace('-', ' ').replace('_', ' ').title()


def show(i, path, mark):
    """Copy the newest picture to live/, only when it changed."""
    if last.get(i) != mark:
        shutil.copyfile(path, 'live/tmp'); os.replace('live/tmp', 'live/' + i + '.jpg'); last[i] = mark


def summary(i, name, kind, d, p, need, now):
    """p is a sorted list of (time, file name)."""
    recent = [t for t, _ in p if now - t < 240]
    speed = (recent[-1] - recent[0]) / (len(recent) - 1) if len(recent) > 2 else None
    ready = next((q for q in reversed(p) if now - q[0] >= 1), None)   # a newer one may still be being written
    if ready: show(i, d + '/' + ready[1], ready)
    done = min(len(p), need) if need else len(p)
    return dict(id=i, name=name, kind=kind, done=done, need=need, idle=max(0, round(now - p[-1][0])),
                min=math.ceil((need - done) * speed / 60) if need and speed is not None else None,
                last=last[i][1] if i in last else '', recent=sum(now - t < 1800 for t, _ in p))


def one(F, film, kind):
    """The preview (proxy) or Full HD (frames) pictures of a film that has a voice.json."""
    d = F + '/' + film + '/' + kind; now = time.time(); i = make_id(film + '--' + kind)
    label = 'Full HD' if kind == 'frames' else 'Preview'
    p = sorted((os.path.getmtime(d + '/' + f), f) for f in os.listdir(d) if re.fullmatch(r'f_\d+\.jpg', f))
    try:
        with open(F + '/' + film + '/voice.json', encoding='utf-8') as v: V = json.load(v)
        n = int(V['dur'] * 24); cuts = V.get('cuts', [])
    except (ValueError, KeyError, TypeError):
        n, cuts = 0, []   # length not known: show the pictures without a total
    if not p:
        if kind != 'proxy' or not n: return None
        return dict(id=i, name=title(film), kind=label, done=0, need=n, min=None, idle=round(now - os.path.getmtime(d)), last='', recent=0)
    odd = sum(int(f[2:-4]) % 2 for _, f in p); step = 2 if kind == 'proxy' and odd < .2 * len(p) else 1
    need = len(set(range(0, n, step)) | {math.ceil(c * 24 - 1e-6) for c in cuts}) if n else 0
    return summary(i, title(film), label, d, p, need, now)


def tests(F, film):
    """The newest test picture or sheet of a film."""
    b = glob.escape(F + '/' + film)
    P = [q for q in glob.glob(b + '/qa/*.jpg') + glob.glob(b + '/qa/*/f_*.jpg') if '/_sub/' not in q.replace(os.sep, '/')]
    if not P: return None
    q = max(P, key=os.path.getmtime); t = os.path.getmtime(q); now = time.time(); i = make_id(film + '--tests')
    if now - t < 1: return old.get(i)   # still being written
    show(i, q, (t, q))
    old[i] = dict(id=i, name=title(film), kind='Test pictures', test=1, done=sum(now - os.path.getmtime(x) < 1800 for x in P),
                  need=0, min=None, idle=round(now - t), last=str(t), recent=0)
    return old[i]


def others(F, films):
    """Numbered pictures (0001.png, frame_12.jpg ...) made by any other video program, up to 4 folders deep.
    Only folders with a picture from the last day, so old work does not fill the list."""
    for d, subs, files in os.walk(F):
        rel = os.path.relpath(d, F); depth = 0 if rel == '.' else rel.count(os.sep) + 1
        subs[:] = [] if depth >= 4 else sorted(s for s in subs if s[0] != '.' and s not in SKIP and not (depth == 0 and s in films))
        groups = {}
        for f in files:
            m = PICTURE.fullmatch(f)
            if m and f[0] != '.': groups.setdefault(m[1], []).append(f)
        for prefix, names in groups.items():
            if len(names) < 3: continue
            try:
                p = sorted((os.path.getmtime(d + '/' + f), f) for f in names)
                if time.time() - p[-1][0] > 86400: continue
                where = os.path.basename(F) if rel == '.' else rel.replace(os.sep, ' / ')
                yield summary(make_id('any--' + rel + '--' + prefix), title(where), prefix.strip('_-. ') or 'Pictures', d, p, 0, time.time())
            except OSError as e: print(d, repr(e), flush=True)


def scan(F):
    """Look once at every film, write live/state.json and return the list."""
    os.makedirs('live', exist_ok=True); o = []
    names = sorted(os.listdir(F)); films = {f for f in names if os.path.exists(F + '/' + f + '/voice.json')}
    for film in sorted(films):
        for kind in ('proxy', 'frames', 'tests'):
            try:
                if kind == 'tests': q = tests(F, film)
                else: q = one(F, film, kind) if os.path.isdir(F + '/' + film + '/' + kind) else None
                if q: o.append(q)
            except Exception as e: print(film, kind, repr(e), flush=True)
    o += others(F, films); o.sort(key=lambda j: j['idle'])
    with open('live/tmp2', 'w') as f: json.dump(o, f)
    os.replace('live/tmp2', 'live/state.json')
    return o


if __name__ == '__main__':
    for _ in range(9600):   # about 8 hours, then it stops by itself
        scan(folder()); time.sleep(3)
