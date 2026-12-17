# Denya — model portfolio website

A plain website: 3 HTML pages, 1 CSS file, 1 JavaScript file and the photos.
No build step, nothing to install. Double-click `index.html` to open it in your browser.

## What is in this folder

```
Denya-website/
├── index.html        Home: hero, 6 book photos, monochrome pair, polaroid teaser, contact
├── book.html         Book: large viewer + all photos (dark page)
├── polaroids.html    Polaroids: comp card with measurements + polaroids
├── css/style.css     All colours, fonts and layout (colours are at the top)
├── js/main.js        Menu, scroll effects, book viewer
└── images/
    ├── hero.webp     the big photo at the top of Home
    ├── home/         1.webp … 6.webp (grid of 6) + mono-left/right.webp
    ├── book/         01.webp … 23.webp (+ thumbs/ = small copies for the grid)
    └── polaroids/    01.webp … 08.webp
```

## Which photo goes where

| Place on the site                         | File                                  |
|-------------------------------------------|---------------------------------------|
| Home – hero (top photo)                   | `images/hero.webp` (phones) and `images/hero-wide-1920/2560/3840.webp` (computers, 16:9)                    |
| Home – grid of 6                          | `images/home/1.webp` … `6.webp`       |
| Home – monochrome pair (left / right)     | `images/home/mono-left.webp` / `mono-right.webp` |
| Home – Runway section                     | `images/home/runway.webp` (or a video, see below) |
| Home – polaroid that grows + button       | `images/polaroids/01.webp`            |
| Book page – big viewer                    | `images/book/01.webp` … `23.webp`     |
| Book page – small thumbnails              | `images/book/thumbs/01.webp` … `23.webp` |
| Polaroids page                            | `images/polaroids/01.webp` … `08.webp` |

## Changing a photo

Photos are saved as WebP (a newer format, about a third smaller than JPG). JPG files work too.

1. Export your new photo as JPG, at least 1366 × 2048 pixels (portrait).
2. Give it the exact name of the file it replaces, for example `07.jpg`.
3. Drop it into the right folder and replace the old file.
4. Refresh the page in your browser.

Adding a 24th book photo: put `24.jpg` in `images/book/`, then in `book.html`
copy the last `<button class="thumb" …>` line and change `23` to `24` in it (twice).

## Changing the 6 Home photos from your phone

Easiest: send the photos to Claude in the chat and say which slot (1–6).

Doing it yourself in the phone browser:
1. Open github.com/AssadoMuchinni/Denya/tree/main/images/home
2. Tap **Add file → Upload files**, pick the photo, tap **Commit changes**. Note its file name (e.g. `IMG_4821.jpg`).
3. Open `index.html` in the repository, tap the **pencil** (Edit).
4. Find the comment `GRID PHOTO 3` (for slot 3). On the line under it, change `images/home/3.webp` to `images/home/IMG_4821.jpg`.
5. Tap **Commit changes**. The live site updates in about a minute.

Use JPG files. iPhone photos can be HEIC, which most browsers cannot show:
Settings → Camera → Formats → **Most Compatible** makes new photos JPG.

## Adding the D&G runway video

1. On GitHub, open the folder `images/runway`, tap **Add file → Upload files**, and upload the video.
   Name it `dg-runway.mp4` (an .mp4 file plays on every phone and computer; keep it under about 20 MB so the page stays fast).
2. Open `index.html`, tap the pencil, and find the line that starts with `<!-- RUNWAY:`.
3. A few lines below it, replace the line `<img src="images/home/runway.webp" ...>` with the `<video ...>` line written inside that comment.
4. Commit. The video plays silently on a loop; visitors can turn the sound on with its controls.

To use a runway photo instead, upload it and change only the `src="..."` in that `<img>` line.

## Google and link previews

- `robots.txt` and `sitemap.xml` tell Google which pages exist. If you add a page, add a line for it in `sitemap.xml`.
- `images/meta/share.jpg` (1200×630) is the picture shown when the link is shared (WhatsApp, Instagram, iMessage). Replace it with a file of the same name and size to change it.
- Each page's Google title and description are the `<title>` and `<meta name="description">` lines at the top of the page.
- `favicon.ico`, `apple-touch-icon.png` and `images/meta/icon-*.png` are the icons (browser tab, iPhone home screen).

## Downloadable PDFs

- `downloads/Denya-Book.pdf`: cover, the 23 book photos (one per page), contact + measurements page.
- `downloads/Denya-Polaroids.pdf`: page 1 headshot comp card, pages 2–3 all eight polaroids (4 per page); measurements and contact on every page.
- They are linked from the Book page ("Download book PDF", under the name) and the Polaroids page ("Download polaroids & measurements").
- They are made from the site's photos by `tools/make_pdfs.py`. When you change book photos, polaroids or measurements, ask Claude to run it again, or upload new PDFs with the same names.

## Changing text

Open the `.html` file in any text editor (VS Code, TextEdit in plain-text mode) and change the words.
Measurements are in `polaroids.html`, in the table with `class="measures"`.
"Updated [Month Year]" is also there — fill it in.

## Publishing on GitHub Pages (no git commands)

1. Go to github.com → **New repository** → name it, e.g. `denya` → **Public** → **Create repository**.
2. On the new repository page click **uploading an existing file**.
3. Open the `Denya-website` folder in Finder, select **everything inside it**
   (index.html, book.html, polaroids.html, css, js, images, README.md) and drag it into the browser.
4. Click **Commit changes**.
5. Go to **Settings → Pages**. Under "Branch" choose **main** and **/ (root)** → **Save**.
6. After a minute the site is live at `https://YOUR-USERNAME.github.io/denya/`.

To update later: in the repository, open the folder (e.g. `images/book`), click **Add file → Upload files**,
drop the new photo with the same name, **Commit changes**. The site updates within a minute.
