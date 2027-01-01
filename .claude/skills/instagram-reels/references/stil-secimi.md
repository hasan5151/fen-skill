# Stil seçimi: konu → çizim stili

Kullanıcı stil istediyse onu kullan. İstemediyse stili **konunun görüntüsü** belirler: ne hareket ediyor, ne ölçülüyor, hangi ölçekte? Numaralar `animation-styles` skill'indeki stillerdir (`.claude/skills/animation-styles/SKILL.md` §1).

- Stilin kodu kopyalanmaz; tekniği videonun `src/` klasöründe 9:16, Türkçe yazı ve sesten gelen zamanlamayla yeniden yazılır. Skill'in 5 saniyelik demlik hikâyesi, 4:5 oranı ve sessizliği alınmaz.
- Art arda gelen videolarda aynı stil tekrarlanmaz.
- 85 circuit-board kullanılmaz.
- Çöp adam (22) ve ayrıntılı insan yüzü çizilmez; insan gerekiyorsa `hoca-selin` ya da `cizgi-film`.

## Denenmiş eşleşmeler

| Konu | Stil | Nasıl |
|---|---|---|
| Katı, sıvı, gaz basıncı; kesitli deney düzeneği | 01 whiteboard | Açık tahta; çizgi `stroke-dashoffset` ile çizilir, renk kalem darbesiyle dolar. Kırmızı kuvvet/basınç, mavi sıvı, gri-mavi hava. Formülsüz. Delikli şişede yalnızca fışkırma gücü gösterilir; düşme uzaklığı deliğin yüksekliğine de bağlı olduğu için çizilmez |
| Elektriklenme, yük alışverişi | 51 sticker-explainer (`shared/remotion/sticker.tsx`) | Yük = çıkartma: artı mercan, eksi mavi; işaretler yazı değil SVG çubuk. Yalnızca eksi yük yer değiştirir. Duvar yalıtkandır: yük küçük kayar, akmaz |
| DNA yapısı, baz eşleşmesi | 58 brick-toy, 2D (`shared/remotion/brick.tsx`) | Eşleşme bağ çizgisiyle değil uç biçimiyle: A üçgen çıkıntı ↔ T üçgen oyuk, G yuvarlak çıkıntı ↔ C yuvarlak oyuk. Yanlış baz oturmaz. Okunuş `{de-ne-aa\|DNA}` |
| Kimyasal tepkime, kütlenin korunumu | 87 liquid-motion | Atom = damla; bağ incelip kopar, yenisi kurulur; atomlar sayılabilir kalır. Kapalı kapta terazi değişmez. Formül ve denklem yok |
| Düzgün çembersel hareket, vektörler | 84 hologram-hud, yalnızca 2D | Camgöbeği yörünge, sarı hız (teğet), pembe merkezcil ivme/kuvvet. İp kopunca cisim teğet boyunca gider |

## Başlangıç önerileri (henüz bu hatta denenmedi)

| Konu | Aday |
|---|---|
| Kuvvet diyagramı, basit makineler, ölçülü düzenek | 06 blueprint |
| Hareket grafikleri (konum-zaman, hız-zaman), fonksiyon | 52 math-diagram |
| Formül çıkarımı, tahtada çözüm | 02 chalkboard ya da 05 notepad-doodle (`shared/remotion/pen.tsx`) |
| Hücre, mitoz, mikroskobik dünya | 81 microscope |
| Işık, gölge, tutulma | 27 shadow-puppet |
| Kırılma, mercek, prizma | 59 glass-product (2D cam levha) |
| Mevsimler, Ay'ın evreleri, yörünge | `cizgi-film` + `shared/cizgi/mekanlar/Uzay.tsx` |
| Günlük nesneyle karşılaştırma (yoğunluk, yüzme, alan) | `kagit-kolaj` |
| Öğrencinin tipik hatası, kavram yanılgısı | `hoca-selin` |

Bir aday ilk kez kullanılacaksa önce tek kare render edip bak.
