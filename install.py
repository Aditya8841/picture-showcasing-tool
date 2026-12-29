"""Picture Showcasing Tool: install once, then the page opens by itself whenever a video is being drawn.
  python3 install.py "/path/to/your/videos folder"
  python3 install.py --uninstall"""
import json, os, plistlib, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.expanduser('~/.picture-showcasing-tool')   # a copy lives here, so the download can be moved or deleted
NAME = 'picture-showcasing-tool'
MAC = os.path.expanduser('~/Library/LaunchAgents/%s.plist' % NAME)
LINUX = os.path.expanduser('~/.config/systemd/user/%s.service' % NAME)
WINDOWS = os.path.join(os.environ.get('APPDATA', ''), r'Microsoft\Windows\Start Menu\Programs\Startup', NAME + '.vbs')


def quiet(*cmd): return subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode


def mac_plist():
    log = HOME + '/watch.log'
    return dict(Label=NAME, ProgramArguments=[sys.executable, '-u', HOME + '/watch.py'], WorkingDirectory=HOME,
                RunAtLoad=True, KeepAlive=dict(SuccessfulExit=False), ProcessType='Background', StandardOutPath=log, StandardErrorPath=log)


def stop():
    if sys.platform == 'darwin': quiet('launchctl', 'bootout', 'gui/%d/%s' % (os.getuid(), NAME))
    elif os.name == 'nt':
        quiet('powershell', '-NoProfile', '-Command', "Get-CimInstance Win32_Process | Where-Object { $_.Name -like 'python*' -and $_.CommandLine -like '*.picture-showcasing-tool*watch.py*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }")
    else: quiet('systemctl', '--user', 'disable', '--now', NAME)


def start():
    """Start now and at every login."""
    if sys.platform == 'darwin':
        os.makedirs(os.path.dirname(MAC), exist_ok=True)
        with open(MAC, 'wb') as f: plistlib.dump(mac_plist(), f)
        for _ in range(10):   # after a reinstall, macOS needs a moment to let go of the old one
            if quiet('launchctl', 'bootstrap', 'gui/%d' % os.getuid(), MAC) == 0: return
            time.sleep(1)
        sys.exit('macOS did not accept the login item. Try again, or run watch.py by hand.')
    elif os.name == 'nt':
        exe = os.path.join(os.path.dirname(sys.executable), 'pythonw.exe')
        with open(WINDOWS, 'w', encoding='utf-16') as f:
            f.write('Set s = CreateObject("WScript.Shell")\ns.CurrentDirectory = "%s"\ns.Run """%s"" ""%s""", 0, False\n' % (HOME, exe, os.path.join(HOME, 'watch.py')))
        subprocess.run(['wscript', WINDOWS], check=True)
    else:
        os.makedirs(os.path.dirname(LINUX), exist_ok=True)
        with open(LINUX, 'w') as f:
            f.write('[Unit]\nDescription=Picture Showcasing Tool\n\n[Service]\nWorkingDirectory=%s\nExecStart="%s" -u "%s/watch.py"\nRestart=on-failure\n\n[Install]\nWantedBy=default.target\n' % (HOME, sys.executable, HOME))
        subprocess.run(['systemctl', '--user', 'daemon-reload'], check=True)
        subprocess.run(['systemctl', '--user', 'enable', '--now', NAME], check=True)


def uninstall():
    stop()
    for f in (MAC, LINUX, WINDOWS):
        if os.path.isfile(f): os.remove(f)
    shutil.rmtree(HOME, ignore_errors=True)
    print('Removed. Your videos were not touched.')


def main():
    a = sys.argv[1:]
    if a in (['-h'], ['--help']): print(__doc__); return
    if a == ['--uninstall']: uninstall(); return
    if a: films = a[0]
    else:
        from feed import DEFAULT
        films = DEFAULT if os.path.isdir(os.path.expanduser(DEFAULT)) else input('Folder where your video pictures are made: ').strip().strip('"\'')
    films = os.path.abspath(os.path.expanduser(films)) if films else ''
    if not os.path.isdir(films): sys.exit('This folder does not exist: ' + (films or '(nothing typed)'))
    stop(); os.makedirs(HOME, exist_ok=True)
    for f in ('feed.py', 'progress.py', 'watch.py'): shutil.copyfile(os.path.join(HERE, f), os.path.join(HOME, f))
    with open(os.path.join(HOME, 'config.json'), 'w', encoding='utf-8') as f: json.dump({'films': films}, f)
    start()
    print('Installed. Watching ' + films + '\nThe page opens by itself when a video starts drawing pictures.')
    if sys.platform == 'darwin': print('If macOS asks whether Python may read that folder, press Allow.')


if __name__ == '__main__': main()
