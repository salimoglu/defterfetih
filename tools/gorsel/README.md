# Harita görsellerinin kaynağı

`img/diyar`, `img/yapi`, `img/tok-*`, uygulama ikonları ve `img/logo.webp` buradaki betiklerle üretildi. Oyun bunları çalıştırmaz; yalnız görsel değiştirmek için gerekir.

1. Blender 4.5 LTS: `blender -b --factory-startup -P make.py -- bahar,col,kis,gece ground alamut hall:fatih ...` (parça adları `make.py` içinde)
2. Manzara: `blender -b --factory-startup -P scene.py -- bahar,col,kis,gece wti 1`
3. `node pack.js` çıktıyı kırpıp webp olarak `img/` altına koyar (Chrome gerekir) ve `atlas.txt` yazar; içindeki `ATLAS`, `HALLBOX`, `MASTS` tabloları `index.html`'e yapıştırılır.
4. Logo: `blender -b --factory-startup -P logo.py -- 2`, sonra `node ikon.js` (ikonlar, `favicon.png`, `img/logo.webp`). İkon değişirse manifest, `index.html` ve `sw.js` içindeki ikon `?v=` sayısı artar.

`SPP` ortam değişkeni render kalitesidir (kullanılan: 160).
