# Instagram'a özgü işler: dağıtım, kanca, kapak, paylaşım paketi

Bunlar bu proje için çalışma sezgileridir, ölçülmüş platform gerçekleri değil. Instagram sınırları ve arayüzü değişir: bir sayıya (azami uzunluk, güvenli bölge, hashtag davranışı) güvenmeden önce güncel resmî Instagram yardım sayfalarına bak ve neyin doğrulanmadığını söyle. Sezgiyi garantili sonuç gibi sunma.

## Biçim ve güvenli bölge

- 1080×1920, 9:16, 30 fps, H.264/AAC; konuşma yaklaşık −15 LUFS'a normalleştirilir (`shared/pipeline/plan.py`, loudnorm).
- Profil adı, açıklama metni ve eylem düğmeleri altta ve sağ kenarda durur. Her önemli nesneyi ve tüm konuşma altyazılarını orta bölgede tut; şablon altyazıyı alttan ~330 px yukarı koyar. Üst şerit durum/geri arayüzüyle örtülebilir: yaklaşık üst 150 px'e kritik yazı koyma. Ayrıntılı pay ve boyutlar: `okunabilirlik.md`.
- Son kareleri masaüstü önizlemesinde değil, telefon boyutlu kontak sayfasında (`output/review`) kontrol et.

## Kanca (ilk 1,5 sn) ve izleyici tutma

- **Proje kuralı:** film video başlığıyla başlar, sabit açılış kimliğiyle (`brand/identity.json`). 0. kare kapak fotoğrafıdır: tam ve çok sade (başlık + tek küçük çizim). Anlatımın ilk cümlesi başlığı söyler. Kimlik yalnızca açılışa uygulanır.
- İlk 1,5 sn'de anlamsal olay (yayın kapısı b): görünür bir şey olur ya da bozulur; logo ya da fade değil.
- İlk cümle getiriyi ya da sorunu somut sözlerle söyler; selamlama ve kanal tanıtımı yok.
- Dünyayı veya kamera ölçeğini yalnızca fikir değiştiğinde ve birkaç saniyede bir değiştir; kesme için kesme anlamayı bozar (bkz. `yonetmenlik.md`).
- Sessiz izlemeye göre tasarla: konuşmayla hizalı altyazı tüm mesajı taşımalı.
- Gösterilebilir bir bitiş durumuyla bitir. Hikâyeye uyuyorsa son kare ilk kareyle kafiyeli olsun ki tekrar izleme sorunsuz aksın; sahte merak boşluğu ekleme.

## Kapak karesi

- Ana nesnenin büyük olduğu ve fikrin sessiz bir saniyede okunduğu kare. Zamanını `post.md`'ye yaz (açılış kimliğiyle bu hep 0. karedir).
- Kapak karesine altyazı öbeği koyma; ızgara kırpması kenarları kesebilir, özneyi ortada tut.

## Paylaşım metni ve hashtag

- Açıklamanın ilk satırı = kanca (tek cümle); "devamı" öncesi yalnızca ilk satır görünür.
- **Tam 5 hashtag** (proje kuralı): ders, sınıf, konu ve sınav (ör. #fenbilimleri #8sınıf #basınç #lgs #fendersi); alakasız trend etiketi yok.
- Her Reel, ajanın yazdığı hazır bir Instagram metniyle (`post.md` → Caption) teslim edilir; metin ve 5 etiket teslim mesajında da kopyalanabilir biçimde verilir.
- **Yorum çağrısı (CTA) yok:** videonun sonunda (görüntü ve ses), caption'da ya da sabitlenmiş yorumda "yorumlara yaz" türü çağrı konmaz; yalnızca kullanıcı isterse eklenir.
- Videoda kaynak cümlesi yok (proje kuralı); kaynak ve atıflar `post.md`'dedir.

## Video başına teslimatlar

`output/reel.mp4`, `output/captions.srt`, kapak karesi, `post.md` (caption, tam 5 hashtag, alt metin, kaynaklar).
