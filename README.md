# Lost Ark Recaps

Lost Ark streams, showcases and patch notes in plain English, for Global players. A plain static site: no framework, no build step, no tracking.

**Live site:** https://shotgun175.github.io/LostArk-Recaps/

Raid guides are a separate site: https://shotgun175.github.io/loa-guides/

## What is in here

| Path | What it is |
| --- | --- |
| `index.html` | The front page. It lists every guide. |
| `styles.css` | The front page's look, for light and dark. |
| `img/` | Pictures on the front page. |
| `fonts/` | The fonts every page uses, with their licenses. Served from here, so no visitor data goes to a font service. |
| `assets/` | Tab and home screen icons, and the picture shown when the site's link is shared. |
| `vallzee/`, `part2-summary/`, `kr-part2/`, `winter-2026/`, `on-air-1120/`, `on-air-1106/`, `on-air-1029/` | The guides. Each folder has an `index.html`, the picture shown when its link is shared, and the pictures and clips it uses. |
| `guides.json` | The list of guides the scripts read: address, title, description and preview picture. |
| `tools/` | Two Python scripts: one brings a guide in, one makes link preview pictures. |
| `.nojekyll` | Tells GitHub Pages to serve the files as they are. |

## Preview it on your computer

You need Python 3. From this folder:

```sh
python -m http.server 8000
```

Then open http://localhost:8000. Opening `index.html` by double-clicking does not load the fonts in every browser.

## Add or update a guide

You need Python 3.10 or newer, Chrome, and Pillow (`pip install pillow`).

A guide is made somewhere else and copied in once it is finished. Never edit the copy here: change the original, then run the script again.

1. Pick a short lowercase address, such as `my-guide`. It can never change once it is published, because shared links would break.
2. Add the guide to `guides.json`:

   | Key | What to put |
   | --- | --- |
   | `address` | The folder name. |
   | `title`, `description` | Shown when the link is shared. Search results use the description too, but take their title from the page's own `<title>`. |
   | `preview_line` | One short line under the title in the preview picture. |
   | `art` | The picture to use there, such as `my-guide/img/hero.webp`. |
   | `art_position` | Optional. Which part of the art to keep, such as `50% 20%`. |
   | `preview_title` | Optional. The title in the preview picture, with `<br>` where the line should break. |
   | `edge` | Optional. Where the guide's text starts, so the bar at the top lines up with it. The default fits a page 1120 pixels wide with 16 pixels of padding. |

3. Run the script with the address and the finished page. It takes the `img/` and `media/` folders beside the page. If they are somewhere else, add the path of the folder that holds them at the end.

   ```sh
   python tools/add_guide.py my-guide path/to/finished/index.html
   ```

   It copies the guide in, adds the link preview tags and a bar that leads back to the front page, saves the page's Google fonts in `fonts/`, and makes `my-guide/preview.jpg`. If something is missing, it stops before it changes the site. If it saves a font family that is new here, add that font's license to `fonts/`.

   If other guides link to an older address of this one, put it in `docs/old-links.json`, such as `{"my-guide": "https://example.com/old-page"}`, before you run the script. Those links then lead to the copy here. That file is not in the repository.
4. A new guide also needs a place on the front page, in `index.html`:
   - **A stream or showcase:** copy one `<li>` in the `streams` list and put it in date order, newest first. The picture goes in `img/`, about 640 pixels wide.
   - **A guide in the staircase:** the steps go from shortest to longest. `step-1` is the narrowest and `step-3` is the full-width one with art.
5. Preview it on a computer and a phone, in light and dark.

The gold line at the top of the front page names a date. Update or remove it once that date has passed.

## Changing the link preview

The words and art in the front page's picture are at the top of `tools/preview.py`. A guide's are in `guides.json`. Then run one of these:

```sh
python tools/preview.py
python tools/preview.py my-guide
```

That only remakes the picture. The title and description beside it are in the `<head>` of `index.html` for the front page. For a guide, change them in `guides.json` and run `tools/add_guide.py` again.

Discord and other sites may show the old version for a while.

## Changing the icon

`assets/icon.svg` is the original. With the preview server running, export the other two sizes from Git Bash in a second window. Change the path if Chrome is installed somewhere else.

```sh
"/c/Program Files (x86)/Google/Chrome/Application/chrome.exe" --headless --hide-scrollbars \
  --force-device-scale-factor=1 --window-size=1024,1024 \
  "--screenshot=$(pwd -W)/icon.png" http://localhost:8000/assets/icon.svg
sleep 5  # Chrome returns before the picture is written
python -c "from PIL import Image; m = Image.open('icon.png').convert('RGB').crop((0, 0, 1024, 1024)); [m.resize((s, s), Image.LANCZOS).save(f'assets/{n}.png', optimize=True) for s, n in ((32, 'favicon-32'), (180, 'apple-touch-icon'))]"
rm icon.png
```

## Publishing

GitHub Pages serves this repository straight from the `main` branch, so every file here is public. In the repository settings: **Pages**, then **Deploy from a branch**, branch `main`, folder `/ (root)`. Changes appear a minute or two after they reach `main`.

## Credits

A fan project, not affiliated with Smilegate or Amazon Games. Lost Ark names and art belong to Smilegate. Barlow, Grenze, IBM Plex and Marcellus are used under the SIL Open Font License; the license texts are in `fonts/`.
