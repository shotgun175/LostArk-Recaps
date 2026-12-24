# Lost Ark Recaps

Lost Ark streams, showcases and patch notes in plain English, for Global players. A plain static site: no framework, no build step, no tracking.

**Live site:** https://shotgun175.github.io/LostArk-Recaps/

Raid guides are a separate site: https://shotgun175.github.io/loa-guides/

## What is in here

| Path | What it is |
| --- | --- |
| `site/` | The website. Everything in it is live, and nothing outside it is. |
| `site/index.html`, `site/styles.css`, `site/img/` | The front page, its look for light and dark, and its pictures, plus the art for one guide's link preview. |
| `site/vallzee/`, `site/part2-summary/`, `site/kr-part2/`, `site/winter-2026/`, `site/on-air-1120/`, `site/on-air-1106/`, `site/on-air-1029/` | The guides. Each folder has an `index.html`, the picture shown when its link is shared, and the pictures and clips it uses. |
| `site/fonts/` | The fonts every page uses, with their licenses. Served from here, so no visitor data goes to a font service. |
| `site/assets/` | Tab and home screen icons, and the picture shown when the site's link is shared. |
| `tools/` | Two Python scripts, one that brings a guide in and one that makes link preview pictures, and `guides.json`, the list of guides they read. |
| `.github/` | The publishing step, and monthly updates for the actions it uses. |

## Preview it on your computer

You need Python 3. From this folder:

```sh
python -m http.server 8000 --directory site
```

Then open http://localhost:8000. Opening `site/index.html` by double-clicking does not load the fonts in every browser.

## Add or update a guide

You need Python 3.10 or newer, Chrome, and Pillow (`pip install pillow`).

A guide is made somewhere else and copied in once it is finished. Never edit the copy here: change the original, then run the script again.

1. Pick a short lowercase address, such as `my-guide`. It can never change once it is published, because shared links would break.
2. Add the guide to `tools/guides.json`:

   | Key | What to put |
   | --- | --- |
   | `address` | The folder name inside `site/`. |
   | `title`, `description` | Shown when the link is shared. Search results use the description too, but take their title from the page's own `<title>`. |
   | `preview_line` | One short line under the title in the preview picture. |
   | `art` | The picture to use there, by its path inside `site/`, such as `my-guide/img/hero.webp`. |
   | `art_position` | Optional. Which part of the art to keep, such as `50% 20%`. |
   | `preview_title` | Optional. The title in the preview picture, with `<br>` where the line should break. |
   | `edge` | Optional. Where the guide's text starts, so the bar at the top lines up with it. The default fits a page 1120 pixels wide with 16 pixels of padding. |

3. Run the script with the address and the finished page. It takes the `img/` and `media/` folders beside the page. If they are somewhere else, add the path of the folder that holds them at the end.

   ```sh
   python tools/add_guide.py my-guide path/to/finished/index.html
   ```

   It copies the guide in, adds the link preview tags and a bar that leads back to the front page, saves the page's Google fonts in `site/fonts/`, and makes `site/my-guide/preview.jpg`. If one of the guide's pictures or clips is missing, it stops before it replaces the guide. The preview picture is made last: if that step fails, fix the cause and run the script again. If it saves a font family that is new here, add that font's license to `site/fonts/`.

   If other guides link to an older address of this one, make a `docs` folder with a file named `old-links.json` in it, such as `{"my-guide": "https://example.com/old-page"}`, before you run the script. Those links then lead to the copy here. Git ignores that folder, so the file stays on your computer.
4. A new guide also needs a place on the front page, in `site/index.html`:
   - **A stream or showcase:** copy one `<li>` in the `streams` list and put it in date order, newest first. The picture goes in `site/img/`, about 640 pixels wide.
   - **A guide in the staircase:** the steps go from shortest to longest. `step-1` is the narrowest and `step-3` is the full-width one with art.
5. Preview it on a computer and a phone, in light and dark.

The gold line at the top of the front page names a date. Update or remove it once that date has passed.

## Changing the link preview

The words and art in the front page's picture are at the top of `tools/preview.py`. A guide's are in `tools/guides.json`. Then run one of these:

```sh
python tools/preview.py
python tools/preview.py my-guide
```

Both need Chrome and Pillow. If Chrome is not found, set `CHROME` to its full path. They only remake the picture. The title and description beside it are in the `<head>` of `site/index.html` for the front page. For a guide, change them in `tools/guides.json` and run `tools/add_guide.py` again.

Discord and other sites may show the old version for a while.

## Changing the icon

`site/assets/icon.svg` is the original. With the preview server running, export the other two sizes from Git Bash in a second window. Change the path if Chrome is installed somewhere else.

```sh
"/c/Program Files (x86)/Google/Chrome/Application/chrome.exe" --headless --hide-scrollbars \
  --force-device-scale-factor=1 --window-size=1024,1024 \
  "--screenshot=$(pwd -W)/icon.png" http://localhost:8000/assets/icon.svg
sleep 5  # Chrome returns before the picture is written
python -c "from PIL import Image; m = Image.open('icon.png').convert('RGB').crop((0, 0, 1024, 1024)); [m.resize((s, s), Image.LANCZOS).save(f'site/assets/{n}.png', optimize=True) for s, n in ((32, 'favicon-32'), (180, 'apple-touch-icon'))]"
rm icon.png
```

## Publishing

A change to `site/` that reaches `main` goes live by itself, usually within a minute or two. The step is `.github/workflows/publish.yml`: it uploads `site/` to GitHub Pages and nothing else. To publish again without a change, open **Actions**, then **Publish the site**, then **Run workflow**.

In a copy of this repository, first open **Settings**, then **Pages**, and set the source to **GitHub Actions**. In a fork, also open **Actions** and allow workflows to run. The site's address is written in the `<head>` of the front page and of every guide, and as `LIVE` in `tools/add_guide.py`: replace it in all of them.

Only `site/` is on the website, but every file in this repository is public.

## Credits

A fan project, not affiliated with Smilegate or Amazon Games. Lost Ark names and art belong to Smilegate. Barlow, Grenze, IBM Plex and Marcellus are used under the SIL Open Font License; the license texts are in `site/fonts/`.
