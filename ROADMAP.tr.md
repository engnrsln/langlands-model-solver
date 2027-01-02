# Veriyi anlaşılır ve bilimsel biçimde açıklamak

[Uygulama](README.tr.md) · [Tüm hedefler, kabul ölçütleri ve önceki çalışmalar](ROADMAP.md)

**Uygulamanın asıl amacı, insanların anlamlandırmakta zorlandığı veri yığınlarını bilimsel dayanaklarıyla, günlük dilde açıklamak.** Kullanıcı ne soracağını bilmese bile “Bu veride ne görüyorsun?” diyebilmeli. Hatta yalnızca veriyi vermesi yeterli olmalı. Matematik hesap ve sınama için, dil modeli soruyu anlamak ve bulguları anlatmak için kullanılmalı.

## İlk ekranda anlaşılması gerekenler

- Bu veri neyi, kimleri ve hangi dönemi kapsıyor? Hangileri bilinmiyor?
- En önemli gözlem ne ve günlük hayatta ne anlama gelebilir?
- Bu yorumu hangi karşılaştırma destekliyor? Sonuç ne kadar belirsiz?
- Neyi söylemek için elimizde yeterli veri yok? Hangi ek ölçüm en çok yardımcı olur?

Önce kısa açıklama, sonra istenirse **Neye dayanıyor?** altında sayılar ve kaynak kayıtları, en son yöntem, varsayımlar ve tekrar hesaplama adımları açılmalı. Güvenilir bir örüntü yoksa bu da geçerli bir sonuçtur. Tek başına sıra dışı bir değer, hata veya keşif sayılmamalı.

Kullanıcı ister verisiyle ister sorusuyla başlayabilmeli. Ne ölçmek istediğini, hangi açıdan yorum yapılacağını ve sonucu hangi biçimde görmek istediğini kendi sözleriyle anlatabilmeli. Aynı veriyle farklı sorular sorabilmeli, aynı soruyu farklı yöntemlerle sınayabilmeli.

**Bugünkü kapsam** serbest metinle soru inceleme ve belirli hesaplarla sınırlı. Yerel tablo inceleme aracı CSV, düz JSON ve panodan veri kabul eder. Ölçüm protokolü ve satır başına oran hesabı eklendi. Kullanıcının istediği yorum, sınanacak bir bakış açısıdır. Sonuç beklentiyle çelişirse sistem bunu da göstermeli.

## Ortak geliştirme sırası

