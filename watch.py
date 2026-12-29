"""Picture Showcasing Tool: the watcher. Waits quietly, and opens the page by itself when a video starts drawing pictures.
install.py starts it at every login. To try it without installing:  python3 watch.py [videos folder]"""
import os, sys, threading, time, urllib.request, webbrowser
import feed, progress

DRAWING = 90        # a picture newer than this many seconds means a video is being drawn
NEW_START = 600     # a pause longer than this counts as a new start, so the page may open again


def page():
    """Start the page on the first free port. None when another watcher is already running."""
    for port in range(progress.PORT, progress.PORT + 10):
        try:
            with urllib.request.urlopen('http://127.0.0.1:%d/ping' % port, timeout=1) as r:
                if r.read(100) == b'picture-showcasing-tool': return None
        except OSError: pass
        try: server = progress.Server(('127.0.0.1', port), progress.H)
        except OSError: continue   # used by another program
        threading.Thread(target=server.serve_forever, daemon=True).start()
        return port
    sys.exit('No free port between %d and %d.' % (progress.PORT, progress.PORT + 9))


def main():
    if len(sys.argv) > 1: os.environ['PST_FILMS'] = os.path.abspath(os.path.expanduser(sys.argv[1]))
    F = feed.folder(); os.makedirs('live', exist_ok=True)
    port = page()
    if port is None: print('The watcher is already running.'); return
    url = 'http://127.0.0.1:%d/' % port; drawn = {}; problem = None
    print('Watching', F, '- page:', url, flush=True)
    while True:
        busy = False
        try:
            fresh = []
            for j in feed.scan(F):
                # one picture is enough for a known film; elsewhere wait for 3 new ones, so a few saved photos do not open the page
                if j.get('test') or j['idle'] > DRAWING or j['recent'] < (1 if j['need'] else 3): continue
                busy = True; now = time.time()
                if now - drawn.get(j['id'], 0) > NEW_START: fresh.append(j)
                drawn[j['id']] = now
            if fresh and time.time() - progress.seen > DRAWING:   # not when the page is already open
                print('Opening the page for', fresh[0]['name'], flush=True)
                webbrowser.open(url + '?show=' + fresh[0]['id'])
            problem = None
        except Exception as e:   # folder missing or not allowed: say it once and keep trying
            if repr(e) != problem: problem = repr(e); print('Cannot read the videos folder:', problem, flush=True)
        time.sleep(3 if busy or time.time() - progress.seen < DRAWING else 10)


if __name__ == '__main__': main()
