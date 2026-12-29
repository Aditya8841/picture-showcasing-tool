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

## Showing what is being made

Above the picture the page says what it shows, for example **Frame making: The old television**, with the shot number, the time in the video and the frame number. The name always belongs to the picture on screen.

Below the picture is a strip with every finished frame side by side. Move the mouse over the strip, or along the bar above it, to see each frame big with its name. Choose one scene in the list to see only its frames. Move the mouse away and the newest picture comes back.

To give your shots names, put a `scenes.json` in the video's folder with each name and the second it starts:

```json
[["Door", 0], ["TV", 10.1], ["Lamp", 14.5]]
```

This counts 24 pictures per second, starting at picture 0. For another speed, write `{"fps": 30, "shots": [["Door", 0], ["TV", 10.1]]}`. VideoHub films need no list: their shots come from `timeline.js`. When those shot titles do not say what happens, give them plain names in `scenes.json`; the times stay in `timeline.js`:

```json
{"names": {"Switched on": "Leo turns on the game console", "He plays": "Leo is playing a video game"}}
```

Without a list, the name comes from the file or its folder: both `tv_0001.png` and `tv/0001.png` show "Tv".

## If the page does not open

On macOS, read `~/.picture-showcasing-tool/watch.log`. On Linux, run `journalctl --user -u picture-showcasing-tool`. Windows and Linux support is new and has not been tested yet.
