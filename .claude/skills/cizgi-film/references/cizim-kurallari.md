# Çizim kuralları (kalite çıtası)

Hedef: "çizgi film" gibi görünen, telefonda net okunan karakterler. Amatör görünen çöp adam / tek renk daire karakterler kabul edilmez. Başvuru: `shared/cizgi/karakterler/Pamuk.tsx` ve `shared/cizgi/mekanlar/Gece.tsx`; yeni çizimler en az bu kalitede olmalı.

## Görsel dil (varsayılan tarz: düz vektör çizgi film)

1. **Kalın koyu kontur**: 1080 genişlikte karakterlerde 7–8 px, küçük ayrıntıda 4–6 px; renk saf siyah değil, sıcak koyu (`#2a1a12`). `strokeLinejoin="round"`, `strokeLinecap="round"`.
2. **Düz dolgu + tek ton gölge**: her ana parçada (baş, gövde) bir koyu ton, `clipPath` içinde tek taraftan girer (Pamuk'ta sol taraf `tuyKoyu`). Gradyan yalnızca gökyüzü, cam, ışık için.
3. **Yüz okunur olmalı**: büyük gözler (göz bebeği + 2 beyaz parlama), yanak kızarıklığı, net burun/ağız. Telefonda yüz en az ~120 px genişlikte görünmeli.
4. **Silüet önce**: karakteri tek renge boyadığında da tanınmalı (kulak, kuyruk, şapka, kask gibi ayırt edici şekil).
5. **Sınırlı palet**: karakter başına 3–4 ana renk + kontur. Arka plan karakterden daha koyu ya da daha az doygun; karakter öne çıkar.
6. **Derinlik**: mekânda arka (gök/duvar), orta (karakter düzlemi), ön (yatak, kaya, battaniye) katmanları; ön katman karakterin önüne çizilir (`children` sonrası).
7. **Işık**: bir sıcak ışık kaynağı (lamba, ay ışığı) için yarı saydam `radialGradient` örtüsü sahneyi birleştirir.

## Bileşen yapısı

- Her karakter **ayrı bir bileşen**: `({ id, x, y, s, don, blink, agiz, bak, ...poz }) => <g>`. Taban noktası (ayakların altı) `x, y`'dir; böylece zemine kolay oturur.
- Hareket prop'larla gelir (kol açısı, kuyruk açısı, göz kapanması, ağız açıklığı); bileşen içinde zaman tutulmaz.
- `id` önekiyle benzersiz `clipPath`/`gradient` kimlikleri (aynı karede iki kopya olabilir).
- Mekân bileşeni `children` ile karakter katmanını alır ve `kamera` ({ z, x, y }) destekler (`Tuval`, `shared/cizgi/kit.tsx`). Zaman prop'u `g` (global saniye).
- Yeni karakter/mekân `shared/cizgi/karakterler/` ya da `shared/cizgi/mekanlar/` altına yazılır (sonraki bölümler aynı dosyayı içe aktarır) ve `shared/cizgi/seriler.json`'a kaydedilir. Tek bir videoya özgü sahne parçaları videonun `src/` klasöründe kalır.

## Fizik doğruluğu

- Düşme, sallanma, yörünge ve yüzme gerçek bağıntıdan hesaplanır; `pop` ve taşma yalnızca belirme içindir.
- Oranlar bilerek bozulduysa (Dünya-Ay uzaklığı, tanecik boyu) anlatımda ya da etikette belli edilir.
- Işık, gölge ve Ay evresi aynı Güneş yönünden hesaplanır.

## Hareket

- Her sahnede **en az bir anlamlı değişim** sese bağlı olmalı: `W[i]` anında başlayan kalkış, düşme, belirme, renk değişimi, kamera kayması. Sadece belirip kaybolma yetmez.
- Canlılık için sürekli küçük hareket: göz kırpma (`blink(g)`), kuyruk/saç sallanması (`Math.sin(g * 3) * 8`), yıldız parıltısı, nefes (`nefes(g)`, ölçek ±%1). Abartma.
- Konuşan karakter: `agiz={agiz(mouth, g, W[a] - 0.05, W[b + 1])}` (gerçek ses zarfı, `python shared/run.py $P mouth`). Konuşmayan karakter konuşana bakar (`bak`).
- Kamera: sahne boyunca yavaş yaklaşma (`z: mix(1, 1.12, lin(g, başlangıç, süre))`) ya da önemli anda kayma (`q(g, W[i])`). Her sahnede farklı kamera (yakın, geniş, takip).
- Kolaylaştırma: `q` (yumuşak), `pop` (hafif taşma, belirme), `lin`, `shake` — `shared/remotion/art.tsx`.

## Ekran yerleşimi (1080×1920)

- 0. kare + ilk ≈1,1 sn kimlik açılışıdır (`TitleOpener`); altındaki çizim tek, düz, kimlik paletiyle bir konu nesnesidir; karakter/maskot olamaz (`brand/identity.json` → `forbidden`). Çizgi film dünyası açılıştan sonra başlar.
- Altyazı bandı y ≈ 1440–1600 (şablon: alttan 330 px, en çok iki satır): karakterin yüzü ve sahnenin olayı bu bandın **üstünde** kalsın.
- y > 1600 Instagram arayüzüyle örtülür: yalnızca ön plan süsü.
- Önemli yazı ve olay x .055–.94, y .095–.87 içinde (storyboard lint). Kenarlardan 60 px içeride kal.
- Profil ızgarası kırpması y 450–1450: kapakta önemli her şey bu aralıkta (açılış bunu zaten sağlar).

## Kontrol listesi (görünüm onayından önce)

- [ ] `python shared/run.py $P render frame <n>` (ya da `stills`) karesini Read ile açtım; karakter net, yüz okunuyor.
- [ ] Kontur kalınlığı ve gölge Pamuk örneğiyle tutarlı.
- [ ] Altyazı bandı boş; açılış 0. karede tam.
- [ ] Sahnede sese bağlı en az bir değişim var.
