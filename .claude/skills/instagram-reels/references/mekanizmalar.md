# 2D hareket kalıpları

Hepsi kare tabanlı React/SVG ya da Canvas 2D'dir. Varsayılan 2D'dir; 3D gerçekten gerekiyorsa `production.json` → `animation_dimension: "3d"`.

## Kuvvet ve hareket
- Konumu gerçek bağıntıdan hesapla (x = v·t, ½·g·t², r·cos ωt); göz kararı easing fiziksel hareketin yerine geçmez.
- Vektör, cisimle birlikte taşınır; uygulama noktası doğru, uzunluğu büyüklükle orantılıdır.
- İz bırak: eşit zaman aralıklı hayalet konumlar sürati gösterir.

## Sıvı, gaz, tanecik
- Sıvı düzeyi kapla birlikte doğru değişir: cisim battığında yükselir, hacim korunur.
- Tanecik sayısı çekim boyunca aynı kalır; katıda titreşir, sıvıda kayar, gazda uzaklaşır. Konumlar sabit tohumla üretilir.
- Bağıl büyüklük gerçek değilse bunu anlatımda ya da etikette belli et.

## Yük, devre, alan
- Yalnızca hareket eden şey hareket eder: elektriklenmede eksi yük. Aktarılan yük bir yerden eksilir, öbür yerde artar.
- Alan çizgisi ve akım yönü kaynaktan doğrulanır.

## Işık ve dalga
- Işın doğru çizgide gider; yansıma açısı geliş açısına eşit, kırılma Snell bağıntısıyla hesaplanır.
- Dalgada tanecik yerinde salınır, ilerleyen biçimdir; ikisini ayrı göster.

## Grafik ve ölçüm
- Grafik, yanındaki olayla aynı andan beslenir: cisim hareket ederken eğri çizilir.
- Sayaç ve terazi değeri olayın hesaplanan durumundan gelir; sonuç anlaşılacak kadar ekranda kalır.

## Canlı, hücre, döngü
- Parçalar eklem noktasından döner; yalnızca kaydırılan resim hareket sayılmaz.
- Ay evresi ışık/gölge maskesiyle gerçekten değişir; imkânsız evre çizilmez.

## Kamera ve yazı
- Yakınlaştırma vurgudur, tek eylem olamaz.
- Altyazı şemayla yarışmaz. `fade/slide/scale` yalnızca nesneyi tanıtmak içindir.

## SVG tuzakları
- Tam yatay ya da dikey `line` öğesine bozma filtresi verme: sınır kutusu sıfır kalınlıkta olduğu için çizgi kaybolur. Filtresiz çiz ya da ince `rect` kullan.
- Maske ve kırpmada `userSpaceOnUse` birimini seç.

## Yapma
Ekran görüntülü slayt gösterisi; yalnızca yazı animasyonu; dönen süs simgesi; her konuda aynı ortalanmış kart; uydurma veri.