| Hedef | Kullanıcının yapabileceği işlem | Kabul için gereken kontrol |
|---|---|---|
| G0 · Anlaşılır açıklama | Soru yazmadan bir veri kümesini anlamaya başlamak | Her bulguyu kaynağıyla eşleştir. Bir okuyucu yardım almadan ana bulguyu ve sınırını anlatabilmeli. Desteksiz nedenleri ve uydurma sayıları reddet. |
| G1 · Veri girişi | Kendi sütunlarıyla CSV, JSON veya yapıştırılmış tabloyu yerel olarak açmak | Kaynağı ve özgün satırları koru. Türkçe ondalıkları, bozuk başlıkları ve yinelenen kimlikleri sınayıp izinsiz aktarımı önle. |
| G2 · Veri kalitesi | Birimleri, eksikleri, aykırı değerleri ve kapsamı incelemek | Dönüşümleri ve etkilenen satırları göster. Kullanıcı onayından sonra uygula ve geri alınabilir tut. |
| G3 · Soruyu anlama | Hedefi, karşılaştırmayı, tarih aralığını, dışlamaları ve çıktı biçimini belirlemek | Aynı veriyle farklı istekleri sına. Belirsizlikte en önemli soruyu sor. Bilinmeyen koşulu açık bırak. |
| G4 · Ölçüm tasarımı | Elle, dosyayla veya cihazla gözlem eklemek ve türetilmiş ölçüt tanımlamak | Örnekleme, kalibrasyon, hassasiyet ve tekrarları kaydet. Yeni fiziksel ölçüm gerekiyorsa bir toplama planı sun ve gözlemi bekle. |
| G5 · Yetenek seçimi | Uygun yöntemleri görmek, değiştirmek veya birleştirmek | Her yöntemin girdisini, varsayımını, sınırını ve denetimini tanımla. Yeni bir konu için başlangıç ekranının değişmesi gerekmesin. |
| G6 · Yerel analiz | Sayım, dağılım, grup farkı, oran ve formül hesaplamak. Zamanla tahmin, benzetim ve optimizasyonu karşılaştırmak | Sonuçları bağımsız hesaplarla sına. Desteklenmeyen yöntemi ve nedenini belirt. |
| G7 · Bilimsel güvenilirlik | Belirsizliği, etki büyüklüğünü ve alternatif açıklamaları incelemek | Keşif ile önceden belirlenmiş sınamayı ayır. Örneklem yanlılığını, veri sızıntısını ve çoklu sınamayı kontrol et. Nedensellik için uygun araştırma tasarımı iste. |
| G8 · Rapor ve tekrar | Metin, tablo, grafik veya makinece okunabilir rapor almak | Her sayıyı kaynak satıra, dönüşüme, yöntem sürümüne ve varsa rastgelelik tohumuna bağla. Çevrimdışı tekrar çalıştırmayı sına. |
| G9 · Geri bildirim | Gerçek sonuçla farkı görmek ve en yararlı sonraki ölçümü seçmek | Geçmiş kayıtları koru. Etkilenen sonuçları işaretle. Örnekleri gerçek gözlemlerden ayır. |
| G10 · Yeni veri türleri | Elektronik tablo, veri tabanı, sensör, belge, görüntü, ses, harita ve özel biçimler eklemek | Her biçim için ayrı okuma, izin, hata ve kapasite testleri yap. Ham veriyle modelin çıkardığı etiketi ayrı tut. |

## Yöntem önerileri

**G7 · Yeni örneklemde sınama** — İlk incelemeden sonra eşik, grup başına kayıt sayısı, örneklem yanlılığı, alternatif açıklama ve deneme sayısı ayrı bir plana kaydedilebiliyor. Aynı kimlikleri engelleme, yetersiz ölçümlerde belirsiz kalma, alt gruplardaki yön değişimini gösterme ve kayıtlı sonucu yeniden hesaplama sınandı. İki dilde de ikinci örnekteki 190 ms fark 200 ms eşiğinin altında kaldı. En az iki kayıt teknik alt sınırdır. Alt grup seçilirse 2–30 kategori desteklenir. Yeniden adlandırılan kimlikleri, gerçek bağımsızlığı veya planın tarihini sistem doğrulayamaz. Alt gruplar için yalnızca gözlenen farklar gösterilir.

**G7 · Koşullu güven aralıkları** — Bağımsız rastgele örneklem ve sabit kayıt sayısı beyan edildiğinde ortanca için binom hesabı, sınırları önceden bilinen ölçümlerde ortalama ve ortalama farkı için Hoeffding sınırı eklendi. Planlanan sınama sayısıyla Bonferroni düzeltmesi uygulanıyor. Altı ölçümle tek bir ortanca aralığı hesaplanabilirken iki sınama için aralık verilmediği sınandı. Kayıt sayısı veya ölçüm sınırları plana uymazsa aralık verilmez. Eski planlar aynı şekilde tekrar çalışır. Bağımlı örnekler, bildirilmeyen denemeler ve nedensel araştırma tasarımı açık hedeflerdir.

**G7 · Tekrarlı ölçümler** — Aynı kaynaktan gelen kayıtları önce kendi içinde ortalayıp kaynaklara eşit ağırlık verme seçeneği eklendi. Tek bir cihazın tüm kayıtlarını aynı oranda çoğaltmak sonucu veya güven aralığını değiştirmedi. Ortak kaynak, grup çakışması ve değiştirilmiş kayıtlar sınandı. Örnek tabloda satır başına 4 ms, cihaz başına 6 ms bulundu. Kaynakların kendi aralarındaki bağımlılık açık hedeftir.

