# Overlay transparan (dibuat Muse, bebas dipakai)

14 PNG transparan 1024×1024 (screen crack 1280×960), dibuat 2026-12-30 untuk menutup kekurangan bahan yang disebut 08:34 WIB: stiker lama kebanyakan JPG kotak.

| File | Momen pakai |
|---|---|
| 01-cartoon-explosion-boom.png | kill / ledakan / vine boom impact |
| 02-smoke-puff.png | karakter jatuh, knock, tabrakan |
| 03-dizzy-stars.png | pusing / kena bonk, di atas kepala |
| 04-sparks-burst.png | hitmarker, headshot, impact |
| 05-confetti-burst.png | team wipeout / menang |
| 06-lightning-bolt.png | kaget, damage besar |
| 07-screen-crack.png | kena tembak parah / HP sekarat (full frame 4:3) |
| 08-ink-splash.png | transisi wipe / layar kotor |
| 09-red-arrow.png | nunjuk musuh/item |
| 10-red-circle.png | lingkari musuh (gaya red circle meme) |
| 11-fire-flame.png | musuh/kuda terbakar, lagi on fire |
| 12-shockwave-ring.png | bass drop / boom |
| 13-comic-burst-kosong.png | alas teks punchline |
| 14-speed-lines.png | zoom dramatis / sus zoom |

Cara pakai di ffmpeg: overlay dengan scale + fade alpha (format=rgba,colorchannelmixer=aa=...), pop scale 0,55→1,05→1,0 mengikuti resep v2.
