// Python derleyicisinin (scripts/sh.py derle) ürettiği veri.json'un şekli.
export type Sik = {metin: string; deger?: unknown};

export type VeriKarti = {baslik: string; deger: string; renk?: string};

export type Madde = {harf: string; metin: string; puan: number; cevap?: string | null};
export type Adim = {metin: string; puan: number};

export type Soru = {
  no: number;
  bolum: number;
  tur: 'anahtar' | 'ikiz' | 'ozgun' | 'aday';
  ikiz_kaynak?: {yil: number; soru_no?: number; kitapcik?: string};
  zorluk: number; // 1..5 yıldız
  hedef_sn: number;
  bilgi?: string | null;
  baglam: string[]; // paragraflar
  gorsel?: {svg: string; gen: number; yuk: number; olcek?: number; max_yuk?: number} | null;
  veri_kartlari?: VeriKarti[] | null;
  baglam_sonra?: string[] | null;
  kok: string;
  siklar: Record<'A' | 'B' | 'C' | 'D', Sik>;
  sik_duzeni?: 1 | 2 | 4 | null;
  sik_basliklari?: string[] | null; // tablolu şıklar: sütun başlıkları; şık hücreleri ' | ' ile ayrılır
  dogru: 'A' | 'B' | 'C' | 'D';
  cozum: string[];
  hatalar: Partial<Record<'A' | 'B' | 'C' | 'D', string>>;
  tam_sayfa?: boolean; // soru tek başına bütün sayfayı kullanır (fen düzeninde: tam genişlik; görsel küçültülmez)
  // ---- yazılı biçimi (proje.format === 'yazili'); fasikülde boştur
  sira?: number; // kâğıt (senaryo) içindeki soru numarası
  puan?: number;
  kazanim?: string;
  maddeler?: Madde[] | null;
  cevap?: string | null;
  adimlar?: Adim[] | null; // puanlı çözüm adımları (dereceli puanlama)
  notlar?: string[] | null; // Sıfır Hata Notu: en çok puan kaybettiren hatalar
};

export type Bolum = {no: number; baslik: string; ilk: number; son: number; sayfa: number; cozum_sayfa?: number};

export type YaziliKazanim = {kod: string; ad: string; kisa?: string; konu: string; senaryo: number[]};
export type YaziliAyar = {
  sinav: string; // "1. DÖNEM 2. YAZILI"
  egitim_yili: string;
  sure_dk: number;
  toplam_puan: number;
  yonerge: string[];
  kaynak: string;
  kazanimlar: YaziliKazanim[];
  senaryo_goster?: boolean; // false: tek kâğıt; PDF ve karuselde senaryo geçmez
};

export type Sayfa =
  | {tip: 'kapak'}
  | {tip: 'icindekiler'}
  | {tip: 'senaryo_tablosu'; sayfa_no: number}
  | {tip: 'soru'; bolum: number; sorular: number[]; sayfa_no: number; ust?: boolean; tam?: boolean}
  | {tip: 'cozum'; bolum: number; sorular: number[]; sayfa_no: number}
  | {tip: 'cevap'; sayfa_no: number; bolumler: number[]};

export type Slayt =
  | {tip: 'kapak'}
  | {tip: 'tablo'}
  | {tip: 'soru'; bolum: number; sorular: number[]; ust?: boolean}
  | {tip: 'cozum'; bolum: number; sorular: number[]}
  | {tip: 'cta'};

export type Veri = {
  marka: any;
  proje: {
    konu: string;
    sinif: string;
    sinav: string;
    aday_yili: number;
    anahtar_kelime: string;
    soru_sayisi: number;
    dagilim: {anahtar: number; ikiz: number; ozgun: number; aday: number};
    ikiz_yillari?: string;
    bolumler: Bolum[];
    duzen?: 'fen' | 'meb' | 'dortlu'; // fen: iki sütun, sayfada 2 soru yan yana (LGS fen); meb: tek sütun, 2 soru alt alta; dortlu: 2×2
    format?: 'fasikul' | 'yazili'; // yazili: açık uçlu yazılı provası (senaryo = bölüm)
    yazili?: YaziliAyar | null;
  };
  sorular: Record<string, Soru>;
  fasikul: {sayfalar: Sayfa[]; toplam_sayfa: number};
  karusel: {slaytlar: Slayt[]; slayt_soru?: 1 | 2};
};
