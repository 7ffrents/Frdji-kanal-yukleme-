# Frdji kanal yukleme

Her gun 06:00 ve 18:00 (Istanbul) GitHub Actions calisir ve siradaki videolari @Frdji kanalina yukler.

## Klasorler

- `kuyruk/uzun/` : yatay uzun videolar (.mp4)
- `kuyruk/kisa/` : dikey kisa videolar (.mp4)
- `yuklendi/` : yuklenmis videolar (otomatik tasinir)

Her calismada her klasorden **ada gore ilk** video yuklenir. Sirayi belirlemek icin dosya adlarini `0001-...`, `0002-...` gibi numaralandir.

## Baslik ve aciklama

Videoyla ayni adli bir `.json` dosyasi koy, ornek `0001-ornek.json`:

```json
{"baslik": "Video basligi", "aciklama": "Aciklama #Shorts", "etiketler": ["beamng", "oyun"]}
```

JSON yoksa baslik dosya adi olur.

## Gerekli secret'lar (Settings > Secrets and variables > Actions)

- `FRDJI_CLIENT_ID`
- `FRDJI_CLIENT_SECRET`
- `FRDJI_REFRESH_TOKEN`

Kuyruk bosalirsa workflow hicbir sey yuklemez, hata vermez.
