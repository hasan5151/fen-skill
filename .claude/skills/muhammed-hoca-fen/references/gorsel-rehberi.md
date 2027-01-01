# Görsel rehberi

Tüm görseller Python ile **düz vektör (SVG)** çizilir ve sayfaya gömülür. Hazır nesneler `scripts/shlib/cizim/nesneler.py`'de (fen nesneleri `fen.py`'de, grafik ve tablolar `grafikler.py`'de), temel araçlar `stil.py`'dedir.

## Fen sütunu: genişlik sınırı

LGS fen kitapçığı iki sütunludur; fasikül de öyledir (`duzen: "fen"`). **Sütuna sığan en geniş çizim ≈ 292 px**'tir (içerik 424 px ÷ 1,45). `derle` daha geniş görseli uyarır. Çözümler, sırayla:
1. çizimi daralt: parçaları `yan_yana` yerine alt alta diz, kap/blok sayısını azalt, `bosluk`'u küçült, etiketleri iki satıra böl;
2. görsel gerçekten geniş olmalıysa (12 aylık tablo, dört düzenek yan yana, şekilli şıklar) soruyu **tam sayfa** yap (`"tam_sayfa": true`): soru tam genişlikte ve sayfada tek başına durur, görsel ≈ 600 px'e kadar genişleyebilir.
Görsel hiçbir durumda küçültülmez.

## Fen nesneleri (`fen.py`)

