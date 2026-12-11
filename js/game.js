// Sukigotchi: Suki, the little angel seal, as a virtual pet for VinyDesk.
// MIT License, (c) 2026 Hemobrutal, see LICENSE.txt.
//
// Everything VinyDesk gives a widget is used here, so this file is also an example:
//   vinydesk.on("theme")     night sky, the colour of the device and the language
//   vinydesk.on("settings")  what the user changes in the widget's settings
//   vinydesk.on("music")     she dances and says the song        (permission media.read)
//   vinydesk.on("sound")     she dances harder with the bass     (permission audio.levels)
//   vinydesk.on("pc")        she is hot when the PC works hard   (permission system.metrics)
//   fetch("folder/")         her radio plays your music          (permission files.folder)
//   fetch("https://…")       the weather of your city            (permission network.whitelist)
//   fetch("userdata/…")      her save, her diary and her photos  (no permission)
//   localStorage             a quick copy of her save            (no permission)

import { say, setLanguage } from "./text.js";

// --- VinyDesk -----------------------------------------------------------------------------------

// Outside VinyDesk (opened in a browser to try it) there is no bridge: she still works.
const bridge = window.vinydesk ?? { settings: {}, on() {} };
const DEFAULTS = {
  pet_name: "Suki",
  use_theme_color: true,
  shell_color: "#5d9df6",
  time_speed: "normal",
  sounds: true,
  volume: 60,
  city: "",
  music_bubble: true,
  night: "theme",
};
const settings = () => ({ ...DEFAULTS, ...(bridge.settings || {}) });
const petName = () => settings().pet_name.trim() || "Suki";

// --- Art -----------------------------------------------------------------------------------------

const load = (src) =>
  new Promise((resolve, reject) => {
    const image = new Image();
    image.onload = () => resolve(image);
    image.onerror = reject;
    image.src = src;
  });
const atlas = await fetch("sprites/atlas.json").then((reply) => reply.json());
const [sukiSheet, itemSheet, shellImage, tintImage] = await Promise.all(
  ["sprites/suki.png", "sprites/items.png", "sprites/device.png", "sprites/device_tint.png"].map(load),
);
const [FRAME_W, FRAME_H] = atlas.suki.frame;
// The device is drawn DEVICE_SCALE times bigger than its art, and everything on its screen
// at one pixel per pixel: the screen, like a real one, is finer than the shell.
const DEVICE_SCALE = atlas.device.scale;
const [SX, SY, SW, SH] = atlas.device.screen.map((value) => value * DEVICE_SCALE);
const BUTTONS = atlas.device.buttons.map((values) => values.map((value) => value * DEVICE_SCALE));
// One icon, and the bars of icons along the top and the bottom of the screen.
const ITEM = atlas.item;
const BAR = ITEM + 1;
// Where Suki stands on the screen: her feet a little over the bottom bar.
const SUKI_Y = SH - BAR - FRAME_H + 2;
const ICONS = ["food", "play", "bath", "sleep", "pet", "stats", "album", "radio"];
const GIFTS = ["gift_shell", "gift_star", "gift_ribbon", "gift_pearl", "gift_snow", "gift_feather"];
const COLOURS = {
  line: "#5a6a92",
  halo: "#bfe0ff",
  haloLine: "#8fb5e8",
  sky: "#8ec5ff",
  night: "#2b3566",
  snow: "#eef3fb",
};

const device = document.getElementById("device");
const pond = document.getElementById("pond");
const bubble = document.getElementById("bubble");
const caption = document.getElementById("caption");
const tip = document.getElementById("tip");
const radio = document.getElementById("radio");
const draw = device.getContext("2d");
const pondDraw = pond.getContext("2d");
draw.imageSmoothingEnabled = false;
pondDraw.imageSmoothingEnabled = false;
// What Suki says goes over the top of the screen, and the caption along its bottom.
// The device canvas is one pixel per pixel of the page (see css/style.css).
Object.assign(bubble.style, {
  left: `${SX + 3}px`,
  top: `${SY + BAR + 2}px`,
  width: `${SW - 6}px`,
});
Object.assign(caption.style, {
  left: `${SX}px`,
  top: `${SY + SH - BAR - 16}px`,
  width: `${SW}px`,
});

/** The face of the egg, in the chosen colour: its own pixels take the hue and keep their light. */
const trim = document.createElement("canvas");
trim.width = tintImage.width;
trim.height = tintImage.height;
function paintTrim() {
  const chosen = settings().use_theme_color ? theme.accent : settings().shell_color;
  const colour = /^#[0-9a-f]{6}$/i.test(chosen || "") ? chosen : DEFAULTS.shell_color;
  const paint = trim.getContext("2d");
  paint.clearRect(0, 0, trim.width, trim.height);
  paint.globalCompositeOperation = "source-over";
  paint.drawImage(tintImage, 0, 0);
  paint.globalCompositeOperation = "color";
  paint.fillStyle = colour;
  paint.fillRect(0, 0, trim.width, trim.height);
  paint.globalCompositeOperation = "destination-in";
  paint.drawImage(tintImage, 0, 0);
  paint.globalCompositeOperation = "source-over";
}