**G7 · Eşleştirilmiş değişim** — Başlangıç aşaması planla kaydediliyor. Aynı kaynağın iki aşamasındaki fark tek gözlem sayılıyor. Karışık sıra, ters yön, birim dönüşümü, çakışan kimlikler ve kayıtlı sonucu yeniden hesaplama sınandı. Eksik veya yinelenen aşamalar kararı durduruyor. Eksik veri örneğinde 121 olası tamsayı çifti denenerek sınırlar kontrol edildi. İki aşamadan fazlası ve alt grup ayrımı bu hesaba dahil değil.

**G7 · Eksik katılım** — Hedef kitle büyüklüğü ve olası ölçüm sınırları bilindiğinde hiç görünmeyen kaynaklar da hesaba katılabiliyor. Ortalama, ortanca, grup farkı, kaynak ortalamaları ve eşleştirilmiş değişim için olası sınırlar hesaplanıyor. Eksik cihazın 3 ms eşiği, tam eşitlik, tutarsız toplamlar ve değiştirilen raporlar sınandı. Grup başına üst sınır bir trilyon. Beyan edilen liste doğrulanmıyor. Sonuç seçim yanlılığının olası etkisini gösteriyor, yanlılığı düzeltmiyor.

**G6 ve G7 · Araştırma tasarımı** — Sabit büyüklükte iki gruba tamamen rastgele atanan en çok 20 birim için tüm atamalar yerel olarak taranıyor. Koşullar ve açıklamayı zayıflatacak gözlem önceden kaydediliyor. Eksik veya değişen kimlikler, bilinmeyen varsayımlar, eşitlikler ve farklı grup büyüklükleri sınandı. Örnekte 70 atamanın ikisi gözlenen kadar veya daha büyük mutlak fark verdi. Sonuç atamanın gerçekten rastgele olduğunu doğrulamaz ve neden belirlemez. Gruplar arası etkileşim ve gözlemsel veriden nedensel çıkarım açık hedeflerdir.

**G7 · Kümeli atama** — Atama öncesinde her kaydın kaynağı ve deney grubu belirlenir. Merkez ortalamalarına eşit ağırlık verilir. Üyeliği değişen kayıtlar ve belirsiz koşullar atama testini durdurur. Örnekte yedi ölçüm dört merkeze ait. Altı olası atamanın ikisi gözlenen kadar veya daha büyük mutlak fark verdi. 20 merkez için 184.756 dengeli atama sınandı. En fazla 500 kayıt destekleniyor.

**G7 · Alt gruplarda atama** — Önceden belirlenen her alt grupta deney kollarının büyüklükleri korunuyor. Farklar birim sayısıyla ağırlıklandırılıyor. Bağımsız sayım, eşit değerler, yön değişimi, değişen üyelik, kümelerin bütünlüğü ve yeniden hesaplama sınandı. İki dilde de örnekte 150 atamadan biri gözlenen büyüklüğe ulaştı. En fazla 20 birim ve kümeli atamada 500 kayıt destekleniyor. Alt gruplarda bağımsız ve eş olasılıklı atama koşulunu yazılım doğrulayamaz. Genel eşik ayrı değerlendirilir.

**G6 ve G8 · Zaman ve ilişkiler** — Günlük eğilim, sıra dışı değişim taraması, iki ölçümün sıra ilişkisi ve grafikten kaynak satıra dönüş tamamlandı. Düzensiz tarihler, eşit değerler, geçersiz çiftler, raporun yeniden hesaplanması ve seçim değişince grafiğin kapanması sınandı. En az dört çift gerekir. Varsayılan hesap aynı tarih tekrarlandığında durur. Sekizden az aralıkta sıra dışı değişim taranmaz. Bu hesaplar neden veya gelecek tahmini vermez. Farklı ölçüm takvimleri ve gözlemler arasındaki bağımlılık açık hedefler.