| `cizim` | Parametreler (öntanımlılar) | Kullanım |
|---|---|---|
| `akis_semasi` | `kutular=[{id, metin, x, y, malzeme, cerceve}], oklar=[{a, b, no, egri, kesik, etiket}], boyut=13, en_fazla=130` | Besin ağı, madde döngüsü (numaralı oklar ①②), aşama/akış şeması, çaprazlama şeması. x, y kutu merkezi (px). |
| `besin_agi` | `canlilar=[{ad, kat, malzeme}], iliskiler=[(besin, tüketen)], kat_arasi=72, numarali=False` | Otomatik katmanlı besin ağı (üretici altta); harfli ağ (K, L, M …) için ad harf olur. |
| `ekoloji_piramidi` | `katlar=[alttan üste], gen=260, baslik` | Enerji / birey sayısı / biyolojik birikim piramidi |
| `sivi_kaplari` | `kaplar=[{bicim: dik\|genis_taban\|dar_taban, gen, yuk, sivi, sivi_malzeme, etiket, sivi_ad, olcerler=[{h, taraf: sol\|sag\|taban, deger}], noktalar=[{x, h, ad}], olcu}], bosluk=24, olcu=False` | Sıvı basıncı: yan yana kaplar, basınçölçerler, noktalar, "Yer (yatay)". Sıvılar: su, tuzlu_su, yag, zeytinyagi, alkol, civa, cozelti_mavi, renksiz, kirmizi, yesil, sari, pembe. |
| `katilar` | `cisimler=[{gen, yuk, der, malzeme, etiket, iz, ust=[…]}], zemin: kum\|sunger\|masa` | Katı basıncı: zemine gömülen (iz derinliği) bloklar, üst üste cisimler |
| `kaldirac` | `bolme=6, bolme_gen=36, destek, noktalar=["K",…], yukler=[{konum, etiket, asili}], kuvvetler=[{konum, yon, etiket}]` | Eşit bölmeli çubuk; destek üçgeni (asılı yükte dikmeli), harfler çubuğun üstünde |
| `makara_sistemi` | `tip: sabit\|hareketli\|palanga, yuk_etiketi="P", kuvvet_etiketi="F"` | Tavana bağlı makara düzenekleri |
| `egik_duzlem` | `taban=230, yukseklik=100, h_yazi="h", l_yazi="ℓ"` | Kutu, yüzeye paralel F, h ve ℓ ölçüleri |
| `cikrik` | `R_=70, r=22, R_yazi, r_yazi` | Çıkrığın yandan görünüşü (kol çemberi, silindir, ip, yük) |
| `disliler` | `disliler_=[{r, dis, etiket, yon: saat\|ters}]` | Birbirine geçmiş dişliler (ayrıntısız; program sınırı) |
| `dunya_gunes` | `tarih: "21 Haziran"\|"21 Aralık"\|"21 Mart"\|"23 Eylül", r=62, sehirler=[{ad, enlem, taraf}], gunes=False` | Yerküre kesiti, eğik eksen, Ekvator ve dönenceler, paralel ışınlar, gece yarısı gölgeli. Varsayılan sütuna sığar. |
| `yorunge` | `konumlar=(sol, üst, sağ, alt), etiketler, gen=290, yuk=200` | Dünya'nın Güneş çevresinde dört konumu (eksen yönü sabit; sol 21 Haziran) |
| `dna_modeli` | `dizi="ATGCAT", eslenik=None, isaretli=[(ilk, son, "Gen")], gizli=[(zincir, i)], zincir_adlari` | Renkli baz merdiveni; `eslenik=""` → tek zincir (eşlenme) |
| `nukleotit` | `baz="A", sembol={"fosfat": "★", "seker": "▲", "baz": "■"}` | Fosfat–şeker–baz modeli (sembollü sorular için) |
| `punnett` | `ebeveyn1="Mm", ebeveyn2="mm", gizli` | Punnett karesi (çözümde ya da soruda) |
| `soyagaci` | `bireyler=[{id, cins: e\|k, x, kusak, ozellik, etiket}], evlilikler, cocuklar, lejant` | Soyağacı (akraba evliliği soruları) |
| `periyodik_tablo` | `periyot=4, hucre=32, desen: otomatik\|yok, sinif={(p,g): …}, semboller={(p,g): "★"}, element_sembolu=False, numarali, sadece_bunlar, lejant=True` | 1A–8A periyodik tablo kesiti; metal/yarı metal/ametal/soy gaz **desenleri** ve lejant. Tuple anahtarlar için betik kullan. |
| `ph_cetveli` | `isaretler=[{ph, ad}], gen=252` | 0–14 renkli pH cetveli, Asit/Nötr/Baz |
| `beher`, `deney_tupu`, `isitici`, `termometre` | sıvı yüksekliği, sıvı türü, etiket, tıpa, katı | Deney malzemeleri; betikte `yerlestir` ile birleştir |
| `bitki`, `isik_kaynagi`, `cam_fanus` | boy, etiket | Fotosentez/solunum düzenekleri |
| `yuklu_kureler` | `kureler=[{etiket, yuk: notr\|+\|-\|kutuplu-sol+\|kutuplu-sol-, temas}], ip=True` | İple asılı ya da yalıtkan saplı iletken küreler, yük işaretleri |
| `yuklu_cubuk`, `elektroskop` | yük, etiket; `yapraklar: acik\|az_acik\|kapali` | Elektriklenme deneyleri |
| `zaman_grafigi` | `seriler=[{ad, noktalar: [[t, T], …]}], x_max, y_max, y_min, x_isaretler, y_isaretler, x_baslik, y_baslik` | Sürekli sıcaklık–zaman / basınç–zaman grafiği; eksende yalnız işaretli değerler, kesik çizgiler |

Yardımcılar (betiklerde): `ok(c, x1, y1, x2, y2)`, `yer_cizgisi(c, x1, x2, y)`, `tavan(c, x1, x2, y)`, `cok_satir(c, x, y, metin)`, `SIVI` renkleri.