function item(name, x, y, target = draw) {
  const [ix, iy] = atlas.items[name];
  target.drawImage(itemSheet, ix, iy, ITEM, ITEM, Math.round(x), Math.round(y), ITEM, ITEM);
}

// Digits 3 x 5, for scores and counts.
const DIGITS = [
  "111101101101111", "010110010010111", "111001111100111", "111001111001111", "101101111001001",
  "111100111001111", "111100111101111", "111001001001001", "111101111101111", "111101111001111",
];
function number(value, x, y, colour, target = draw) {
  target.fillStyle = colour;
  [...String(value)].forEach((digit, place) => {
    [...DIGITS[digit]].forEach((on, pixel) => {
      if (on === "1") target.fillRect(x + place * 4 + (pixel % 3), y + Math.floor(pixel / 3), 1, 1);
    });
  });
}

// --- Her save ------------------------------------------------------------------------------------

const HOUR = 3_600_000;
const NEEDS = ["food", "joy", "clean", "energy"];
const SPEED = { relaxed: 0.5, normal: 1, fast: 3 };
// How much each need falls in an hour, awake and asleep.
const AWAKE = { food: 6, joy: 5, clean: 3, energy: 4 };
const ASLEEP = { food: 3, joy: 0, clean: 1, energy: -15 };
// Hours of good care to grow up.
const GROW = { baby: ["little", 24], little: ["grown", 72] };
const SAVE = "userdata/save.json";
const DIARY = "userdata/diary.json";
const ALBUM = "userdata/album/";

function fresh() {
  const now = Date.now();
  return {
    version: 1,
    born: now,
    last: now,
    needs: { food: 80, joy: 80, clean: 90, energy: 90 },
    care: 0,
    stage: "baby",
    asleep: false,
    gifts: {},
    nextGift: now + 2 * HOUR,
  };
}

async function readJson(url) {
  const reply = await fetch(url).catch(() => null);
  return reply?.ok ? reply.json().catch(() => null) : null;
}

/** Her save from her data folder, or from localStorage if that one is newer. */
async function loadSave() {
  let local = null;
  try {
    local = JSON.parse(localStorage.getItem("sukigotchi"));
  } catch {
    local = null;
  }
  const kept = await readJson(SAVE);
  return [kept, local]
    .filter((save) => save?.version === 1 && save.needs)
    .sort((a, b) => b.last - a.last)[0];
}

let saveTimer = 0;
function save() {
  const text = JSON.stringify(pet);
  localStorage.setItem("sukigotchi", text);
  clearTimeout(saveTimer);
  saveTimer = setTimeout(() => fetch(SAVE, { method: "PUT", body: text }).catch(() => null), 1500);
}

let diary = (await readJson(DIARY)) || [];
/** Something that happened, for her diary. */
function remember(what, extra = {}) {
  diary.push({ when: new Date().toISOString(), what, ...extra });
  diary = diary.slice(-200);
  fetch(DIARY, { method: "PUT", body: JSON.stringify(diary, null, 1) }).catch(() => null);
}

const loaded = await loadSave();
const pet = loaded || fresh();
const away = Date.now() - pet.last;

// --- Time ----------------------------------------------------------------------------------------

const clamp = (value) => Math.max(0, Math.min(100, value));

/** `ms` of her life go by: needs fall, she sleeps, grows and finds gifts. */
function pass(ms) {
  const hours = (Math.min(ms, 7 * 24 * HOUR) / HOUR) * (SPEED[settings().time_speed] ?? 1);
  const rates = pet.asleep ? ASLEEP : AWAKE;
  for (const need of NEEDS) pet.needs[need] = clamp(pet.needs[need] - rates[need] * hours);
  if (pet.asleep && pet.needs.energy >= 100) wake();
  const average = NEEDS.reduce((sum, need) => sum + pet.needs[need], 0) / NEEDS.length;
  if (average >= 50) pet.care += hours;
  const next = GROW[pet.stage];
  if (next && pet.care >= next[1]) {
    pet.stage = next[0];
    speak(say("grew"));
    act("happy", 2000);
    beep("gift");
    remember("grew", { stage: pet.stage });
  }
  if (Date.now() >= pet.nextGift && pet.needs.joy >= 60 && !pet.asleep) giveGift();
}

