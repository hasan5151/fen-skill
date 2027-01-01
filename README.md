# Fen ve Fizik skill'leri (Claude Code)

Fen Bilimleri ve lise Fizik dersleri için içerik üreten Claude Code skill'leri: anlatımlı 9:16 ders videoları, çizgi film, öğretmen-öğrenci diyaloğu, kâğıt kolaj, LGS tarzı fasikül ve Instagram karuseli. Görseller yapay zekâ modeliyle değil kodla çizilir.

## Skill'ler

| Skill | Ne üretir | Örnek istek |
|---|---|---|
| [`instagram-reels`](.claude/skills/instagram-reels/SKILL.md) | Seslendirmeli, altyazılı ders videosu (MP4) ve paylaşım metni. Diğer video skill'lerinin de temeli | "8. sınıf katı basıncı için fen reelsi hazırla" |
| [`animation-styles`](.claude/skills/animation-styles/SKILL.md) | 39 çizim stili: beyaz tahta, kara tahta, mavi kopya, mikroskop, hologram… | "Serbest düşmeyi blueprint stilinde anlat" |
| [`cizgi-film`](.claude/skills/cizgi-film/SKILL.md) | Kodla çizilmiş karakterli çizgi film bölümü | "Ay'ın evrelerini Pamuk'la çizgi film yap" |
| [`hoca-selin`](.claude/skills/hoca-selin/SKILL.md) | Tahta başında öğretmen-öğrenci konuşması, iki ses | "Kütle ve ağırlık farkını Hoca ve Selin anlatsın" |
| [`kagit-kolaj`](.claude/skills/kagit-kolaj/SKILL.md) | Kâğıt kesme görünümünde stop-motion video | "Buz neden yüzer, kâğıt kolaj olsun" |
| [`muhammed-hoca-fen`](.claude/skills/muhammed-hoca-fen/SKILL.md) | 8. sınıf Fen: çözümlü A4 fasikül, yazılı provası, 9 slaytlık karusel | "Basınç konusundan 20 soruluk fasikül" |

## Kurulum

Gerekenler: [Claude Code](https://claude.com/claude-code), [Python 3.10+](https://www.python.org/downloads/), [Node.js 22.12+](https://nodejs.org), Git. Kâğıt kolaj için ayrıca Edge ya da Chrome.

```bash
git clone https://github.com/hasan5151/fen-skill.git
cd fen-skill
python kur.py        # Windows
python3 kur.py       # Mac ve Linux
```

Mac'te Python ve Node yoksa: `brew install python node`. Sistemle gelen Python 3.9 eskidir, `kur.py` bunu söyler ve durur. Bu depodaki bütün `python …` komutları Mac'te `python3 …` diye yazılır.

`kur.py` Python paketlerini (`.venv`), Node paketlerini (Remotion, ffmpeg) ve altyazı hizalamasında kullanılan çevrimdışı Whisper modelini (yaklaşık 480 MB) kurar. Hepsi bu klasörün içine gelir.

Bu adımı atlasan da olur: Claude'a isteğini yazdığında eksik olanı kendisi kurar, yalnızca ilk iş daha uzun sürer. İsteğe bağlı komutlar:

| Komut | Ne zaman |
|---|---|
| `python kur.py --stiller` | `animation-styles` içindeki hazır stilleri doğrudan render edeceksen |
| `python kur.py --fasikul` | Fasikül motorunu ve LGS kitapçıklarını önceden indirmek istersen (yoksa ilk fasikülde kendiliğinden iner) |
| `python kur.py --kontrol` | Neyin kurulu, neyin eksik olduğunu görmek için |

**Ses anahtarı:** seslendirmeli videolar [ElevenLabs](https://elevenlabs.io) kullanır. Anahtarını `.env` dosyasındaki `ELEVENLABS_KEY=` satırına yaz; bu dosya git'e girmez. Fasikül, karusel ve sessiz animasyonlar anahtarsız çalışır.

## Kullanım

Claude Code'u bu klasörde aç; skill'ler `.claude/skills/` içinden kendiliğinden yüklenir. İsteğini yaz:

> 11. sınıf çembersel hareket için fizik reelsi hazırla

Claude önce kazanımı doğrular, senaryoyu yazar ve sesten önce onayını ister. Videolar `Fen/<ad>/` ya da `Fizik/<ad>/` klasöründe oluşur (git'e girmez); sonuç `output/reel.mp4`, paylaşım metni `post.md`'dir.

`muhammed-hoca-fen` tek başına da çalışır: klasörünü `~/.claude/skills/` altına kopyalarsan bütün projelerinde kullanılabilir. Diğer skill'ler `shared/` altyapısına dayandığı için bu depo klasöründe çalışır.

## Klasörler

| Klasör | İçerik |
|---|---|
| `.claude/skills/` | Skill'ler |
| `shared/` | Video skill'lerinin ortak altyapısı ([açıklama](shared/README.md)) |
| `brand/identity.json` | Videoların açılış ekranı: yazı tipi, renkler, yerleşim |
| `kur.py`, `requirements.txt`, `package.json` | Kurulum |
| [`AGENTS.md`](AGENTS.md) | Claude'un uyduğu kurallar |

`animation-styles` [deenukhan/animation-styles](https://github.com/deenukhan/animation-styles) deposundandır (MIT, metni skill klasöründe).
