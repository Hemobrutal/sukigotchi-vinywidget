# Sukigotchi

[English](README.md) · **Español**

![Sukigotchi: Suki, la foquita ángel, dentro de su aparato con forma de huevo](preview.png)

Suki, la foquita ángel de [VinyDesk](https://github.com/Hemobrutal), como mascota virtual en pixel art para tu escritorio. Vive en un huevecito con halo y alas, como las mascotas de bolsillo clásicas. Dale de comer, báñala, juega con ella y mándala a dormir. Nunca muere: si te olvidas de ella, se pone triste hasta que vuelves.

Este repositorio es también un ejemplo. Usa todo lo que puede hacer un widget de la comunidad de VinyDesk: permisos, ajustes, el tema, la música, el PC, una carpeta de música, Internet, una carpeta de datos, una página más grande y traducciones. Lee [`js/game.js`](js/game.js): cada parte está señalada.

## Cómo se juega

Los tres botones de debajo de la pantalla son **◀ elegir**, **● aceptar** y **▶ volver**. También puedes hacer clic directamente en los iconos de la pantalla, y en Suki para hacerle mimos. Con el widget seleccionado, las teclas ←, Intro y Esc hacen lo mismo.

| Icono | Qué hace |
| :--- | :--- |
| Pez | Darle de comer. |
| Pelota | Jugar a **Atrapa los peces**: se abre un estanque a la derecha del aparato. Mueve a Suki con el ratón (o con ◀ ●) durante 30 segundos. Las estrellas valen 2. |
| Gota | Un baño con burbujas. |
| Luna | Mandarla a dormir o despertarla. Se despierta sola cuando ha descansado. |
| Corazón | Mimos. |
| Barras | Cómo está: comida, alegría, limpieza y energía, en corazones; su nombre, su edad y su etapa. |
| Álbum | Los regalos que te ha traído y sus fotos. ● hace una foto. |
| Nota | Su radio: pone la música de tu carpeta. ◀ siguiente canción, ● poner o pausar. |

Sus necesidades bajan con el tiempo, también con el widget cerrado. Si la cuidas bien, crece: **bebé → pequeña → mayor**. De vez en cuando te trae un regalo.

## Qué hace con VinyDesk

| Qué | Permiso | Qué hace Suki |
| :--- | :--- | :--- |
| El tema | ninguno | Con un tema oscuro, su cielo se hace de noche. El aparato toma tu color de acento y habla tu idioma (español, inglés o japonés). |
| La música que suena | `media.read` | Baila y dice la canción. |
| Lo fuerte que suena cada franja | `audio.levels` | Baila más rápido con los graves. |
| Lo que trabaja tu PC | `system.metrics` | Con el procesador por encima del 80 % pasa calor y lo dice. Una descarga grande trae un paquete. |
| Una carpeta de música | `files.folder` | Su radio la pone. |
| Segundo plano | `background` | La radio sigue sonando con un juego delante. |
| Internet | `network.whitelist` | El tiempo de tu ciudad, de [Open-Meteo](https://open-meteo.com/) (`api.open-meteo.com` y `geocoding-api.open-meteo.com`). Le encantan la nieve y la lluvia. Solo se envía el nombre de tu ciudad, y solo si lo escribes en los ajustes. |

Al instalarla puedes decir que no a cada uno: sigue funcionando, solo que sin esa parte.

Al instalarla, VinyDesk también pregunta por **64 MB** para su carpeta de datos (`web.storage_mb`), donde se guardan sus fotos. **Dejarlo en 50 MB** también vale.

Como ve la música *y* lee de Internet, VinyDesk avisa de que podría enviar los nombres de tus canciones. No lo hace: solo pide las dos direcciones del tiempo de arriba, y puedes leerlas en [`js/game.js`](js/game.js). Un widget con Internet se queda siempre detrás de las ventanas.

## Ajustes

En el Studio, en las opciones del widget → **Ajustes del widget**:

| Ajuste | |
| :--- | :--- |
| Her name (su nombre) | «Suki» al empezar. |
| Paint the device in the VinyDesk accent (pintar el aparato con el acento) | Encendido: el color de tu tema. Apagado: el color de debajo. |
| Colour of the device (color del aparato) | |
| How fast she needs you (lo rápido que te necesita) | `relaxed` (tranquila), `normal` o `fast` (rápida). |
| Sounds y Volume (sonidos y volumen) | Sus pitidos chiptune, hechos en la página (sin archivos de sonido), y el volumen de su radio. |
| Your city (tu ciudad) | Para el tiempo. Vacío: sin tiempo, y no se pide nada a Internet. |
| Say the song that plays (decir la canción que suena) | |
| Night sky (cielo de noche) | `theme` (con el tema oscuro), `always` (siempre) o `never` (nunca). |

Los nombres de los ajustes están en inglés porque el manifiesto aún no los traduce.

## Sus datos

En el Studio, ☰ en la tarjeta del widget → **Abrir carpeta de datos**:

- `save.json`: su vida. También se guarda una copia en el `localStorage` de la página.
- `diary.json`: lo que ha pasado: cuándo nació, cuándo creció, qué regalos trajo…
- `album/`: sus fotos, en PNG.

Una actualización del widget nunca toca esta carpeta. Para empezar con una Suki nueva, quita el widget y vuelve a instalarlo.

## Instalarla en VinyDesk

### Desde un enlace

1. Abre el Studio de VinyDesk y ve a **Catálogo**.
2. Pulsa **Añadir widget** y pega este enlace:

   ```
   https://github.com/Hemobrutal/sukigotchi-vinywidget
   ```

3. Pulsa **Instalar**. El Studio enseña lo que pide: elige y aparece en tu escritorio.

Un widget instalado desde el enlace se actualiza solo cuando sale una Release nueva, salvo que lo apagues en sus opciones.

### Desde el archivo de la Release

Descarga `sukigotchi.vinywidget` de la [última Release](https://github.com/Hemobrutal/sukigotchi-vinywidget/releases/latest) y, en **Catálogo**, pulsa **Añadir widget** → **Elegir archivo** (o arrastra el archivo al Studio).

## Qué lleva

| Archivo | Qué es |
| :--- | :--- |
| `manifest.json` | Qué es el widget, qué pide y sus ajustes. |
| `index.html`, `css/style.css` | La página. |
| `js/game.js` | La vida de Suki, el juego y todo lo que habla con VinyDesk. |
| `js/text.js` | Lo que dice, en inglés, español y japonés. |
| `art/` | El arte, dibujado en grande sobre fondo magenta: Suki en 12 poses, el aparato y los iconos. |
| `sprites/` | El pixel art que usa la página, sacado de `art/`: `suki.png` (todas sus animaciones en 3 tamaños), `items.png`, `device.png` y `device_tint.png` (la parte que toma el color del acento), y `atlas.json`, que dice dónde está cada cosa. |
| `preview.png` | La imagen del Catálogo. |
| `tools/sprites.py` | Convierte `art/` en `sprites/`: recorta cada pieza del magenta y la reduce a píxeles reales. Cambia una imagen de `art/` y ejecuta `python tools/sprites.py` (necesita Pillow y NumPy). |
| `tools/pack.py` | Crea el `.vinywidget`. |

## Crearlo tú

```
python tools/pack.py
```

Escribe `dist/sukigotchi.vinywidget`: un ZIP sin comprimir con `manifest.json` primero. También puedes crearlo con VinyDesk: **Crear**, elige esta carpeta y pulsa **Crear .vinywidget**. Mientras lo cambias, **Probar en el escritorio** en **Crear** lo recarga cada vez que guardas un archivo.

## Licencia

Licencia MIT, Copyright (c) 2026 Hemobrutal: el código y el pixel art. Mira [`LICENSE.txt`](LICENSE.txt). Suki es la mascota de VinyDesk.

El tiempo viene de [Open-Meteo](https://open-meteo.com/), gratis para uso no comercial, con licencia [CC BY 4.0](https://open-meteo.com/en/license).