**G6 ve G8 · İki eğilim hesabı** — Aynı tarihlerde en küçük kareler ve Theil–Sen eğimleri karşılaştırılıyor. Ortancayı belirleyen çiftler ve ilk eğimi en çok değiştiren günler kaydediliyor. Yön değişimi, düzensiz tarihler, tekrarlı günler, günleri tek tek çıkararak yeniden hesaplama, rapor değişiklikleri, grafik ve ayıklanmış özet sınandı. 4–120 gün destekleniyor. Gün çıkarma için en az beş gün gerekli. Doğru model otomatik seçilmiyor. Doğrusal olmayan modellerin karşılaştırılması açık.

**G6 ve G8 · Tekrarlı tarihler** — İsteğe bağlı günlük ortalamalarla her günün ve her ölçümün eşit ağırlık aldığı eğilimler karşılaştırılıyor. Her günden tek bir ölçüm seçilirse uç eğimleri veren satırlar gösteriliyor. İki dilde örnek sonuçlar +0,30 ve −1,25 ms/gün. Tüm küçük seçimler, birim dönüşümü, satır sırası, eksik günler, değiştirilen rapor, ayıklanmış özet ve grafik sınandı. Tek bir karşılaştırılabilir seri ve en az dört gün gerekli. Yanlışlıkla çoğaltılan kayıtları veya ölçüm sıklığından doğan yanlılığı otomatik düzeltemez.

**G6 ve G8 · Eksik günler** — İlk ve son geçerli tarih arasında günde bir ölçüm varsayılırsa kullanıcının onayladığı sınırlarla eğimin alabileceği en küçük ve en büyük değerler hesaplanıyor. Aralığı en çok daraltacak kayıt öneriliyor. Uç değerlerin tüm birleşimleri, 29 Şubat, orta gün, çok uzun aralıklar, geçersiz sınırlar, ayıklanmış özet ve eski raporların tekrarı sınandı. Bu aralık olası senaryoları kapsar. Güven düzeyi ve dönem dışı tahmin verilmez.

**G8 · Ayıklanmış metin özeti** — On tablo yöntemi için hesap açık tabloyla yeniden sınanıyor. Sadece hazır ifadeler ve satır sayısı aralıkları kullanılıyor. Toplamda veya bir karşılaştırma grubunda 10’dan az geçerli satır varsa bulgu gizleniyor. İki dilde hassas alanların çıkarılması, değişmiş veri, önizleme, iptal, dosyanın korunması ve seçim değişikliği sınandı. Özet tek başına yeniden hesaplanamaz. Aynı kişiye ait kayıtlar ve farklı özetlerin birleştirilmesi tanınma riski taşır. Yeni örneklem ve planlama raporları için bu inceleme henüz yapılmadı.

G5 ve G6 kapsamında tablo için on yerel yöntem listeleniyor. Soru yoksa seçilen veriye göre başlangıç önerisi sunuluyor. Uygun olmayan hesaplar ve eksik girdiler açıklanıyor. Geçerli satır sayımı, çeyrekler, eşit sıklıktaki değerler, tek kaydın etkisi ve farklı oran hesapları sınandı. Diğer araştırma araçlarının aynı listede önerilmesi ve önerilerin farklı alanlarda bağımsız değerlendirilmesi açık hedeflerdir.

## Ölçüm protokolü

G4 kapsamında doğrudan giriş, ölçüm koşullarının kaydı, referans değişiminin sınanması ve sabit birimli pozitif paydayla oran hesabı eklendi. Eksik ölçümler uydurulmaz. Otomatik cihaz bağlantısı, grup bazında veri toplama planı, bağımsız kalibrasyon doğrulaması ve belirsizlik hesabı açık hedeflerdir.

## Veri kalitesi ve anlaşılırlık

