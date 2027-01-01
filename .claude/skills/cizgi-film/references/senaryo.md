# Senaryo (çizgi film)

Biçim `work/narration.txt`: boş satır = yeni sahne, `# ` satırları yorum, `{söylenen|ekranda}` okunuş ayrımı.

```
# Pamuk: kütle çekimi (yorum satırı). Boş satır = yeni sahne.
Ay'da neden daha yükseğe zıplarız?

Pamuk evde zıplıyor ve hemen yere iniyor.

Aynı kedi bu kez Ay'da. Aynı güçle zıplıyor ama çok daha yükseğe çıkıyor.

Pamuk bağırıyor: "Hafifledim!"

Aslında kütlesi aynı. Ay onu daha zayıf çekiyor.
```

## Kurallar

- **İlk cümle başlığı söyler.** Türkçe Liam ≈ 2,3 kelime/sn; süreyi buna göre hesapla.
- **Omurga:** karakter bir şey dener → beklenmeyen sonuç → neden → karakter nedeni kullanarak başarır.
- Karakter yanlış düşünebilir (kavram yanılgısı), ama doğrusu aynı videoda olayla gösterilir ve anlatıcı söyler.
- Replik en çok ~10 kelime. Sahne 4–9 sn; uzun sahneyi böl. İlk olay açılıştan hemen sonra.
- **Sahne başına tek görünür olay**, kelimesiyle birlikte düşünülür: "zıplıyor" → zıplama o kelimede başlar.
- `her` sözcüğü, yorum çağrısı, videoda kaynak cümlesi ve sahne sayacı yok. Rakam ve birim okunuşla: `{üç metre|3 m}`.
- Kapanan parantezden sonra noktalama yok: `grep -nE '\}[,.:;?!]' work/narration.txt` boş dönmeli.
- Dizi devamında önceki bölüm tek cümleyle anılır; karakterin adı, görünüşü ve kişiliği değişmez.

## Onay için gösterim

```
1. açılış: "Ay'da neden daha yükseğe zıplarız?" · altında düz bir ay
2. oda · Görünen: Pamuk zıplar, hemen iner. Söylenen: "Pamuk evde zıplıyor…"
3. Ay yüzeyi · Görünen: aynı itiş, yaklaşık altı kat yükseklik, yavaş iniş. Söylenen: "Aynı kedi bu kez Ay'da…"
…
Toplam ≈ 30 sn · ≈ 320 karakter · kazanım: <kod ve metin>
```
