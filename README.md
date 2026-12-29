# Picture Showcasing Tool

Install it once. After that, whenever a video starts being generated picture by picture, a page **opens by itself** and shows the newest picture, how many are done and, when the length is known, a progress bar and the minutes left.

It needs only Python 3 (no packages) and never changes anything in your video folders.

## Install

Download this repo (**Code > Download ZIP**, or `git clone`), open a terminal in its folder and give it the folder where your video pictures are made:

```bash
python3 install.py "/path/to/your/videos"
```

On Windows, use `python` instead of `python3`.

That's all. A small watcher now runs in the background and starts again at every login. To watch another folder, run the same command with the new folder. If macOS asks whether Python may read the folder, press **Allow**.

To remove it:

```bash
python3 install.py --uninstall
```

To try it without installing anything:

```bash
python3 watch.py "/path/to/your/videos"
```

## When the page opens

- When a film with a `voice.json` gets its first new picture, or any other folder gets three new numbered pictures (`0001.png`, `frame_12.jpg`, `.webp` ...), up to 4 folders deep.
- Once per video, and again if drawing starts after a pause of more than 10 minutes. It does not open a second time while the page is already open.
- It works with any program that saves a video as numbered pictures, such as Blender. A program that writes only a finished video file (`.mp4`) makes no pictures to show.

Folders named `qa`, `tmp`, `temp`, `snaps`, `thumb` and `node_modules` are skipped.

You can also open the page yourself: http://127.0.0.1:8767 (or the next free number, if another program uses that one). It is only reachable from your own computer. **+ Add project** picks which videos to show.

## Files

| File | What it does |
| --- | --- |
| `install.py` | Installs or removes the watcher. The installed copy lives in `~/.picture-showcasing-tool`. |
| `watch.py` | Waits in the background and opens the page when drawing starts. |
| `feed.py` | Finds the pictures and writes the numbers to `live/`. |
| `progress.py` | The page itself. |

## Showing the total and the minutes left

The tool knows how many pictures a film needs when the film has this layout (24 pictures per second):

```
videos/
  my-film/
    voice.json        "dur" (seconds) and "cuts" (list of seconds)
    proxy/f_0001.jpg  preview pictures
    frames/f_0001.jpg Full HD pictures
    qa/*.jpg          test pictures
```

Any other folder shows the pictures and how many are done, without a total.

## If the page does not open

On macOS, read `~/.picture-showcasing-tool/watch.log`. On Linux, run `journalctl --user -u picture-showcasing-tool`. Windows and Linux support is new and has not been tested yet.
