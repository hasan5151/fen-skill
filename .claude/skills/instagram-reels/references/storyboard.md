# Senaryodan hareketli sahneye

Anlatılan **fiil** ekranda hangi nesneye ne yapıyor? Başlık ya da genel bir simge bu soruyu yanıtlamaz.

## Üç katman

1. **Metin:** `work/narration.txt`, duyulur cümleler.
2. **Anlam:** sahne başına tek öğrenme amacı, görünür eylem, sonuç.
3. **Zaman:** vurgulanacak kelimenin anı, çizim geçişleri, altyazı aralıkları.

`shots.json` çekimleri gerçek kelimelere bağlar; `plan` bunu `work/storyboard.json`'a (V4 şeması) çevirir. Gerçek bir örnek: `assets/storyboard.v4.example.json` ("Balon duvara neden yapışıyor?"). Biçimini al, hikâyesini ve paletini kopyalama.

## Çekim alanları

- `family`: `environment`, `macro`, `character_action`, `technical_mechanism`, `metaphor`, `comparison`, `payoff`, `transition_bridge`.
- `scale`: `wide`, `medium`, `close`, `extreme_close`, `top_down`. `world`: gerçek mekân, yalnızca renk değil.
- `before`, `action`, `after`: bağımsız çizilebilir üç durum.
- `reveal_frame`, `settle_frame`: çekimin kendi kare numaraları. Sonuç en az 12 kare durur.
- `focal_bbox`, `text_elements`: render'a bakılarak elle yazılır, gerçek boyutu anlatır.

## Vuruş örnekleri

**Katı basıncı**
- "Aynı ağırlık, daha küçük yüzeye binince daha derine batar." Aynı tuğla kumda bir kez yatık, bir kez dik durur; dik olan derine iner. İki tuğlayı yan yana koyup etiketlemek yetmez, batma görünmeli.
- "Kar ayakkabısı bu yüzden batmaz." Aynı ayak izi genişledikçe kardaki çukur sığlaşır.

**Düzgün çembersel hareket**
- "İp kopunca taş merkezden uzağa fırlamaz, teğet boyunca gider." Kuşbakışı; ip kopar, taş o andaki hız okunun doğrultusunda düz gider, yörünge izi geride kalır. Yanlış beklenti kesikli çizgiyle gösterilip silinir.

**Serbest düşme (hava direnci yok)**
- Eşit zaman aralıklarında konumlar hesaplanır (½·g·t²); izler gerçek oranla (1 : 4 : 9) açılır. Aralıklar göz kararı çizilmez.

## Kalite soruları

- Başlık ekranı çıkarılsa ana fikir yine görülüyor mu?
- Hareket kavramı mı açıklıyor, süs mü?
- Art arda iki sahnenin kompozisyonu farklı mı?
- Ekrandaki sayı, birim ve oran doğrulandı mı?
- Görsel olay, söylendiği anda mı gerçekleşiyor?
- Normal hızda okunup anlaşılıyor mu?

## Denetim

```bash
python .claude/skills/instagram-reels/scripts/validate_storyboard_v4.py Fen/<ad>/work/storyboard.json
```

Denetleyici yalnızca planın iddialarını görür, görüntüyü görmez.
