# Telefonda okunabilirlik

Telefonda 1080 px'lik kare yaklaşık 360 px genişlikte görünür; 45 px'lik yazı 15 px'e iner. Yoğun şema küçültülmez, sadeleştirilir.

## Ölçüler

- Ana yazı **en az 64 px**, çoğunlukla 72–110 px. Destek etiketi **en az 42 px**, altyazı **en az 50 px**.
- Önemli içerik x 59–1015, y 182–1670 içinde. Alt 250–330 px ve sağ 140 px Instagram arayüzüyle örtülebilir.
- Ana olay karenin en az %12'sini kaplar.
- Aynı anda tek iddia, tek mekanizma.
- Formülde üs ve alt simge de 42 px sınırına uyar. Archivo Black'te ⁴–⁹ yoktur; üssü `tspan` ile yükseltilmiş rakam olarak yaz.
- Birim sayıya yapışık kalır (satır sonunda bölünmez); ondalık ayırıcı virgüldür.

## Denetim

1. Kontak sayfasına telefon boyutunda (360×640) bak: nesne ve değerler anlaşılıyor mu?
2. Altyazıyı yok say: eylem kendini anlatıyor mu?
3. Kontrast, Türkçe harfler, etiket çakışması, arayüz payı.
4. Ayrıntı küçük kalıyorsa bütün sahneyi değil o parçayı yakın çekime al.
5. Yazının gerçek boyutunu render'da ölç; `shots.json`'daki `font_px` ve `bbox` yalnızca beyandır ve gerçeği yazmalıdır.