function giveGift() {
  const gift = GIFTS[Math.floor(Math.random() * GIFTS.length)];
  pet.gifts[gift] = (pet.gifts[gift] || 0) + 1;
  const speed = SPEED[settings().time_speed] ?? 1;
  pet.nextGift = Date.now() + ((3 + Math.random() * 3) * HOUR) / speed;
  sparkle(gift, 3);
  speak(say("gift"));
  beep("gift");
  remember("gift", { gift });
  save();
}

// --- What she says, sounds and little things around her ------------------------------------------

let bubbleTimer = 0;
function speak(text, ms = 3200) {
  bubble.textContent = text;
  bubble.hidden = false;
  clearTimeout(bubbleTimer);
  bubbleTimer = setTimeout(() => (bubble.hidden = true), ms);
}

let sound = null;
const TUNES = {
  click: [[880, 0.04]],
  eat: [[523, 0.08], [659, 0.08]],
  happy: [[523, 0.08], [659, 0.08], [784, 0.12]],
  sad: [[392, 0.15], [330, 0.2]],
  gift: [[784, 0.08], [988, 0.08], [1175, 0.16]],
  catch: [[1047, 0.05]],
  bath: [[660, 0.05], [880, 0.05], [990, 0.05]],
  photo: [[1319, 0.03], [1568, 0.05]],
};
/** A chiptune blip, made with WebAudio: the widget carries no sound files. */
function beep(tune) {
  const { sounds, volume } = settings();
  if (!sounds || volume <= 0) return;
  sound ??= new AudioContext();
  let at = sound.currentTime;
  for (const [pitch, length] of TUNES[tune]) {
    const wave = sound.createOscillator();
    const loud = sound.createGain();
    wave.type = "square";
    wave.frequency.value = pitch;
    loud.gain.setValueAtTime((volume / 100) * 0.12, at);
    loud.gain.exponentialRampToValueAtTime(0.001, at + length);
    wave.connect(loud).connect(sound.destination);
    wave.start(at);
    wave.stop(at + length);
    at += length * 0.9;
  }
}

/** Things that float around her for a moment: hearts, bubbles, notes, gifts. */
let floating = [];
function sparkle(name, count = 1, from = { x: 0, y: 0 }) {
  for (let index = 0; index < count; index += 1) {
    floating.push({
      name,
      x: suki.x + FRAME_W / 2 - ITEM / 2 + from.x + (Math.random() * 20 - 10),
      y: SUKI_Y + 8 + from.y + Math.random() * 6,
      vx: Math.random() * 0.4 - 0.2,
      vy: -0.25 - Math.random() * 0.25,
      until: Date.now() + 1500 + Math.random() * 800,
    });
  }
}

// --- What she is doing ---------------------------------------------------------------------------

const suki = { x: 12, target: 12, flipped: false, animation: "idle", since: 0, blinkAt: 0 };
let doing = null;
function act(animation, ms) {
  doing = { animation, until: Date.now() + ms };
}

let view = "home";
let cursor = 0;
let theme = { dark: false, accent: DEFAULTS.shell_color, locale: navigator.language };
let song = null;
let levels = null;
let pc = null;
let hotSince = 0;
let saidHot = 0;
let saidParcel = 0;
let weather = null;

const radioOn = () => !radio.paused;
const dancing = () => Boolean(song) || radioOn();
const hot = () => hotSince && Date.now() - hotSince > 5000;
const night = () => {
  const { night: choice } = settings();
  return choice === "always" || (choice === "theme" && theme.dark);
};

function chooseAnimation(now) {
  if (pet.asleep) return "sleep";
  if (doing && now < doing.until) return doing.animation;
  if (dancing()) return "dance";
  if (hot()) return "hot";
  if (pet.needs.clean < 30) return "dirty";
  if (Math.min(pet.needs.food, pet.needs.joy) < 25) return "sad";
  if (suki.x !== suki.target) return "walk";
  if (now >= suki.blinkAt) {
    if (now > suki.blinkAt + 250) suki.blinkAt = now + 2500 + Math.random() * 3500;
    else return "blink";
  }
  return "idle";
}

// --- The actions of the menu ---------------------------------------------------------------------

function sleeping() {
  speak(say("sleeping"));
  return pet.asleep;
}

function wake() {
  pet.asleep = false;
  speak(say("morning"));
  remember("woke");
}

