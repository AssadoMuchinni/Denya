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
    ├── hero.jpg      the big photo at the top of Home
    ├── home/         1.jpg … 6.jpg   (the grid of 6 on Home)
    ├── book/         01.jpg … 23.jpg (+ thumbs/ = small copies for the grid)
    └── polaroids/    01.jpg … 05.jpg
```

## Which photo goes where

| Place on the site                         | File                                  |
|-------------------------------------------|---------------------------------------|
| Home – hero (top photo)                   | `images/hero.jpg`                     |
| Home – grid of 6                          | `images/home/1.jpg` … `6.jpg`         |
| Home – monochrome pair (left / right)     | `images/book/13.jpg` / `12.jpg`       |
| Home – polaroid that grows + button       | `images/polaroids/01.jpg`             |
| Book page – big viewer                    | `images/book/01.jpg` … `23.jpg`       |
| Book page – small thumbnails              | `images/book/thumbs/01.jpg` … `23.jpg`|
| Polaroids page                            | `images/polaroids/01.jpg` … `05.jpg`  |

## Changing a photo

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
4. Find the comment `GRID PHOTO 3` (for slot 3). On the line under it, change `images/home/3.jpg` to `images/home/IMG_4821.jpg`.
5. Tap **Commit changes**. The live site updates in about a minute.

Use JPG files. iPhone photos can be HEIC, which most browsers cannot show:
Settings → Camera → Formats → **Most Compatible** makes new photos JPG.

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
