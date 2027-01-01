# Render sonrası inceleme ve yayın kapıları

Teknik testler sanatsal onay değildir. Depo kökünden çalıştırılan komutlar (`P=Fen/<ad>` ya da `Fizik/<ad>`, `S=.claude/skills/instagram-reels/scripts`):

```bash
python $S/validate_storyboard_v4.py $P/work/storyboard.json
python $S/validate_render.py $P/output/reel.mp4 --captions $P/work/captions.json
python $S/audit_audio.py $P/output/reel.mp4
python $S/audit_motion.py $P/output/reel.mp4
python $S/make_scene_review.py $P/output/reel.mp4 --storyboard $P/work/storyboard.json --out-dir $P/output/review
python $S/make_strip.py $P/output/reel.mp4 --storyboard $P/work/storyboard.json --out-dir $P/output/review
python $S/validate_editorial_review.py $P/output/review/editorial.json --video $P/output/reel.mp4
```

`python shared/run.py $P verify checks` hepsini çalıştırır ve bir kapı kalırsa ya da `editorial.json` yoksa sıfırdan farklı kodla çıkar; `verify asr` dışa aktarılan sesin bağımsız Whisper kontrolüdür.

## Betikler ne yapar, ne yapmaz

1. `validate_render.py`: boyut, codec, akışlar ve mümkünse altyazı sınırlarını denetler. ffprobe gerektirir. Sesin gerçekten konuşma içerdiğini ya da görselin kaliteli olduğunu kanıtlamaz.
2. `audit_audio.py`: sessizlikleri işaretler; anlatımda bilinçli duraklama olabilir ama tekrarlayan istenmeyen 1 sn+ sessizlik kusurdur. Ayrıca **teslim edilen MP4'ün** sesini EBU R128 ile ölçer (ffmpeg `ebur128=peak=true`): entegre LUFS, LRA ve true peak; AAC kodlaması tepeyi kaynak WAV'ın üstüne çıkarabildiği için ölçüm kaynakta değil çıktıda yapılır. -20…-13 LUFS dışı ya da -1 dBFS üstü tepe WARN'dır, FAIL değil. Kelimelerin doğru söylendiğini ya da miksin iyi olduğunu anlamaz.
3. `audit_motion.py`: durağan aralıkları işaretler; bağlamla yargılanmalı. Piksel düzeyinde hareketsizliği bulur, anlamsal hareketi değil; oyuncu hareketini arka plandan ayıramaz.
4. `make_scene_review.py`: dışa aktarılan MP4'ten her storyboard sahnesinin %12, %51 ve %86 noktalarından kareler alıp kontak sayfaları (JPG) ve **piksel farkı tanı metrikleri** (JSON) üretir. FFmpeg, ffprobe ve Pillow gerekir; yalnızca o render'a ait gerçek storyboard ile çalıştır. Storyboard'sız `--interval 7` kaba bir yardımdır, gerçek sahne sınırlarını bulmaz.
5. `make_strip.py`: kontak sayfasındaki üç karenin **arasında** ne olduğunu gösterir. Dışa aktarılan MP4'ten 15 fps'te 2 sn'lik ardışık kare şeridi (JPG, kare başına zaman + kare numarası); storyboard'la açılış ve her kesme için bir şerit (kesmeden 0,4 sn önce başlar, yeni çekimin ilk karesi renkli çerçeveli). Ajan okuyabildiği için yapışma/sıçrama, yarım kalmış durum, geç kesme gibi şeyler kare numarasıyla gösterilebilir. Tek bir an için `python shared/run.py $P strip <sn> [süre] [fps]`. Hareketin tam hızda iyi okunduğunu kanıtlamaz; kapı (h) için insan izlemesi yine şarttır.
6. `validate_editorial_review.py`: raporun yapısını ve `video` alanının gerçek bir MP4'e işaret ettiğini denetler; insan puanlarının doğruluğunu **değerlendiremez**.

## Zorunlu sonuçlar

- Medya dosyası var, geçerli kapsayıcı, boş değil.
- H.264 MP4, çözünürlük 1080×1920, 30 fps (kullanıcı başka biçim istemediyse).
- Görüntü akışı var; anlatım istenmişse ses akışı var.
- Video süresi storyboard ve sesle uyumlu; son cümle kesilmiyor.
- Altyazı JSON'unda kelime aralıkları sıralı; sıfırdan küçük ya da taşan zaman yok.
- Storyboard'da en az bir kavramı gerçekten hareket ettiren sahne hareket vuruşu var.

## Elle inceleme (gerçek render üzerinde)

İncelemeyi insan ya da gerçekten izleyip dinleyebilen bir inceleyici yapar; piksel farkından editoryal puan üretilmez.

1. **İzleme protokolü:** tüm videoyu önce sesli, sonra sessiz izle; sonra sahne başına ÖNCE/EYLEM/SONUÇ noktalarında duraklat. Sessizde aynı özne ve değişimi izleyebiliyor muyum? Seste görsel kanıt, fikir söylendiği anda mı gerçekleşiyor?
2. İlk 0–3 sn: ses başladı mı, somut hareket var mı, kanca yazısı doğru mu? Son 3 sn: doğal bitiş, ortadan kesilme ya da sahipsiz boşluk yok.
3. Her sahne için ilk, orta ve son kareyi incele: nesnenin *durumu* değişiyor mu? (Su düzeyi gerçekten yükseliyor mu, yoksa yalnızca ok mu beliriyor? Kuvvet oku cisimle birlikte dönüyor mu?)
4. En az iki 1–2 sn'lik aralığı gerçek video olarak izle; tek kare animasyon kalitesini göstermez.
5. Kontak sayfalarını telefon boyutunda aç; yazı duraklatmadan okunuyor mu? Kelimeler sahne dışına taşıyor mu, Türkçe karakterler/fontlar doğru mu, kritik grafikler Instagram arayüzü/altyazı alanında mı kalıyor? Her sahnede aynı "ortadaki metin büyür → kararır" motifi mi tekrarlanıyor?
6. **Ses + altyazı:** dışa aktarılan MP4'ün sesini dinle (yalnızca ses kaynağını değil); açılış, orta ve kapanıştaki altyazıları gerçek konuşmayla karşılaştır; bilimsel terimleri kontrol et (kütle ≠ ağırlık, ısı ≠ sıcaklık); müziğin konuşmayı bastırmadığını doğrula.
7. Teslim edilen MP4'ün incelenen kontak sayfaları ve sesle hâlâ eşleştiğini doğrula; kaynak kodu iddiaları render doğrulaması değildir.

