# Fen ve Fizik ders içeriği: ajan kuralları

Bu depo Fen Bilimleri (ortaokul) ve Fizik (lise) dersleri için video, fasikül ve karusel üreten skill'leri taşır. Öncelik sırası: kullanıcının o görevdeki açık isteği > bu dosya > skill'in kendi varsayılanları.

Kurulum: `python kur.py` (ayrıntı `README.md`). Kurulum eksikse kullanıcıya komut yazdırma: `python kur.py --kontrol` ile eksiği bul, kısaca haber ver ve gereken kurulumu kendin çalıştır (video işleri `kur.py`, hazır stiller `kur.py --stiller`). Fasikül skill'i kendi eksiklerini ilk kullanımda kendisi kurar. Kullanıcıdan yalnızca Python ya da Node.js yoksa ve ElevenLabs anahtarı gerekiyorsa bir şey istenir.

## Hangi iş, hangi skill

| İstek | Skill |
|---|---|
| Anlatımlı Reel, kısa ders videosu ("fen reelsi", "fizik reelsi", "… konusunu videoya çevir") | `instagram-reels`; çizim stili `.claude/skills/instagram-reels/references/stil-secimi.md` ile konuya göre seçilir |
| Belirli bir çizim stilinde kısa animasyon (tahta, mavi kopya, hologram…) | `animation-styles` |
| Karakterli hikâye, çizgi film bölümü | `cizgi-film` |
| Öğretmen-öğrenci konuşması, öğrencinin tipik hatasından yola çıkan soru | `hoca-selin` |
| Kâğıt kesme, kolaj, stop-motion görünüm | `kagit-kolaj` |
| 8. sınıf Fen soru fasikülü, yazılı provası, Instagram karuseli | `muhammed-hoca-fen` |

`animation-styles`, `cizgi-film`, `hoca-selin` ve `kagit-kolaj` görünümü belirler; anlatımlı Reel'de `instagram-reels` kuralları ve kapıları yine geçerlidir.

## Kapsam: müfredat

- İçerik, hedef sınıfın MEB kazanımlarının dışına çıkmaz. Kazanım ve sınırları senaryodan **önce** resmî programdan doğrulanır, kaynak `post.md`'ye yazılır. Nasıl: `.claude/skills/instagram-reels/references/mufredat.md`.
- Sınıf söylenmediyse: Fen = 8. sınıf. Fizikte sınıfı sor.
- Sayı, birim, formül, ok yönü ve grafik hesapla ya da kaynakla doğrulanır. Bilgiden emin değilsen kesin gerçek gibi yazma.

## Onay

- Konuyu ve başlığı kullanıcı verir; yazdıysa kesindir, yeniden sorulmaz. Süreyi ajan seçer (30–120 sn).
- **Ses üretilmeden önce tam senaryo metni ve karakter sayısı kullanıcıya gösterilir ve onay alınır** (ses isteği kredi harcar).
- Yeni karakter çizilecekse önce tek durağan kare onayı alınır.
- Referans video yalnızca biçim ve tempo içindir; cümleler, örnekler ve sıra özgün olur.

## Ses

- ElevenLabs, ses **Liam**, model **`eleven_v4`**. Ses denemesi ya da karşılaştırması yapılmaz. Tek istisna `hoca-selin`: Hoca = Liam, Selin = Jessica.
- Anahtar yalnızca `.env` → `ELEVENLABS_KEY`. Ajan `.env`'yi okumaz, yazdırmaz; anahtarı betikler kullanır. Kredi yetmezse dur ve söyle, başka sese ya da modele geçme.
- **`her` sözcüğü anlatımda, altyazıda, başlıkta, ekranda ve caption'da kullanılmaz** (Liam Türkçe okuyamıyor; `voice.py` isteği atmadan durur). "tüm", "bütün", "hepsi" kullan.
- Okunuş ayrımı: `{söylenen|ekranda}`, ör. `{yüz pascal|100 Pa}`. Kapanan parantezden hemen sonra noktalama gelmez; noktalamayı parantezin içine al.

## Ekran

- **Altyazı zorunlu**, konuşmaya kelime kelime hizalı.
- **Açılış:** her video başlığıyla başlar; 0. kare kapaktır, anlatımın ilk cümlesi başlığı söyler. Görünüm `brand/identity.json`'dan gelir (`TitleOpener`), kodda yeniden yazılmaz.
- **Yasak:** alt bilgi şeridi, sahne sayacı ("01/08"), videoda "…'e göre" türü kaynak cümlesi. Kaynaklar `post.md`'de durur.
- **Soru videosu:** soru ve şıklar açılıştan hemen sonra durağan ve tam görünür. Cevap baştan yazılmaz, işaretlenmez, söylenmez; çözümün sonunda gelir.
- Başlık yazısı en az 64 px, destek yazısı en az 42 px.

## Teslim

- Video gerçekten render edilmiş MP4'tür: `output/reel.mp4`, `output/captions.srt`, `post.md`.
- `post.md`: hazır Instagram metni (ilk satır kanca) ve **tam 5 hashtag**. "Yorumlara yaz" türü çağrı yalnızca kullanıcı isterse eklenir.
- Çalıştırılmayan adım çalıştırılmış gibi anlatılmaz; geçmeyen kapı ve yapılmayan izleme/dinleme açıkça yazılır.

## Komutlar

`P=Fen/<ad>` ya da `P=Fizik/<ad>`. Mac ve Linux'ta `python` yerine `python3` yaz:

```bash
python shared/new.py $P                                   # yeni video klasörü
python shared/run.py $P voice | align | plan              # ses (kredi!), kelime zamanı, çekim planı
python shared/run.py $P render [stills | frame 0,120 | preview]
python shared/run.py $P verify checks | asr               # kapılar; bağımsız Whisper kontrolü
```

`shared/` bütün videoların ortak altyapısıdır; tek bir video için değiştirilmez. Videoya özel sürüm gerekiyorsa aynı adlı dosya o videonun klasörüne konur, `run.py` önce onu çalıştırır. ffmpeg ve ffprobe `node_modules/` içindedir, diskte aranmaz. Skill klasörlerindeki betikler doğrudan çalıştırılacaksa `.venv` içindeki Python kullanılır (Windows `.venv/Scripts/python`, Mac ve Linux `.venv/bin/python`).