const ACTIONS = {
  food() {
    if (sleeping()) return;
    if (pet.needs.food >= 95) {
      speak(say("full"));
      return;
    }
    pet.needs.food = clamp(pet.needs.food + 25);
    pet.needs.joy = clamp(pet.needs.joy + 3);
    act("eat", 2400);
    sparkle("fish", 1, { x: -10, y: 8 });
    speak(say("yum"));
    beep("eat");
  },
  play() {
    if (sleeping()) return;
    if (pet.needs.energy < 15) {
      speak(say("tired"));
      return;
    }
    startGame();
  },
  bath() {
    if (sleeping()) return;
    pet.needs.clean = 100;
    pet.needs.joy = clamp(pet.needs.joy + 5);
    act("bath", 3000);
    sparkle("bubble", 6);
    speak(say("bubbles"));
    beep("bath");
  },
  sleep() {
    if (pet.asleep) {
      wake();
    } else if (pet.needs.energy > 70) {
      speak(say("awake"));
    } else {
      pet.asleep = true;
      speak(say("night"));
      remember("slept");
    }
  },
  pet() {
    if (sleeping()) return;
    pet.needs.joy = clamp(pet.needs.joy + 8);
    act("love", 2000);
    sparkle("heart", 3);
    beep("happy");
  },
  stats() {
    view = "stats";
  },
  album() {
    view = "album";
    page = 0;
    readAlbum();
  },
  async radio() {
    view = "radio";
    const list = await songList();
    if (list.length === 0) speak(say("no_songs"), 5000);
    else if (!radioOn()) playTrack(track);
  },
};

function choose(index) {
  cursor = index;
  beep("click");
  if (view === "game") stopGame();
  ACTIONS[ICONS[index]]();
  save();
}

// --- The album: her gifts, and photos kept in userdata/album/ ------------------------------------

let page = 0;
let photos = [];
const photoImages = new Map();

async function readAlbum() {
  const list = (await readJson(ALBUM)) || [];
  photos = list
    .map(({ name }) => name)
    .filter((name) => /\.png$/i.test(name))
    .sort();
}

function photoImage(name) {
  if (!photoImages.has(name)) {
    const image = new Image();
    image.src = ALBUM + name.split("/").map(encodeURIComponent).join("/");
    photoImages.set(name, image);
  }
  return photoImages.get(name);
}

async function takePhoto() {
  const picture = document.createElement("canvas");
  picture.width = device.width * 2;
  picture.height = device.height * 2;
  const paint = picture.getContext("2d");
  paint.imageSmoothingEnabled = false;
  const was = view;
  view = "home";
  render(Date.now());
  paint.drawImage(device, 0, 0, picture.width, picture.height);
  view = was;
  const blob = await new Promise((resolve) => picture.toBlob(resolve, "image/png"));
  const name = `${new Date().toISOString().slice(0, 19).replace(/[:T]/g, "-")}.png`;
  const saved = await fetch(ALBUM + name, { method: "PUT", body: blob }).catch(() => null);
  if (saved?.ok) {
    beep("photo");
    speak(say("photo"));
    remember("photo", { name });
    await readAlbum();
    page = photos.indexOf(name) + 1;
  }
}

// --- The radio: the music of the folder the user chose -------------------------------------------

let songs = null;
let track = 0;

async function songList() {
  songs ??= await readJson("folder/").then((list) => (Array.isArray(list) ? list : []));
  return songs;
}

function playTrack(index) {
  if (!songs?.length) return;
  track = (index + songs.length) % songs.length;
  radio.src = `folder/${encodeURIComponent(songs[track])}`;
  radio.play().catch(() => null);
}
radio.addEventListener("ended", () => playTrack(track + 1));

const songName = () => (songs?.[track] || "").split("/").pop().replace(/\.[^.]+$/, "");

// --- The fish game -------------------------------------------------------------------------------

const GAME_MS = 30_000;
// Where Suki swims in the pond, and how far she goes.
const POND_SUKI_Y = pond.height - 8 - FRAME_H;
const POND_RIGHT = 120 - FRAME_W;
const game = { until: 0, score: 0, x: 37, things: [], nextThing: 0 };

function startGame() {
  view = "game";
  pond.hidden = false;
  Object.assign(game, { until: Date.now() + GAME_MS, score: 0, x: 37, things: [], nextThing: 0 });
  speak(say("game"));
}

function stopGame() {
  pond.hidden = true;
  view = "home";
  const { score } = game;
  pet.needs.joy = clamp(pet.needs.joy + Math.min(40, score * 3));
  pet.needs.energy = clamp(pet.needs.energy - 8);
  pet.needs.food = clamp(pet.needs.food - 4);
  act("happy", 2000);
  speak(say("over", { n: score }));
  beep("happy");
  remember("played", { score });
  if (score >= 10) setTimeout(giveGift, 2200);
  save();
}

