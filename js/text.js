// What Suki says, in each language. `{name}` is her name, `{n}` a number, `{song}` a song.

const TEXT = {
  en: {
    food: "Food", play: "Play", bath: "Bath", sleep: "Sleep", pet: "Cuddle", stats: "How she is",
    album: "Album", radio: "Radio",
    hello: "Hi! I'm {name}!", back: "You're back!", hungry: "I'm hungry…", yum: "Yum yum!",
    full: "I'm full!", bubbles: "Bubbles!", night: "Good night…", morning: "Good morning!",
    awake: "I'm not sleepy!", love: "♡", hot: "So hot…", snow: "Snow!", rain: "Rain!",
    sun: "Sunny day!", gift: "I brought you a gift!", grew: "I grew up!", game: "Catch the fish!",
    score: "Fish: {n}", over: "{n} fish!", parcel: "A parcel?", photo: "Say cheese!",
    no_songs: "No songs: choose a folder in the widget's menu", dirty: "I need a bath…",
    sad: "Play with me?", now: "♪ {song}", sleeping: "Zzz…", tired: "So sleepy…",
    baby: "baby", little: "little", grown: "grown", days: "{n} days", day: "1 day",
    gifts: "Gifts", photos: "Photo {n} of {total}", no_photos: "● takes a photo",
    tip_next_icon: "Next icon", tip_use: "Use it", tip_back: "Back", tip_left: "Swim left",
    tip_right: "Swim right", tip_stop: "Stop the game", tip_next_photo: "Next photo",
    tip_photo: "Take a photo", tip_next_song: "Next song", tip_play: "Play or pause",
  },
  es: {
    food: "Comer", play: "Jugar", bath: "Baño", sleep: "Dormir", pet: "Mimos", stats: "Cómo está",
    album: "Colección", radio: "Radio",
    hello: "¡Hola! ¡Soy {name}!", back: "¡Has vuelto!", hungry: "Tengo hambre…", yum: "¡Ñam ñam!",
    full: "¡Estoy llena!", bubbles: "¡Burbujas!", night: "Buenas noches…", morning: "¡Buenos días!",
    awake: "¡No tengo sueño!", love: "♡", hot: "¡Qué calor…!", snow: "¡Nieve!", rain: "¡Lluvia!",
    sun: "¡Qué sol!", gift: "¡Te traje un regalo!", grew: "¡He crecido!", game: "¡Atrapa los peces!",
    score: "Peces: {n}", over: "¡{n} peces!", parcel: "¿Un paquete?", photo: "¡Patata!",
    no_songs: "Sin canciones: elige una carpeta en el menú del widget", dirty: "Necesito un baño…",
    sad: "¿Jugamos?", now: "♪ {song}", sleeping: "Zzz…", tired: "Qué sueño…",
    baby: "bebé", little: "pequeña", grown: "mayor", days: "{n} días", day: "1 día",
    gifts: "Regalos", photos: "Foto {n} de {total}", no_photos: "● hace una foto",
    tip_next_icon: "Siguiente icono", tip_use: "Usar", tip_back: "Volver", tip_left: "Nadar a la izquierda",
    tip_right: "Nadar a la derecha", tip_stop: "Terminar el juego", tip_next_photo: "Siguiente foto",
    tip_photo: "Hacer una foto", tip_next_song: "Siguiente canción", tip_play: "Poner o pausar",
  },
  ja: {
    food: "ごはん", play: "あそぶ", bath: "おふろ", sleep: "ねる", pet: "なでる", stats: "ようす",
    album: "アルバム", radio: "ラジオ",
    hello: "こんにちは！{name}だよ！", back: "おかえり！", hungry: "おなかすいた…", yum: "もぐもぐ！",
    full: "おなかいっぱい！", bubbles: "あわあわ！", night: "おやすみ…", morning: "おはよう！",
    awake: "まだねむくない！", love: "♡", hot: "あつい…", snow: "ゆきだ！", rain: "あめだ！",
    sun: "いいてんき！", gift: "プレゼントだよ！", grew: "おおきくなった！", game: "さかなをキャッチ！",
    score: "さかな：{n}", over: "{n}ひき！", parcel: "こづつみ？", photo: "はい、チーズ！",
    no_songs: "曲がありません：ウィジェットのメニューでフォルダーを選んでね", dirty: "おふろに入りたい…",
    sad: "あそぼ？", now: "♪ {song}", sleeping: "Zzz…", tired: "ねむい…",
    baby: "あかちゃん", little: "こども", grown: "おとな", days: "{n}日", day: "1日",
    gifts: "プレゼント", photos: "しゃしん {n}/{total}", no_photos: "● でしゃしん",
    tip_next_icon: "つぎのアイコン", tip_use: "けってい", tip_back: "もどる", tip_left: "ひだりへおよぐ",
    tip_right: "みぎへおよぐ", tip_stop: "ゲームをやめる", tip_next_photo: "つぎのしゃしん",
    tip_photo: "しゃしんをとる", tip_next_song: "つぎの曲", tip_play: "さいせい／一時停止",
  },
};

let words = TEXT.en;

/** Chooses the language of VinyDesk, like `es-ES`, or English. */
export function setLanguage(locale) {
  const language = String(locale || "en").slice(0, 2).toLowerCase();
  words = TEXT[language] || TEXT.en;
}

/** A sentence, with its `{blanks}` filled. */
export function say(key, blanks = {}) {
  return (words[key] ?? TEXT.en[key] ?? key).replace(/\{(\w+)\}/g, (_, name) => blanks[name] ?? "");
}
