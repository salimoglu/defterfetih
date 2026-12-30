# Harita görsellerinin kaynağı

`img/diyar`, `img/yapi`, `img/tok-*` ve uygulama ikonları buradaki betiklerle üretildi. Oyun bunları çalıştırmaz; yalnız görsel değiştirmek için gerekir.

1. Blender 4.5 LTS: `blender -b --factory-startup -P make.py -- bahar,col,kis,gece ground alamut hall:fatih ...` (parça adları `make.py` içinde)
2. Manzara ve ikon: `blender -b --factory-startup -P scene.py -- bahar,col,kis,gece wti 1`
3. `node pack.js` çıktıyı kırpıp webp olarak `img/` altına koyar (Chrome gerekir) ve `atlas.txt` yazar; içindeki `ATLAS`, `HALLBOX`, `MASTS` tabloları `index.html`'e yapıştırılır.

`SPP` ortam değişkeni render kalitesidir (kullanılan: 160).
