# Belirsizlik altında ölçüm ve geri bildirim

**Bir miktarı tahmin et** seçeneğinde sorunu açılır listeden seç. **Hiçbir şeyim yok, bana yol göster** örnek doldurur. Bu veriler öğretim amaçlıdır. Gerçek bir seriye örnekleri kaydetme. Ondalıklar noktayla, aynı satırdaki sayılar boşlukla ayrılır. Grup adlarında boşluk kullanma.

## Sorular ve sınırlar

| Soru | Yerel işlem | Sonucun sınırı |
|---|---|---|
| Şu an kaç tane var? | Görüş, tekrar, sınıf, zaman ve gizlenme koşulları | Beş yanıt da evet olursa kullanıcı beyanına bağlı tam sayım. Aksi halde yalnız gözlem. |
| Ne kadarı açıklanamıyor? | Başlangıç + eklenen − kalan − ayrılan sağlam − bilinen kayıp − alınan | Pozitif veya negatif farkın nedeni bilinmez. Akışlar aynı aralık ve birimde olmalı. |
| Birkaç ölçümden toplamı tahmin et | Grup ortalamaları × grup büyüklükleri | Yerine koymadan rastgele örnekleme ve bağımsız gruplar varsayılır. Yaklaşık iki standart hata küçük örneklerde yanıltabilir. Tek örnekle varyans bilinmez. |
| Görünmeyenleri hesaba kat | Gözlenen / görülme oranı | Ters oran sınırları yalnız görünürlük belirsizliğini taşır. Sıfır gözlem yokluk kanıtı değildir. |
| Yarın ne olabilir? | Ayrık olasılıklar, beklenen değer, modlar, en kötü sonuç, eşiği aşma | Olasılıklar toplamı 1 olmalı. Eşiğe eşit sonuç aşım sayılmaz. |
| Ortak bir olay riski nasıl değiştirir? | 10.000 Monte Carlo tekrarı, sabit tohum 42 | Her turda ortak olay ve grup başına iki eş olasılıklı çarpandan biri seçilir. Birim riski × olay × grup çarpanı en fazla 1 olabilir. Gösterilen orta %90, simülasyon dağılımıdır. |
| Koşullar zararı nasıl etkiler? | Ölçüm × katsayı toplamı | Katsayıları kullanıcı verir. Örnekte 240, 10 cm × 24 saat anlamına gelir. Etkileşimler ayrıca girilir. |
| Hangisi daha olası? | Ön olasılık × gözlem olabilirliği, ardından normalleştirme | Bir sınıfın kesinleştiği anlamına gelmez. |
| Kaç farklı tür olabilir? | Gözlenen türler ve düzeltilmiş Chao1 | Seyrek türler için örnekleme duyarlıdır. Güvenilir bir üst sınır çıkarılmaz. |

Örnekleme önerisi önce varyansı bilinmeyen gruba yönelir. Diğer gruplar, bir ek gözlemin toplam tahmin varyansında sağlaması beklenen azalma bölü maliyet ile sıralanır. Grup içinde rastgele seçime devam et. Bir grup tekil sayımı tamamlandıysa seçimden çıkar.

## Öğrenme deneyi

1. Görünürlük örneğinde 300 gözlenen ve 0.75 oranı ile tahmin 400 olur. Seri adı ve koşullar gir. Örneğin A ve kuru-sabah. Işık, zaman, kamera açısı, çamur ve benzeri farklar önemliyse koşullara dahil et.
2. Varsayımları değerlendir. Bağımsız elle tam sayım 500 ise **Gerçek sonucu gir** alanına 500 yaz. Öğrenme kutusunu yalnız bağımsız, aynı alan ve zamana ait ölçüm için işaretle. Tek bir gözlemi yeniden yeni ölçüm olarak girme.
3. **Aynı seride yeni ölçüm** ile devam et. Görülme oranı artık 300 / 500 olur. Yeni görüntüde 240 görünürse tahmin 400 çıkar. Önceki tahminin hatası 100 olarak kalır.
4. Yeni gözlemlerle hatayı denetle. Öğrenmenin yararı ancak sonraki bağımsız kayıtlarla değerlendirilebilir.

Görünürlük için eşleşmiş toplamların oranı ve yaklaşık %95 Wilson sınırları kullanılır. Aynı daldaki nesnelerin birlikte görünmesi bağımsızlık varsayımını zayıflatabilir. Senaryo ve sınıf olasılıkları, başlangıç ağırlığı m, olasılık p ve n bağımsız gözlemde k eşleşme için (m × p + k) / (m + n) ile güncellenir. Sınıf ve senaryo tanımları da eşleşmelidir. Bu işlem benzer koşullarda olasılık kalibrasyonudur. Sinir ağı ağırlıklarını değiştirmez.

Seri ve koşullar boşsa geçmiş kullanılmaz. Çürütülmüş girdi, eksik onay ve öğrenme izni olmayan kayıtlar dışarıda kalır. Aynı kimliğin son düzeltmesi geçerlidir. Geri bildirim dosyası yerel düz metindir. Matematiksel iddia ve Lean kanıt durumları bu tahminlerden etkilenmez.

## Çevrimdışı cihaz ve merkezi hesap örneği

Boş bir SQLite dosyasıyla başla. Örneği tekrar içeri almak yeni ölçümler ekler.

```sh
python -m estimation.device garden.db --capture < examples/events.jsonl
python -m estimation.device garden.db | python -m estimation.cycle examples/series.json
```

Cihaz kayıtları sensör değerleri, kullanıcı eşikleri, isteğe bağlı görsel dosya adı ve aday listesi taşır. Dışa aktarımda `--after 2` yalnız 2'den sonraki kayıtları verir. Dengeyi hesaplamak için önceki satırı da merkezi hesaba ilet. Seri bazında sıra korunur. Eşik aşımı kayda uyarı ekler. Cihazdan otomatik ağ gönderimi yapılmaz. Kamera sürücüsü, görüntüden nesne tespiti ve fiziksel sensör bağlantısı harici veri üreticisine aittir.

Örnek ayarlarda koşul 1 için görünürlük 0.75, koşul 2 için 0.50 alınır. Stok tahminleri 400 ve 300, açıklanamayan fark 20 çıkar. Fark aralığı sıfırı içerdiğinden kayıp kesinleşmez. Eksik hareket kaydı sıfır sayılmaz. Benzetim yalnız dosyada belirtilen altı birime uygulanır. Cihaz ayarları ile masaüstü geri bildirim serileri ayrıdır. Cihaz çıktıları ve ayarlar kullanıcı denetiminde güncellenir.
