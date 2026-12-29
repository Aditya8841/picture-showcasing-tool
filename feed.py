"""Picture Showcasing Tool: the numbers. Finds every film that has pictures and writes live/state.json and the newest pictures.
Changes nothing in the films. Normally started by watch.py; alone:  nohup python3 -u feed.py &"""
import glob, json, math, os, re, shutil, time, zlib

DEFAULT = '~/Documents/VideoHub/films'
PICTURE = re.compile(r'(.*?)(\d+)\.(jpe?g|png|webp)', re.I)
SKIP = {'node_modules', 'live', '__pycache__', 'venv', 'qa', 'tmp', 'temp', 'snaps', 'thumb'}   # not the pictures of a video
last, old, plans, lists = {}, {}, {}, {}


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


def read_plan(path):
    """The data in scenes.json or timeline.js, read again only when the file changed."""
    try: t = os.path.getmtime(path)
    except OSError: return {}
    if plans.get(path, (None,))[0] != t:
        try:
            with open(path, encoding='utf-8') as h: text = h.read()
            if path.endswith('.js'): text = text.split('=', 1)[1].strip().rstrip(';')
            d = json.loads(text); d = d if isinstance(d, dict) else {'shots': d}
            d['shots'] = sorted(((str(s[0]), float(s[1])) for s in d.get('shots', [])), key=lambda s: s[1])
            d['fps'] = float(d.get('fps') or 24); d['names'] = dict(d.get('names') or {})
        except (OSError, ValueError, KeyError, IndexError, TypeError) as e: print(path, repr(e), flush=True); d = {}
        plans[path] = (t, d)
    return plans[path][1]


def shots(folder):
    """The named shots of a film: (list of (name, start second), pictures per second), or None.
    The list is "shots" in scenes.json or timeline.js: [["The old television", 10.1], ...].
    "names" in scenes.json says in plain words what happens in a shot: {"He plays": "Leo is playing a video game"}."""
    mine = read_plan(folder + '/scenes.json'); film = mine if mine.get('shots') else read_plan(folder + '/timeline.js')
    if not film.get('shots'): return None
    names = mine.get('names', {})
    return [(names.get(n, n), t) for n, t in film['shots']], film['fps']


def making(plan, file):
    """What the picture shows: its shot, found by the number in its file name."""
    m = PICTURE.fullmatch(file)
    if not m: return {}
    n = int(m[2])
    if not plan: return dict(frame=n)
    S, fps = plan; at = n / fps
    k = max([i for i, s in enumerate(S) if s[1] <= at + 1e-6], default=0)   # a cut belongs to the shot that starts there
    return dict(frame=n, making=S[k][0], shot=k + 1, shots=len(S), at=round(at, 2))


def show(i, path, mark):
    """Copy the newest picture to live/, only when it changed."""
    if last.get(i) != mark:
        shutil.copyfile(path, 'live/tmp'); os.replace('live/tmp', 'live/' + i + '.jpg'); last[i] = mark


def all_frames(i, d, p, plan, now):
    """Write live/<id>.frames, the list of every finished picture in film order, for the strip on the page."""
    done = [(t, f) for t, f in p if now - t >= 1]   # a newer one may still be being written
    mark = (d, len(done), done[-1] if done else None, plan and (tuple(plan[0]), plan[1]))
    if lists.get(i) == mark: return
    F = sorted([int(PICTURE.fullmatch(f)[2]), f, int(t * 1000)] for t, f in done)
    with open('live/tmp3', 'w', encoding='utf-8') as h:
        json.dump(dict(dir=os.path.abspath(d), files=F, shots=plan[0] if plan else [], fps=plan[1] if plan else None), h)
    os.replace('live/tmp3', 'live/' + i + '.frames'); lists[i] = mark


def summary(i, name, kind, d, p, need, now, plan=None, label=''):
    """p is a sorted list of (time, file name)."""
    recent = [t for t, _ in p if now - t < 240]
    speed = (recent[-1] - recent[0]) / (len(recent) - 1) if len(recent) > 2 else None
    ready = next((q for q in reversed(p) if now - q[0] >= 1), None)   # a newer one may still be being written
    if ready: show(i, d + '/' + ready[1], ready)
    all_frames(i, d, p, plan, now)
    done = min(len(p), need) if need else len(p)
    what = making(plan, last[i][1]) if i in last else {}
    if label and 'making' not in what: what['making'] = label
    return dict(what, strip=1, id=i, name=name, kind=kind, done=done, need=need, idle=max(0, round(now - p[-1][0])),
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
    return summary(i, title(film), label, d, p, need, now, shots(F + '/' + film))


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
                plan, up = None, d   # the list of shots may be next to the pictures or in a folder above
                while not plan:
                    plan = shots(up)
                    if os.path.samefile(up, F): break
                    up = os.path.dirname(up)
                # no list: the name comes from tv_0001.png or, for plain numbers, from the folder in tv/0001.png
                word = prefix.strip('_-. '); plain = word.lower() in ('', 'f', 'frame', 'frames', 'img', 'image', 'render', 'out', 'output')
                label = title(os.path.basename(d) if plain else word)
                yield summary(make_id('any--' + rel + '--' + prefix), title(where), word or 'Pictures', d, p, 0, time.time(), plan, label)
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
