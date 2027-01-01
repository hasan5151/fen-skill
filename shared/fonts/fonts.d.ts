// .ttf içe aktarımı için tip bildirimi (Remotion paketleyicisi .ttf dosyasını URL dizgesine çevirir).
declare module '*.ttf' {
  const url: string;
  export default url;
}