Kaynak, edinme tarihi, kullanım izni ve kimlik alanları eklendi. Farklı ölçümler aynı kimliğe bağlıysa önce birimleri dönüştürerek karşılaştırıyoruz. Veri kalitesi uyarıları tek başına kayıt silmez. Kullanım izni ve tarih beyana dayanır. Verinin güncelliği ve tüm saat dilimi kuralları henüz denetlenmiyor.

`python review_explanations.py --language tr` Türkçe, `--language en` İngilizce değerlendirme formu oluşturur. Bağımsız bir okuyucu ana bulguyu ve sınırını kendi sözleriyle yazar. İkinci kişi her yanıtı değerlendirip yanlış anlaşılmaları kaydeder. Kişi adı yerine kod kullanılır. `python review_explanations.py --score form.json` hesap kontrollerini ve okuyucu değerlendirmesini ayrı gösterir. Gerçek okuyuculardan henüz değerlendirme alınmadı.

## İlk kabul senaryosu

[Temsili ölçüm tablosunu](examples/measurement-reference.csv) kullanarak önce “Ortanca süre kaç milisaniye?”, ardından “B grubunun ortalaması A grubundan ne kadar farklı?” diye sor.

1. Sistem 03 numaralı kaydın eksik olduğunu ve 06 numaralı kaydın kütle ölçtüğünü göstermeli.
2. Kullanıcı iki kaydı dışlamayı ve saniyeleri milisaniyeye çevirmeyi onaylarsa altı satırın dördü kullanılır.
3. Beklenen ortalama 275 ms, ortanca 250 ms ve B − A ortalama farkı +250 ms. Bu farkın nedeni veriden belirlenemez.
4. Kullanıcı bu kez kütleyi sorarsa sistem önceki dışlamaları yeniden incelemeli.

**Hedeflenen ilk açıklama örneği**

> Altı kaydın dördü süreleri karşılaştırmaya uygun. B grubundaki iki ölçüm, A grubundaki iki ölçümden ortalama çeyrek saniye daha uzun. Bir kayıtta değer eksik, diğeri ise kütle bildiriyor. Bu kadar az ölçümle farkın sürekli olduğunu veya neden oluştuğunu söyleyemeyiz. İki grubu aynı koşullarda yeniden ölçmek farkın tekrarlanıp tekrarlanmadığını gösterebilir.

Bu örnek, süreye ilişkin birimleri ve dışlamaları kullanıcı onayladıktan sonraki anlatımı gösterir. Onaydan önce yalnızca dosyanın içeriği ve veri kalitesi özetlenir.

Bağımsız hesap [referans testinde](tests/test_measurement_reference.py) bulunuyor. Arayüzde veri yükleme, hedef birimi değiştirme, ikinci soru ve kayıt tekrarı sınandı. Tek bir metin koşulu ve iki sınırı da içeren takvim aralığı Türkçe ve İngilizce kısa sorularla önerilebilir. Kapsam değişirse onay yenilenir. Saat dilimi dönüşümleri, göreli tarihler, daha karmaşık koşullar, bağımsız okuyucu değerlendirmesi ve kapsamlı kaynak bilgisi hâlâ açık hedefler.

## Mevcut yetenekler

Bölgesel planlama, kaynak ağları, tahmin, deney defteri, Langlands ve Lean kendi koşullarıyla kullanılabilir. Şehir ve ülke modellemesi bir uygulama alanıdır. Kullanıcı başka bir konuda çalışırken bu alanın tablo biçimine veya kavramlarına bağlı kalmamalı.

Model yorum önerir. Ölçüm, hesap, tahmin, benzetim, model yorumu ve biçimsel doğrulama raporda ayrı görünmeli. Bir kaynak eşleşmesi iddiaya destek sayılmaz. Deneyde uyum genel bir kanıt sağlamaz. Lean sonucu yalnızca denetlenen ifadeye ve varsayımlarına aittir.
