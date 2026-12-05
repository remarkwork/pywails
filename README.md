# pywails

Turn a folder of HTML, CSS and JavaScript into a native desktop app from Python or the command line.
The window is rendered by [Wails](https://wails.io) using the operating system's web view, so the apps are small and need no Electron or Chromium.

```
pip install pywails
```

## Quick start

```
pywails export ./web --name demo --icon icon.png --size 900x600
```

```python
from pywails import AppConfig, ExportOptions, export

export(
    AppConfig(name="demo", source="web", icon="icon.png", width=900, height=600),
    ExportOptions(layout="file", output="dist"),
)
```

`source` must contain an `index.html`. `export` returns the path of the app it created.

## Layouts

| layout | result |
| --- | --- |
| `folder` (default) | an app folder, or a `.app` bundle on macOS |
| `file` | one standalone executable with the web files embedded |

## App options

`name`, `title`, `version`, `identifier`, `icon`, `width`, `height`, `min_width`, `min_height`, `resizable`, `frameless`, `always_on_top`, `fullscreen`.

Icons must match the target: `.png` for Linux, `.ico` for Windows, `.icns` for macOS.

## Platform notes

- **Supported targets:** `linux-amd64` and `windows-amd64` ship in the wheel. Other targets raise `EngineNotFoundError`.
- **Linux runtime:** apps need `webkit2gtk-4.1` and `gtk3`. If they are missing, the app detects the distribution and shows the install command instead of failing silently.
  - Arch / Manjaro: `sudo pacman -S webkit2gtk-4.1 gtk3`
  - Debian / Ubuntu / Mint: `sudo apt install libwebkit2gtk-4.1-0 libgtk-3-0`
  - Fedora / RHEL: `sudo dnf install webkit2gtk4.1 gtk3`
- **Windows branding:** the name and version are written into the exe with [`rcedit`](https://github.com/electron/rcedit), which must be on `PATH`. The icon is written as icon resource 3, which Wails uses for the title bar, so the icon shows in the title bar, taskbar and Explorer. That native step needs a Windows host; exporting a Windows app from another OS sets the Explorer icon only. Pass `ExportOptions(brand=False)` or `--no-brand` to skip branding.
- **Windows runtime:** the WebView2 runtime is required (preinstalled on Windows 11).

## Engine

The prebuilt binaries come from [pywails-engine](https://github.com/remarkwork/pywails-engine). Point `PYWAILS_ENGINE_DIR` at a folder of the form `<os>-<arch>/engine` to use your own build.

## Development

```
pip install -e .
python -m unittest discover -s tests -t .
```

## License

MIT