function playGame(now) {
  if (now >= game.until) {
    stopGame();
    return;
  }
  if (now >= game.nextThing) {
    game.things.push({ name: Math.random() < 0.2 ? "star" : "fish", x: 4 + Math.random() * (120 - 8 - ITEM), y: -ITEM, vy: 0.8 + Math.random() * 0.8 });
    game.nextThing = now + 550 + Math.random() * 500;
  }
  // Her head, at the left of her frame, catches what falls.
  const catcher = { left: game.x + 4, right: game.x + 32, top: POND_SUKI_Y + 8, bottom: POND_SUKI_Y + 30 };
  game.things = game.things.filter((thing) => {
    thing.y += thing.vy;
    const cx = thing.x + ITEM / 2;
    const cy = thing.y + ITEM / 2;
    if (cx >= catcher.left && cx <= catcher.right && cy >= catcher.top && cy <= catcher.bottom) {
      game.score += thing.name === "star" ? 2 : 1;
      beep("catch");
      return false;
    }
    return thing.y < pond.height;
  });
}

function movePond(step) {
  game.x = Math.max(0, Math.min(POND_RIGHT, game.x + step));
}

pond.addEventListener("pointermove", (event) => {
  const box = pond.getBoundingClientRect();
  const x = ((event.clientX - box.left) / box.width) * pond.width;
  game.x = Math.max(0, Math.min(POND_RIGHT, Math.round(x - 15)));
});

// --- Buttons, clicks and keys --------------------------------------------------------------------

function press(button) {
  beep("click");
  if (view === "game") {
    if (button === 0) movePond(-8);
    else if (button === 1) movePond(8);
    else stopGame();
    return;
  }
  if (button === 2) {
    // Back.
    view = "home";
    bubble.hidden = true;
    return;
  }
  if (view === "home") {
    if (button === 0) cursor = (cursor + 1) % ICONS.length;
    else choose(cursor);
  } else if (view === "stats") {
    view = "home";
  } else if (view === "album") {
    if (button === 0) page = (page + 1) % (photos.length + 1);
    else takePhoto();
  } else if (view === "radio") {
    if (button === 0) playTrack(track + 1);
    else if (radioOn()) radio.pause();
    else ACTIONS.radio();
  }
}

device.addEventListener("click", (event) => {
  const box = device.getBoundingClientRect();
  const x = ((event.clientX - box.left) / box.width) * device.width;
  const y = ((event.clientY - box.top) / box.height) * device.height;
  const button = BUTTONS.findIndex(([bx, by, radius]) => Math.hypot(x - bx, y - by) <= radius + 3);
  if (button >= 0) {
    press(button);
    return;
  }
  // The icons along the top and the bottom of the screen.
  const top = y >= SY && y < SY + BAR;
  const bottom = y >= SY + SH - BAR && y < SY + SH;
  if (x >= SX && x < SX + SW && (top || bottom)) {
    choose(Math.min(3, Math.floor((x - SX) / (SW / 4))) + (bottom ? 4 : 0));
    return;
  }
  // Suki herself: a cuddle.
  const sx = SX + suki.x;
  const sy = SY + SUKI_Y;
  if (view === "home" && x >= sx + 4 && x <= sx + FRAME_W - 4 && y >= sy + 10 && y <= sy + FRAME_H - 2) choose(ICONS.indexOf("pet"));
});

// --- What each button does, after the pointer rests on it for 5 seconds -------------------------

const TIP_AFTER = 5000;
/** What the three buttons do now: ◀, ● and ▶. */
function tips() {
  if (view === "game") return ["tip_left", "tip_right", "tip_stop"];
  if (view === "album") return ["tip_next_photo", "tip_photo", "tip_back"];
  if (view === "radio") return ["tip_next_song", "tip_play", "tip_back"];
  if (view === "stats") return ["tip_back", "tip_back", "tip_back"];
  return ["tip_next_icon", "tip_use", "tip_back"];
}

let tipButton = -1;
let tipTimer = 0;
function hideTip() {
  clearTimeout(tipTimer);
  tipButton = -1;
  tip.hidden = true;
}
device.addEventListener("pointermove", (event) => {
  const box = device.getBoundingClientRect();
  const x = ((event.clientX - box.left) / box.width) * device.width;
  const y = ((event.clientY - box.top) / box.height) * device.height;
  const button = BUTTONS.findIndex(([bx, by, radius]) => Math.hypot(x - bx, y - by) <= radius + 3);
  if (button === tipButton) return;
  hideTip();
  if (button < 0) return;
  tipButton = button;
  tipTimer = setTimeout(() => {
    const [bx, by, radius] = BUTTONS[button];
    tip.textContent = say(tips()[button]);
    Object.assign(tip.style, { left: `${bx}px`, top: `${by - radius - 4}px` });
    tip.hidden = false;
  }, TIP_AFTER);
});
device.addEventListener("pointerleave", hideTip);
device.addEventListener("pointerdown", hideTip);

addEventListener("keydown", (event) => {
  const button = { ArrowLeft: 0, Enter: 1, " ": 1, Escape: 2, Backspace: 2 }[event.key];
  if (view === "game" && event.key === "ArrowRight") press(1);
  else if (button !== undefined) press(button);
});

// --- Drawing -------------------------------------------------------------------------------------