Fen görsel dili (LGS'deki gibi): birden çok görsel "Şekil I / Şekil II", "1. düzenek", "I. aşama" diye adlandırılır; zemin "Yer (yatay)" yazısıyla, tavan taralı çizgiyle gösterilir; alet ve kaplar etiketlenir ("Basınçölçer", "Cam kap", "Nemli toprak"); kimyasal formüllerde Unicode alt simge (CO₂, O₂, H₂O).

## LGS standardı: ölçüler ve küçültme yasağı

Görseller LGS kitapçıklarındaki ölçüde çizilir ve **asla küçültülmez**. Fasikülde bir çizim pikseli yaklaşık **0,28 mm**'dir (çizim · 1,45 · 0,734 ölçek). LGS kitapçıklarından ölçülen değerler ve karşılıkları:

| Öğe | LGS kitapçığı (2019–2026) | En az (çizim px) | Önerilen |
|---|---|---|---|
| Kareli zeminde kare kenarı | 4–8 mm (çoğu 5–6,5 mm) | 16 | `hucre` 18–22 |
| Sütun/çizgi grafiği çizim alanı | en az ≈ 36 × 30 mm, çoğu 40–90 × 30–55 mm | 130 × 110 | 180–320 × 120–200 |
| Daire grafiği çapı | 38–56 mm (çoğu ≈ 40 mm) | r = 72 | r 72–90 |
| Grafik içi yazılar | 9–10 pt | 12 px | 12–14 px |
| Fen sütununda görsel genişliği | ≈ 82 mm sütun | — | ≤ 292 px |
| Şıkları grafik olan soruda her şık grafiği (2020-2) | ≈ 44 × 54 mm, eksen adı ve etiketleriyle | 160 × 190 | 2 × 2 dizilim |

- **Küçültme yok.** Görsel sütuna sığmıyorsa (genişlik > ≈ 292 px; tam sayfa soruda > ≈ 600 px) görseli ya da yazıyı küçültme; çizimi daralt ya da soruyu **tam sayfa** yap (`"tam_sayfa": true`). Yan yana dizilmiş parçalar genişliği aşıyorsa alt alta diz.
- Basım her küçülmeyi `[GORSEL]` ile raporlar; teslimde hiç `[GORSEL]` kalmamalıdır.
- **Grafiğin parçaları eksiksizdir:** y ekseninin adı (okun üstünde), x ekseninin adı, her sütunun/noktanın kategori etiketi, çok seride lejant. Fen grafiklerinde "Grafik: …" başlığı zorunlu değildir (LGS fen grafiklerinin çoğunda yoktur); birden çok grafik varsa "Grafik 1 / Grafik 2" ya da "I. Grafik" diye adlandırılır.
- **Yan yana görseller üstten hizalanır:** LGS'de (2019-15, 2021-17, 2023-12) yan yana duran tablo ve grafiklerin "Tablo:" / "Grafik:" başlıkları aynı satırdadır. `yan_yana` varsayılan olarak üstten hizalar (`"hiza": "ust"`); alttan hizalama kullanma.
- **Şıkları grafik olan sorular** (LGS 2020-2, örnek 2025-2026_1-04): dört grafik de tam boyutta, her biri kendi başlığı, eksen adları ve kategori etiketleriyle çizilir; 2 × 2 dizilir ve soru tam sayfa yapılır. Şıklar görseldeki etiketlerdir (I, II, III, IV ya da A–D yerine "I. grafik" gibi).
- LGS fen'de kullanılan grafikler: sıcaklık–zaman ve basınç–zaman çizgi grafikleri (`zaman_grafigi`), sayısız sütun grafikleri (iz derinliği, gölge boyu, biyolojik birikim; `lgs_sutun(..., zemin="isaretli", isaretler=[])`), yıllara göre değişim çizgi grafiği (CO₂), tablolar. Daire grafiği fen'de kullanılmaz.

## Stil kuralları

- **Dolgu:** açıktan koyuya dikey geçiş; ışık sol üstten gelir. Silindirlerde kenarlar koyu, orta parlaktır.
- **Kenar:** aynı rengin en koyu tonu, 1.3–1.6 px, yuvarlak köşe (rx 3–6).
- **Gölge:** nesnenin altında yumuşak oval (`c.golge(cx, cy, rx)`). Sert gölge kullanılmaz.
- **Renkler:** `MALZEME` tonları (mavi, yesil, turuncu, mor, sari, kirmizi, gri, kahve, krem, petrol, cam, pembe). Etiket ve kartlarda pasteller (mavi, seftali, nane, lila, sari, gri) kullanılır.
- **Metin:** Noto Sans, 12–15 px; **12 px'ten küçük yazı kullanma.** MEB düzeninde görseller 1,45 kat basılır; 12 px ≈ 9,5 pt olur (MEB kitapçıklarında 8–9 pt). Değerler kalın yazılır, açıklamalar gri. Kök için `c.metin(..., "7√3 dm")` yeterlidir; işaret otomatik çizilir.
- **Veri okunabilir verilir.** Ölçüler etikette yazar; öğrenci cetvelle ölçmeye çalışmaz. Ölçüler okunaklı oranlarla çizilir. Çizimin kendisi cevabı vermemeli (ör. çok yakın değerli direkler neredeyse eşit boyda çizilir).
- **İstisna — grafikler (LGS dili):** sütun ve çizgi grafiklerinde sütunun/noktanın yanına sayı **yazılmaz**. Değer ya kareli zeminden okunur (ölçek metinde verilir: bir değer ya da toplam) ya da y ekseninde yalnız gereken değerler kesik çizgiyle işaretlenir. Her grafiğin "Grafik: …" başlığı vardır; eksenler ok uçludur. `lgs_sutun`, `lgs_cizgi` kullan; ayrıntı `lgs-uslup.md` §4.
- **Sade tut.** Süs ve arka plan sahnesi olmaz; yalnız sorunun ihtiyaç duyduğu nesneler çizilir. Fen sütununda görsel için yaklaşık 292 px genişlik ve (metne göre) 250–420 px yükseklik vardır; daha büyük görsel gerekiyorsa soru tam sayfa yapılır, görsel küçültülmez.
- Gerekirse bağlama "Şekil ölçekli değildir." cümlesi eklenir.

## Hazır nesneler

| `cizim` | Parametreler (öntanımlılar) | Kullanım |
|---|---|---|
| `cetvel` | `bas=0, son=10, birim="cm", olcek=44, ince=False, cubuklar=[{bas, son, malzeme}], ortuler=[{bas, son, etiket}]` | Cetvel, üstünde çubuk ve örten kapaklar |
| `sayi_dogrusu` | `bas, son, adim=1, olcek=60, noktalar=[{deger, etiket, malzeme}], araliklar=[{bas, son, malzeme}]` | Sayı doğrusu, nokta ve aralık işaretleme |
| `izgara` | `satir, sutun, hucre=30, bolgeler=[{dikdortgen:[r0,c0,r1,c1] \| hucreler:[[r,c]…], malzeme}], etiketler=[{r, c, metin}]` | Birim kareli plan, boyalı bölgeler |
| `bolunmus_dikdortgen` | `parcalar=[{oran, malzeme, etiket}], gen=320, yuk=110, olculer=[{kenar: ust\|alt\|sol\|sag, metin, parca?}]` | Cam, tarla, halı, duvar; ölçü çizgileri |
| `seritler` | `seritler=[{bas, uzunluk, satir, malzeme, etiket}], olcek=40, olculer=[{bas, son, metin}], canli=False` | Kurdele/çıta/levha karşılaştırma, örtüşme |
| `raf` | `raflar=[[{adet, kalinlik, malzeme} \| {bos: true, etiket}]], genislik=420, kitap_yuk=78` | Kitaplık, kalınlık soruları |
| `deste` | `malzeme="mavi", gen=150, kat=16` | Kart destesi |
| `rulo` | `malzeme="mavi", cap=96` | Kurdele, kablo, kumaş topu |
| `makara` | `malzeme="mavi", gen=100, yuk=140` | İplik makarası |
| `karo_pano` | `desen=["MKMK", …], hucre=34, malzemeler={harf: malzeme}, kapak=[r0,c0,r1,c1], vurgu_cevre=False` | Vitray, karo, pano |
| `dokulu_alan` | `gen=140, yuk=140, doku="cim"\|"parke"\|"su"\|"cam", etiket=None` | Çim alanı, zemin, havuz, cam |
| `prizma` | `gen=120, yuk=70, der=60, malzeme="turuncu", etiketler={gen, yuk, der}` | Kutu, blok, hacim |
| `cokgen` | `noktalar=[[x,y]…], kose_etiketleri=[[i,"A"]], kenar_etiketleri=[[i,"√12 m"]], dik_acilar=[i], malzeme="nane"` | Üçgen, dörtgen, arsa (px koordinat) |
| `koordinat` | `xmin, xmax, ymin, ymax, birim=36, noktalar=[{x,y,etiket}], dogrular=[{m,b,malzeme}], dogru_parcalari=[{a,b}]` | Doğrusal denklem, eğim |
| `lgs_sutun` | `kategoriler, seriler, zemin="kareli"\|"isaretli"\|"olcekli", satir, ymax, adim, isaretler, hucre=16, sutun_gen=22, yuk=130, baslik, y_baslik, x_baslik, lejant, grup_bosluk, kat_dikey, gizli=[(seri, kat)]` | **LGS sütun grafiği** (tek/çok serili). Kareli zeminde değerler kare sayısıdır. Sütun üstünde sayı yok. |
| `lgs_cizgi` | `kategoriler, seriler, zemin="kareli"\|"isaretli"\|"olcekli", satir, ymax, isaretler, hucre=16, aralik=2, sutun_gen=44, yuk=130, baslik, y_baslik, x_baslik, lejant` | **LGS çizgi grafiği** (en çok 3 seri; daire/kare/üçgen işaretli) |
| `tablo` | `basliklar, satirlar, genislikler, boyut=14, baslik="Tablo: …", vurgu=[(r,c)], kapali=[(r,c)], kapali_yazi` | MEB tarzı tablo; kapatılmış hücreler (LGS 2024-19) |
| `torba` | `toplar=None, etiket, malzeme="yesil"` | `toplar=None` → LGS'deki gibi kapalı torba, etiket gövdede; `toplar=[("mavi", 3), …]` → toplar görünür |
| `top_kutusu` | `toplar, etiket, malzeme="cam"` | Ön yüzü saydam kutu, içinde toplar |
| `cark` | `dilimler=[{metin, malzeme, pay}], r=72, etiket` | Dilimli çark, sabit ibre |
| `kartlar` | `metinler, malzeme="krem", gen=46, yuk=60, ters=[i], alt_yazilar` | Yan yana kartlar; arkası dönük kartlar |
| `zar` | `deger, boyut=46` | Zar yüzü |
| `top_dizisi` | `toplar=[("mavi", 1, "3"), …], top_r=14` | Yan yana numaralı/renkli toplar |
| `etiketli_kutu` | `etiket, gen=92, yuk=72, der=26, malzeme="krem"` | LGS 2023-20'deki gibi ön yüzü etiketli kutu (I, II …) |
| `abakus` | `degerler=[4, 2, 3], basamaklar=None, boncuk_r=11, cubuk_yuk=150` | Abaküs (LGS 2023-5) |
| `boncuk_dizisi` | `dizi="MMMKK", renkler={"M": "mavi"}, r=14, devam=True` | İpe dizili harfli boncuklar (örnek 2025-2026_2-05) |
| `kare_serit` | `dizi="SKMYT", renkler, hucre=34, bos=0, devam=False` | Yan yana renkli kareler (LGS 2020-14, 2021-14) |
| `sutun_grafik` | `kategoriler, degerler, ymax, adim, eksen="", gen=380, yuk=220, deger_etiketi=False` | Eski, sayılı ölçekli sütun grafiği. LGS sorularında `lgs_sutun` kullan. |
| `daire_grafik` | `dilimler=[{ad, aci, malzeme, goster: "aci"\|"dik"\|None, aci_yazi?}], r=80, baslangic=-90, baslik=None, lejant=None` | Daire grafiği (LGS fen'de kullanılmaz) |
| `yan_yana` | `parcalar=[{cizim, args}…], bosluk=24` | Birden çok nesneyi yan yana dizer |

## Daire grafiği (`daire_grafik`) — fen'de kullanılmaz

LGS fen sorularında daire grafiği yoktur. Gerekirse MEB'in daire grafiği çizim düzenini uygular; açıları elle çizme.
- Dilimler saat 12'den (`baslangic=-90`) saat yönünde, `aci` değerleriyle orantılı çizilir; açıların toplamı 360 olmalıdır.
- `goster: "aci"` → merkezde ince yay ve yayın hemen dışında açı yazısı ("120°"; `aci_yazi` ile "2x" gibi başka bir metin).
- `goster: "dik"` → içinde nokta olan dik açı karesi (90°).
- `goster: None` → açı verilmez; öğrencinin bulacağı dilim budur.
- Yarıçaplar ve çember koyu çizgidir, dilimler pastel dolguludur. Yazılar birbirine, yaylara ve yarıçaplara binmez; dar dilimde açı yazısı dilim boyunca döner.
- Dilim adları dilimlere sığmazsa (uzun adlar, dar dilimler) hepsi sağdaki lejanta yazılır. `lejant=True` her zaman lejant kullanır; `lejant=False` sığmayan adı dairenin dışına yazar.
- Sütun grafiğiyle yan yana kullanırken betikte `c.yerlestir(daire_grafik(..., r=72, baslik="Grafik 2: ..."), x, 0)` yaz; `r=72` ile görsel ~185 px yüksekliğinde kalır.

## Özel çizim betiği

Hazır nesne yetmediğinde `gorseller/sNNN.py` yaz ve soruda `"gorsel": {"betik": "gorseller/sNNN.py"}` kullan. Betik bir `ciz()` fonksiyonu tanımlar ve `Cizim` döndürür:

```python
"""Soru 18: yan yana iki kare çim alanı."""
from shlib.cizim import *

def ciz():
    c = Cizim(420, 230, "cim2")              # genişlik, yükseklik, ad
    c.golge(210, 214, 190)                   # yumuşak gölge
    c.kutu(30, 60, 150, 150, "yesil")        # geçişli kutu (malzeme adı)
    c.etiket(105, 135, "50 m²", 15, "nane")  # pastel etiket
    c.metin(250, 40, "7√3 dm", 14, True)     # kök destekli metin (y = taban çizgisi)
    c.olcu_yatay(30, 180, 222, "5√2 m", ust=False)
    c.yol("M30 210 L180 210", kenar=R["mercan"], kalinlik=2.6)
    return c
```

`Cizim` araçları:
- **Şekiller:** `kutu`, `cizgi`, `yol`, `daire`, `golge`.
- **Yazı:** `metin`, `etiket`, `iki_satir_etiket`.
- **Ölçü:** `olcu_yatay`, `olcu_dikey`, `dik_aci`.
- **Geçişler:** `gecis(malzeme | [tonlar])`, `silindir_gecis`.
- **Başka bir çizimi gömme:** `yerlestir(alt_cizim, x, y, olcek)`.

`renk(ad, ton)` malzeme tonunu verir (0 açık … 3 kenar). Ek renkler `R["koyu"]`, `R["mercan"]` ve `R["sari"]`'dir.

Hazır nesnelerden birini betikte de çağırıp `yerlestir` ile birleştirebilirsin. Yeni bir nesne birden çok fasikülde gerekiyorsa `nesneler.py`'ye fonksiyon olarak ekle ve bu tabloya yaz.

## Görsel kontrol

`sh.py derle <proje>` ve ardından `sh.py bas <proje> --hedef gorseller` çalıştır, sonra `cikti/onizleme/gorseller_*.jpeg` dosyalarına bak. Sayfa, her görseli hücredeki gerçek genişliğiyle gösterir. Şunları kontrol et:
- etiketler okunuyor ve birbirinin üstüne binmiyor,
- değerler metinle tutarlı,
- çizim cevabı ele vermiyor,
- kenarlarda kesilme yok.
