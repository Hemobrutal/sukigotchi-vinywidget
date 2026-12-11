# Sukigotchi

**English** · [Español](README.es.md)

![Sukigotchi: Suki, the little angel seal, inside her egg-shaped device](preview.png)

Suki, the little angel seal of [VinyDesk](https://github.com/Hemobrutal), as a pixel-art virtual pet for your desktop. She lives in a little egg with a halo and wings, like the classic handheld pets. Feed her, bathe her, play with her and send her to bed. She never dies: if you forget her, she just gets sad until you come back.

This repository is also an example. It uses everything a VinyDesk community widget can do: permissions, settings, the theme, the music, the PC, a music folder, the Internet, a data folder, a bigger page and translations. Read [`js/game.js`](js/game.js): each part is marked.

## How to play

The three buttons under the screen are **◀ choose**, **● accept** and **▶ back**. You can also click the icons on the screen directly, and click Suki to cuddle her. With the widget focused, the keys ←, Enter and Esc do the same.

| Icon | What it does |
| :--- | :--- |
| Fish | Feed her. |
| Ball | Play **Catch the fish**: a pond opens to the right of the device. Move Suki with the mouse (or ◀ ●) for 30 seconds. Stars are worth 2. |
| Drop | A bath with bubbles. |
| Moon | Send her to bed, or wake her up. She wakes up by herself when she has rested. |
| Heart | Cuddles. |
| Bars | How she is: food, joy, cleanliness and energy, in hearts; her name, her age and her stage. |
| Album | The gifts she brought you, and her photos. ● takes a photo. |
| Note | Her radio: plays the music of your folder. ◀ next song, ● play or pause. |

Her needs go down with time, even with the widget closed. With good care she grows: **baby → little → grown**. Now and then she brings you a gift.

## What she does with VinyDesk

| What | Permission | What Suki does |
| :--- | :--- | :--- |
| The theme | none | With a dark theme her sky turns to night. The device takes your accent colour, and she speaks your language (English, Spanish, Japanese). |
| The music that plays | `media.read` | She dances and says the song. |
| How loud each band sounds | `audio.levels` | She dances faster with the bass. |
| How hard your PC works | `system.metrics` | Over 80 % of processor she gets hot and says so. A big download brings a parcel. |
| A music folder | `files.folder` | Her radio plays it. |
| Background | `background` | The radio keeps playing with a game in front. |
| The Internet | `network.whitelist` | The weather of your city from [Open-Meteo](https://open-meteo.com/) (`api.open-meteo.com`, `geocoding-api.open-meteo.com`). She loves snow and rain. Only the name of your city is sent, and only if you write it in the settings. |

You can say no to each one when you install it: she still works, she just does not see that part.

When you install it, VinyDesk also asks about **64 MB** for her data folder (`web.storage_mb`): her photos are kept there. **Leave it at 50 MB** is fine too.

Because she can see the music *and* read the Internet, VinyDesk warns you that she could send the names of your songs. She does not: the only requests she makes are the two weather ones above, which you can read in [`js/game.js`](js/game.js). A widget with the Internet always stays behind the windows.

## Settings

In the Studio, in the widget's options → **Widget settings**:

| Setting | |
| :--- | :--- |
| Her name | "Suki" by default. |
| Paint the device in the VinyDesk accent | On: the colour of your theme. Off: the colour below. |
| Colour of the device | |
| How fast she needs you | Relaxed, Normal or Fast. |
| Sounds and Volume | Her little chiptune blips, made in the page (no sound files), and the volume of her radio. |
| Your city | For the weather. Empty: no weather, and nothing is asked online. |
| Say the song that plays | |
| Night sky | With the theme (dark), Always or Never. |

The settings show in the language of VinyDesk (English, Spanish or Japanese): the manifest carries their names in `name_i18n` and those of the options in `options_i18n`.

## Her data

In the Studio, ☰ on the widget's card → **Open data folder**:

- `save.json`: her life. A copy is also kept in the page's `localStorage`.
- `diary.json`: what has happened: when she was born, grew up, brought a gift…
- `album/`: her photos, as PNG.

An update of the widget never touches this folder. To start with a new Suki, remove the widget and install it again.

## Install it in VinyDesk

### From a link

1. Open the VinyDesk Studio and go to **Catalog**.
2. Press **Add widget** and paste this link:

   ```
   https://github.com/Hemobrutal/sukigotchi-vinywidget
   ```

3. Press **Install**. The Studio shows what she asks for: choose, and she appears on your desktop.

A widget installed from the link updates itself when a new Release comes out, unless you turn it off in its options.

### From the Release file

Download `sukigotchi.vinywidget` from the [latest Release](https://github.com/Hemobrutal/sukigotchi-vinywidget/releases/latest), then in **Catalog** press **Add widget** → **Choose file** (or drag the file onto the Studio).

## What is inside

| File | What it is |
| :--- | :--- |
| `manifest.json` | What the widget is, what it asks for and its settings. |
| `index.html`, `css/style.css` | The page. |
| `js/game.js` | Suki's life, the game and everything that talks to VinyDesk. |
| `js/text.js` | What she says, in English, Spanish and Japanese. |
| `art/` | The art, drawn big on a magenta background: Suki in 12 poses, the device and the icons. |
| `sprites/` | The pixel art the page uses, made from `art/`: `suki.png` (all her animations at 3 sizes), `items.png`, `device.png` and `device_tint.png` (the part that takes the colour of the accent), and `atlas.json`, where each one is. |
| `preview.png` | The picture of the Catalog. |
| `tools/sprites.py` | Turns `art/` into `sprites/`: it cuts each piece out of the magenta and shrinks it to real pixels. Change a picture in `art/` and run `python tools/sprites.py` (needs Pillow and NumPy). |
| `tools/pack.py` | Builds the `.vinywidget`. |

## Build it yourself

```
python tools/pack.py
```

It writes `dist/sukigotchi.vinywidget`: a ZIP without compression with `manifest.json` first. You can also make it in VinyDesk: **Create**, choose this folder, then **Create .vinywidget**. While you change it, **Try on the desktop** in **Create** reloads it each time you save a file.

## License

MIT License, Copyright (c) 2026 Hemobrutal: the code and the pixel art. See [`LICENSE.txt`](LICENSE.txt). Suki is the mascot of VinyDesk.

The weather comes from [Open-Meteo](https://open-meteo.com/), free for non-commercial use, under [CC BY 4.0](https://open-meteo.com/en/license).