const STARS = Array.from({ length: 20 }, (_, index) => [(index * 37) % SW, BAR + 2 + ((index * 23) % (SH - 2 * BAR - 4))]);

function drawSky(now, target, width, height) {
  const dark = night() || pet.asleep;
  const gradient = target.createLinearGradient(0, 0, 0, height);
  gradient.addColorStop(0, dark ? COLOURS.night : "#cde6ff");
  gradient.addColorStop(1, dark ? "#4a5a9a" : "#ffffff");
  target.fillStyle = gradient;
  target.fillRect(0, 0, width, height);
  if (dark) {
    target.fillStyle = "#eef3fb";
    STARS.forEach(([x, y], index) => {
      if ((Math.floor(now / 700) + index) % 5) target.fillRect(x % width, y % height, 1, 1);
    });
  }
  // Rain or snow falling, from the weather of the user's city.
  if (weather === "rain" || weather === "snow") {
    target.fillStyle = weather === "rain" ? COLOURS.sky : "#ffffff";
    for (let index = 0; index < 18; index += 1) {
      const x = (index * 29 + now / (weather === "rain" ? 40 : 140)) % width;
      const y = (index * 17 + now / (weather === "rain" ? 25 : 90)) % height;
      target.fillRect(Math.floor(x), Math.floor(y), 1, weather === "rain" ? 2 : 1);
    }
  }
}

function frameOf(animation, now) {
  const stage = atlas.suki.stages[pet.stage] || atlas.suki.stages.baby;
  const strip = stage[animation] || stage.idle;
  if (suki.animation !== animation) {
    suki.animation = animation;
    suki.since = now;
  }
  let speed = strip.fps;
  if (animation === "dance" && levels) {
    // Faster with the bass: the first bands of the sound.
    const bass = levels.slice(0, 6).reduce((sum, level) => sum + level, 0) / 6;
    speed *= 1 + bass;
  }
  const step = Math.floor(((now - suki.since) / 1000) * speed);
  const frame = strip.loop ? step % strip.frames : Math.min(step, strip.frames - 1);
  return { sx: frame * FRAME_W, sy: strip.row * FRAME_H };
}

function drawSuki(target, now, x, y, animation) {
  const { sx, sy } = frameOf(animation, now);
  target.save();
  if (suki.flipped) {
    target.translate(x * 2 + FRAME_W, 0);
    target.scale(-1, 1);
  }
  target.drawImage(sukiSheet, sx, sy, FRAME_W, FRAME_H, x, y, FRAME_W, FRAME_H);
  target.restore();
}

function drawHome(now) {
  // A soft cloud floor.
  draw.fillStyle = night() || pet.asleep ? "#6b78b0" : "#ffffff";
  draw.fillRect(0, SH - BAR - 6, SW, 6);
  draw.fillRect(6, SH - BAR - 7, SW - 12, 1);
  drawSuki(draw, now, suki.x, SUKI_Y, chooseAnimation(now));
  if (pet.asleep) {
    item("zz", suki.x + 6 + Math.sin(now / 500) * 2, SUKI_Y + 2 + ((now / 120) % 6));
  }
  if (pc && pc.download > 2_000_000 && !pet.asleep) item("parcel", suki.x + FRAME_W - 8, SH - BAR - ITEM - 4);
}

function drawStats() {
  const rows = [["icon_food", "food"], ["icon_play", "joy"], ["icon_bath", "clean"], ["icon_sleep", "energy"]];
  rows.forEach(([icon, need], row) => {
    const y = BAR + 4 + row * 14;
    item(icon, 12, y);
    const full = Math.ceil(pet.needs[need] / 20);
    for (let heart = 0; heart < 5; heart += 1) item(heart < full ? "heart" : "heart_empty", 34 + heart * 16, y);
  });
}

function drawAlbum() {
  if (page === 0 || photos.length === 0) {
    GIFTS.forEach((gift, index) => {
      const x = 14 + (index % 3) * 42;
      const y = BAR + 8 + Math.floor(index / 3) * 22;
      const count = pet.gifts[gift] || 0;
      draw.globalAlpha = count ? 1 : 0.25;
      item(gift, x, y);
      draw.globalAlpha = 1;
      if (count) number(Math.min(count, 99), x + ITEM + 2, y + 4, COLOURS.line);
    });
    return;
  }
  const image = photoImage(photos[page - 1]);
  if (image.complete && image.naturalWidth) {
    const height = SH - 2 * BAR - 8;
    const width = Math.round((image.naturalWidth / image.naturalHeight) * height);
    draw.fillStyle = "#ffffff";
    draw.fillRect((SW - width) / 2 - 2, BAR + 2, width + 4, height + 4);
    draw.drawImage(image, (SW - width) / 2, BAR + 4, width, height);
  }
}

