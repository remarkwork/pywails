# pywails

Package a folder of HTML, CSS and JavaScript as a native desktop app.
The window is rendered by [Wails](https://wails.io) using the operating system's web view, so apps stay small and need no Electron or Chromium.

## Installation

```
pip install pywails
```

Machines that run the exported app need:

- **Linux:** `webkit2gtk-4.1` and `gtk3`. If they are missing, the app detects the distribution and shows the install command.
  - Arch / Manjaro: `sudo pacman -S webkit2gtk-4.1 gtk3`
  - Debian / Ubuntu / Mint: `sudo apt install libwebkit2gtk-4.1-0 libgtk-3-0`
  - Fedora / RHEL: `sudo dnf install webkit2gtk4.1 gtk3`
- **Windows:** the WebView2 runtime (preinstalled on Windows 11).

To embed the name, version and icon into a Windows exe, [`rcedit`](https://github.com/electron/rcedit) must be on `PATH` while exporting. Use `--no-brand` (or `ExportOptions(brand=False)`) to skip it.

## Usage

Put your site in a folder that contains an `index.html`, then export it.

```
pywails export ./web --name demo --icon icon.png --size 900x600
```

```python
from pywails import AppConfig, ExportOptions, Storage, export

config = AppConfig(
    name="demo",
    source="web",
    icon="icon.png",
    width=900,
    height=600,
    storage=Storage(location="appdata", directory="demo"),
)
export(config, ExportOptions(layout="file", output="dist"))
```

`export` returns the path of the app it created.

| option | meaning |
| --- | --- |
| `layout` | `folder` (default) for an app folder, `file` for one standalone executable |
| `name`, `title`, `version`, `identifier` | app name, window title, version, bundle identifier |
| `icon` | `.png` on Linux, `.ico` on Windows, `.icns` on macOS |
| `width`, `height`, `min_width`, `min_height` | window size in pixels |
| `resizable`, `frameless`, `always_on_top`, `fullscreen` | window behaviour |
| `storage` | where the app keeps its data, see below |

### Reading and writing files from JavaScript

Every exported app includes `pywails.js`. Load it and use `window.pywails.storage` to read and write files on the machine.

```html
<script src="pywails.js"></script>
```

Files live in one storage directory, chosen with `Storage(location, directory)` or `--storage-location` and `--storage-dir`:

| location | Windows | Linux | macOS |
| --- | --- | --- | --- |
| `appdata` (default) | `%APPDATA%\<directory>` | `~/.local/share/<directory>` | `~/Library/Application Support/<directory>` |
| `executable` | next to the exe | next to the executable | next to the `.app` |

`directory` defaults to the app name for `appdata`, and to the executable's own folder for `executable`. Names passed to the API are relative paths inside that directory; anything that escapes it, such as `..`, is rejected.

| call | result |
| --- | --- |
| `readText(name)`, `writeText(name, text)` | text files |
| `readJSON(name)`, `writeJSON(name, value)` | JSON files |
| `readBytes(name)`, `writeBytes(name, data)` | any file as a `Uint8Array` (`writeBytes` also takes a `Blob` or `ArrayBuffer`) |
| `readImage(name)`, `writeImage(name, source)` | images; `readImage` returns an object URL for `<img src>`, `writeImage` takes a `Blob` or a data URL |
| `exists(name)`, `remove(name)`, `list(directory = "")`, `path()` | file management and the absolute storage path |

All calls return promises.

## Example

`web/index.html`:

```html
<!doctype html>
<meta charset="utf-8">
<title>Notes</title>
<textarea id="note" rows="5" cols="40"></textarea>
<p><button id="save">Save</button> <span id="where"></span></p>
<input id="picture" type="file" accept="image/*">
<p><img id="preview" width="200"></p>

<script src="pywails.js"></script>
<script>
  const { storage } = window.pywails;
  const note = document.getElementById("note");
  const preview = document.getElementById("preview");

  async function load() {
    document.getElementById("where").textContent = await storage.path();
    if (await storage.exists("notes.json")) {
      note.value = (await storage.readJSON("notes.json")).text;
    }
    if (await storage.exists("images/picture.png")) {
      preview.src = await storage.readImage("images/picture.png");
    }
  }

  document.getElementById("save").onclick = () => storage.writeJSON("notes.json", { text: note.value });

  document.getElementById("picture").onchange = async (event) => {
    await storage.writeImage("images/picture.png", event.target.files[0]);
    preview.src = await storage.readImage("images/picture.png");
  };

  load();
</script>
```

Export and run it:

```
pywails export web --name notes --storage-location appdata --storage-dir notes
./dist/notes/notes
```

The note and the picture are saved under your application data folder and are loaded again the next time the app starts.

## License

MIT