Görsel olarak inceleyemiyor ya da kulakla kontrol edemiyorsan **UNVERIFIED** yaz; geçti deme. Yapılan ASR, zorunlu hizalama ve piksel farkı ölçümleri insanın izleme/dinleme onayı gibi sunulmaz.

## Editoryal puan kartı (0 = kalır, 1 = kısmî, 2 = güçlü)

`output/review/editorial.json`'a sahne sahne gerçek inceleme verisiyle yazılır (şablon: `assets/editorial.v4.example.json`). Zaman damgaları ve kanıt zorunludur; kendi kendine onay yok.

- `semantic_action`: oyuncu ilgili bir özelliği gerçekten değiştiriyor; yalnızca grup fade/scale değil.
- `variety`: bu çekim komşu çekimlere göre yeni bir bakış açısı/anlamlı mekân katıyor.
- `continuity`: dünya değişse bile anlamsal aktarım açık.
- `legibility`: telefon boyutunda gerekli yazı ve merkezî oyuncu okunuyor.
- `audio_sync`: görsel eylem ve altyazı, anlatılan anlamla çakışıyor.
- `art_direction`: şablon/kart geçidi değil, bilinçli görsel hiyerarşi.

`semantic_action`, `legibility` ve `audio_sync` için 2'den azı ya da başka herhangi bir 0, yayını engeller. Çözülmemiş kusur varken tam PASS iddia edilmez. Kullanıcının beğenmediği bir videonun yeni sürümü üretiliyorsa aynı senaryo/sesle eski/yeni kontak sayfalarını çıkarıp niteliksel farkı incele; yalnızca hareket sayısı ya da parlaklığa bakma.

## Yayın kapısı

(a) art arda üç benzer çekim yok, (b) ilk 1,5 sn'de anlamsal olay var, (c) her temel dönüşüm görünür biçimde çözülüyor, (d) olgular doğrulanabiliyor, (e) konuşma ve altyazı hizalı, (f) önemli ayrıntılar küçük arayüz yazısına gizlenmemiş, (g) videonun gösterilebilir bir bitiş durumu var, (h) çekim bazında editoryal inceleme güvenli öz-notlama değil kanıt/zaman damgası içeriyor. Teknik olarak geçerli bir MP4 tek başına başarı değildir.

## Referans videoyu ölçme

Referanslar bir katalogdur, şablon değil. `python $S/profile_reference.py referans.mp4 --out-dir <çıktı-klasörü>` `profile.json` ve `contact.jpg` üretir; klibin kendisine de bak. Hareket tahminleri kare farkı göstergeleridir ve kamera kaydırmasıyla yanıltılabilir; kesme adayları öneridir, sahne sınırı gerçeği değildir. Kullanıcının verdiği telifli kareleri/sesi çıktıya koyma.

## Hata sınıfları ve düzeltme

| Hata | Düzeltme |
|---|---|
| Video sessiz / yalnızca müzik | Gerçek TTS/ses dosyası üret ya da erişimin olmadığını açıkça bildir; eksik çıktıyı tamamlandı sayma |
| Hareket yalnızca zoom/fade | Sahne nesne durumları, hareket eden veri ve doğru neden-sonuç animasyonu ekle |
| Her sahne aynı yerleşim | Yeni mekân, ölçek, kamera, nesne ilişkisi ve tipografi düzeni tasarla |
| Altyazı sesin önünde/arkasında | Hizalamayı gerçek ses üzerinden güncelle, zaman damgalarını doğrula |
| Sayı, birim ya da ok yönü hatalı | Python ile hesapla, kaynaktan doğrula, kareyi yeniden render et |
| Kare düşmesi / kırık geçiş | Render parametrelerini, zaman çizelgesi örtüşmesini ve kaynak varlıkları düzelt |
| Kullanıcı kaynak videosunun kopyası | Referanstan yalnızca genel anlatım tekniğini al, özgün görsel/ses üret |
| Anlatım "battı" derken cisim hâlâ yüzüyor | Görsel olayı söylendiği kelimeye bağla |

Kesin ret örnekleri: her sahnenin bir başlık ve mikro şema olup yalnızca renklerinin farklı olması; A'dan B'ye giden çizginin hareket eden varlık ya da değişen sonuç taşımaması; anlamı çözmek için telefonda duraklatmak gereken küçük etiketler; anlatılan sonucun ekranda hiç görünmemesi; fiziksel olarak imkânsız hareket. Teknik olarak geçerli 1080×1920/30 fps bir video yine de tüm boyutlarda kalabilir.

## Son teslim

`output/reel.mp4` (gerçek, oynatılabilir), kapak karesi, `output/captions.srt`, `post.md`, ayrıca `work/storyboard.json`, `work/captions.json` ve render projesi. Otomatik test geçti diye "görsel QA geçti" denmez; takılınan test varsa açıkça raporlanır.