/** Where an icon is: four along the top of the screen and four along the bottom. */
const iconAt = (index) => ({ x: (index % 4) * (SW / 4), y: index < 4 ? 0 : SH - BAR });

function drawIcons() {
  draw.fillStyle = "rgba(255,255,255,0.75)";
  draw.fillRect(0, 0, SW, BAR);
  draw.fillRect(0, SH - BAR, SW, BAR);
  ICONS.forEach((icon, index) => {
    const { x, y } = iconAt(index);
    if (index === cursor) {
      draw.fillStyle = COLOURS.halo;
      draw.fillRect(Math.round(x), y, Math.round(SW / 4), BAR);
    }
    draw.globalAlpha = index === cursor ? 1 : 0.7;
    item(`icon_${icon}`, x + (SW / 4 - ITEM) / 2, y + 1);
    draw.globalAlpha = 1;
  });
  if (weather) item(weather, SW - ITEM - 1, BAR + 1);
}

function drawFloating(now) {
  floating = floating.filter((thing) => now < thing.until);
  for (const thing of floating) {
    thing.x += thing.vx;
    thing.y += thing.vy;
    item(thing.name, thing.x, thing.y);
  }
}

function drawButtons() {
  // ◀ choose, ● accept, ▶ back: little white marks on the three buttons.
  draw.fillStyle = "#ffffff";
  const [[ax, ay], [bx, by], [cx, cy]] = BUTTONS;
  for (let row = -3; row <= 3; row += 1) draw.fillRect(ax - 2 + Math.abs(row), ay + row, 4 - Math.abs(row), 1);
  draw.fillRect(bx - 2, by - 2, 4, 4);
  for (let row = -3; row <= 3; row += 1) draw.fillRect(cx - 1, cy + row, 4 - Math.abs(row), 1);
}

function setCaption(text) {
  caption.hidden = !text;
  caption.textContent = text || "";
  caption.classList.toggle("night", night() || pet.asleep);
}

function age() {
  const days = Math.floor((Date.now() - pet.born) / (24 * HOUR));
  return days === 1 ? say("day") : say("days", { n: days });
}

function render(now) {
  draw.clearRect(0, 0, device.width, device.height);
  draw.save();
  draw.translate(SX, SY);
  draw.beginPath();
  draw.rect(0, 0, SW, SH);
  draw.clip();
  drawSky(now, draw, SW, SH);
  if (view === "stats") drawStats();
  else if (view === "album") drawAlbum();
  else drawHome(now);
  drawFloating(now);
  drawIcons();
  draw.restore();
  draw.drawImage(shellImage, 0, 0, device.width, device.height);
  draw.drawImage(trim, 0, 0, device.width, device.height);
  drawButtons();
}

function renderPond(now) {
  pondDraw.clearRect(0, 0, pond.width, pond.height);
  const gradient = pondDraw.createLinearGradient(0, 0, 0, pond.height);
  gradient.addColorStop(0, "#eef3fb");
  gradient.addColorStop(1, COLOURS.sky);
  pondDraw.fillStyle = gradient;
  pondDraw.beginPath();
  pondDraw.roundRect(1, 1, pond.width - 2, pond.height - 2, 8);
  pondDraw.fill();
  pondDraw.strokeStyle = COLOURS.haloLine;
  pondDraw.lineWidth = 1;
  pondDraw.stroke();
  // Time left, as a bar along the top.
  const left = Math.max(0, (game.until - now) / GAME_MS);
  pondDraw.fillStyle = COLOURS.halo;
  pondDraw.fillRect(6, 4, pond.width - 12, 3);
  pondDraw.fillStyle = "#ff8fb1";
  pondDraw.fillRect(6, 4, Math.round((pond.width - 12) * left), 3);
  number(game.score, 6, 9, COLOURS.line, pondDraw);
  game.things.forEach((thing) => item(thing.name, thing.x, thing.y, pondDraw));
  // Waves at the bottom, and Suki on them.
  pondDraw.fillStyle = "#ffffff";
  for (let x = 2; x < pond.width - 2; x += 1) {
    const wave = Math.round(Math.sin((x + now / 120) / 4) * 1.5);
    pondDraw.fillRect(x, pond.height - 10 + wave, 1, 6 - wave);
  }
  const stage = atlas.suki.stages[pet.stage] || atlas.suki.stages.baby;
  const strip = stage.happy;
  const frame = Math.floor(now / 150) % strip.frames;
  pondDraw.drawImage(sukiSheet, frame * FRAME_W, strip.row * FRAME_H, FRAME_W, FRAME_H, game.x, POND_SUKI_Y, FRAME_W, FRAME_H);
}

// --- What VinyDesk tells her ---------------------------------------------------------------------

