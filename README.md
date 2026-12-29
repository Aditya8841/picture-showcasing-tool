# Picture Showcasing Tool

A live local page that shows how far a film's pictures have got while they are being drawn: pictures done, a progress bar, minutes left, and the newest picture.

It needs only Python 3 (no packages to install) and never changes anything in the film folders.

## Run it

Start both scripts from the same folder:

```bash
nohup python3 -u feed.py &
```

```bash
python3 progress.py
```

Then open http://127.0.0.1:8767. The page is only reachable from your own computer.

## How it works

| File | What it does |
| --- | --- |
| `feed.py` | Looks through the film folders every 3 seconds and writes `live/state.json` and the newest picture of each film. Stops by itself after about 8 hours. |
| `progress.py` | Serves the page on port 8767. It reads only `live/`. |

On the page, **+ Add project** picks which films to show, and each one can be closed or have its picture hidden. Films that are being drawn right now appear by themselves.

## Folder layout it expects

Films are read from `~/Documents/VideoHub/films/`. To use another folder, change `F` near the top of `feed.py`.

```
films/
  my-film/
    voice.json        "dur" (seconds) and "cuts" (list of seconds)
    proxy/f_0001.jpg  preview pictures
    frames/f_0001.jpg Full HD pictures
    qa/*.jpg          test pictures
```

The number of pictures needed is worked out from `voice.json` at 24 pictures per second.