bridge.on("theme", (next) => {
  theme = { ...theme, ...(next || {}) };
  setLanguage(theme.locale);
  paintTrim();
});

let city = null;
bridge.on("settings", () => {
  paintTrim();
  radio.volume = (settings().volume / 100) * (pet.asleep ? 0.4 : 1);
  if (settings().city.trim() !== city) readWeather();
});

bridge.on("music", (next) => {
  const before = song?.title;
  song = next?.playing ? next : null;
  if (song && song.title && song.title !== before && settings().music_bubble && !pet.asleep) {
    speak(say("now", { song: [song.artist, song.title].filter(Boolean).join(" – ") }), 5000);
  }
});

bridge.on("sound", (next) => {
  levels = Array.isArray(next) ? next : null;
});

bridge.on("pc", (next) => {
  pc = next || null;
  const now = Date.now();
  if (pc?.cpu > 80) {
    hotSince ||= now;
    if (hot() && now - saidHot > 10 * 60_000 && !pet.asleep) {
      saidHot = now;
      speak(say("hot"));
    }
  } else {
    hotSince = 0;
  }
  if (pc?.download > 2_000_000 && now - saidParcel > 10 * 60_000 && !pet.asleep) {
    saidParcel = now;
    speak(say("parcel"));
  }
});

// --- The weather, from Open-Meteo (free, no key) -------------------------------------------------

function weatherOf(code) {
  if (code == null) return null;
  if ((code >= 71 && code <= 77) || code === 85 || code === 86) return "snow";
  if ((code >= 51 && code <= 67) || (code >= 80 && code <= 82) || code >= 95) return "rain";
  if (code >= 2) return "cloud";
  return "sun";
}

async function readWeather() {
  city = settings().city.trim();
  if (!city) {
    weather = null;
    return;
  }
  try {
    let place = JSON.parse(localStorage.getItem("place") || "null");
    if (place?.city !== city) {
      const found = await fetch(
        `https://geocoding-api.open-meteo.com/v1/search?name=${encodeURIComponent(city)}&count=1`,
      ).then((reply) => (reply.ok ? reply.json() : null));
      const first = found?.results?.[0];
      if (!first) {
        weather = null;
        return;
      }
      place = { city, latitude: first.latitude, longitude: first.longitude };
      localStorage.setItem("place", JSON.stringify(place));
    }
    const now = await fetch(
      `https://api.open-meteo.com/v1/forecast?latitude=${place.latitude}&longitude=${place.longitude}&current=weather_code`,
    ).then((reply) => (reply.ok ? reply.json() : null));
    const before = weather;
    weather = weatherOf(now?.current?.weather_code);
    if (weather && weather !== before && !pet.asleep) {
      // Seals love the cold and the water.
      if (weather === "snow" || weather === "rain") {
        pet.needs.joy = clamp(pet.needs.joy + 5);
        act("happy", 1600);
      }
      if (weather !== "cloud") speak(say(weather));
    }
  } catch {
    // No Internet, or the user said no: she lives without the weather.
    weather = null;
  }
}
setInterval(readWeather, 30 * 60_000);

// --- Her life ------------------------------------------------------------------------------------

paintTrim();
if (!loaded) {
  remember("born");
  speak(say("hello", { name: petName() }));
} else if (away > HOUR) {
  speak(say("back"));
}
pass(away);
pet.last = Date.now();
save();

let lastSave = Date.now();
setInterval(() => {
  const now = Date.now();
  pass(now - pet.last);
  pet.last = now;
  if (now - lastSave > 30_000) {
    lastSave = now;
    save();
  }
  // She wanders a little when she has nothing to do.
  if (view === "home" && !pet.asleep && !dancing() && suki.x === suki.target && Math.random() < 0.01) {
    suki.target = Math.floor(Math.random() * (SW - FRAME_W + 1));
  }
  if (suki.x !== suki.target && Math.floor(now / 83) % 2 === 0) {
    suki.flipped = suki.target > suki.x;
    suki.x += Math.sign(suki.target - suki.x);
  }
  if (dancing() && !pet.asleep && Math.random() < 0.04) sparkle("note");
  if (view === "game") {
    playGame(now);
    renderPond(now);
  }
  if (view === "radio") setCaption(songs?.length ? `♪ ${songName()}${radioOn() ? "" : " ⏸"}` : say("no_songs"));
  else if (view === "stats") setCaption(`${petName()} · ${say(pet.stage)} · ${age()}`);
  else if (view === "album") setCaption(page && photos.length ? say("photos", { n: page, total: photos.length }) : `${say("gifts")} · ${say("no_photos")}`);
  else if (view === "game") setCaption(say("score", { n: game.score }));
  else setCaption("");
  render(now);
}, 1000 / 12);

addEventListener("pagehide", () => localStorage.setItem("sukigotchi", JSON.stringify(pet)));
