# Langlands Solver Pro

**Amacımız, insanların anlamlandırmakta zorlandığı verileri bilimsel dayanaklarıyla, herkesin anlayabileceği bir dille açıklamak.** Matematik ve dil modelleri bu amaca hizmet eden araçlardır.

[English](README.md) · **Türkçe** · [Geliştirme hedefleri](ROADMAP.tr.md)

Matematiksel iddiaları sınamak ve gözlemlerden tahmin üretmek için masaüstü uygulaması. Aşağıdaki ilk örneği internet bağlantısı ve API anahtarı olmadan deneyebilirsin. Modele verilen yönergeler [constantterm/gln](https://github.com/constantterm/gln) projesinden esinlenir. Uygulama bu projenin Lean kanıtlarını içe aktarmaz.

**Model yanıtı kanıt değildir.** Yerel hesap yalnızca verilen girdileri sınar. Lean sonucu gösterilen biçimsel ifade ve varsayımlarıyla sınırlıdır. Sayısal örnekler genel bir iddiayı kanıtlamaz.

**Geliştirme yönü** · Kullanıcı henüz ne soracağını bilmese bile verisiyle başlayabilmeli. Bölgesel planlama, tahmin ve matematik ayrı yetenekler olarak korunuyor. Şu anda dosya içe aktarma ilgili aracın beklediği biçimle sınırlı.

## Kurulum

Python 3.10 veya daha yeni bir sürüm, Tk ve grafik masaüstü gerekir. Debian veya Ubuntu’da Tk eksikse `python3-tk` paketini kur. Proje klasöründe aşağıdaki komutları çalıştır. Windows’ta ikinci satır yerine `.venv\Scripts\activate` kullan.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python langlands_solver.py
```

Uygulama Türkçe açılır. Dil seçimi sağ üsttedir. Bir çalışmayı bitirdikten sonra **Yeni araştırma** ile dil seçimine dönebilirsin. Linux’ta Türkçe harfler bozuk görünüyorsa sistem Python’ını ve Xft destekli Tk’yi dene.

## Verimi açıkla

**Verimi açıkla** ile soru yazmadan başlayabilirsin. **CSV / JSON aç**, **Tablo yapıştır** veya **Örneği aç** seçeneklerinden birini kullan. Dosya özeti, sütunlardaki boş hücreleri ve tekrarları gösterir. Bu akış yerel çalışır ve verileri modele göndermez.

1. [Örnek tabloda](examples/measurement-reference.csv) **Seçimi incele** ile birim dönüşümlerini ve dışlanacak kayıtları gör. **Onayla ve hesapla** ile ortancayı bul. Altı kaydın dördü süre ölçümüne uygun. Ortanca 250 ms.
2. “Grupları karşılaştır” yaz ve **Hesap öner** düğmesine bas. Ölçüm ve grup sütunlarını kontrol edip tekrar onayla. A grubunun ortalaması 150 ms, B grubununki 400 ms. Farkın nedeni bu veriden anlaşılamaz.
3. **Neye dayanıyor?** ile kullanılan satırları gör. **Raporu kaydet** ile soru, grup adları ve ölçümler dahil yerel JSON oluştur. Aynı kaynak dosyası açıkken **Raporu yeniden sına** ile hesabı tekrarla. Bu kontrol hesabın tekrarlanabilirliğini sınar. Kaynağın doğruluğunu veya raporu kimin yazdığını belirlemez.

**Ayıklanmış özet** hesabı açık tabloyla yeniden sınar ve yeni bir metin dosyasına yazılacak içeriği önceden gösterir. Yalnızca hazır ifadeler, yöntem adı ve yaklaşık satır sayısı aralıkları kullanılabilir. Örneğin zamana göre değişimin yönünü tarihler ve ölçümler olmadan görebilirsin. Toplamda veya karşılaştırılan gruplardan birinde 10’dan az geçerli satır varsa bulgu gizlenir. Yukarıdaki örnekte bu uyarıyı görebilirsin.

Adlar, kimlikler, birimler, notlar, süzgeçler, grup etiketleri, kaynak bilgileri ve ham değerler çıkarılır. Hesabı tekrarlamak için tam JSON raporunu özel olarak sakla. Özet tek başına yeterli olmaz. On satır aynı kişiye ait olabilir. Özellikle birden çok özeti paylaşmadan önce kullanım iznini ve kişilerin tanınma riskini kontrol et.

**Kaynak bilgileri** · Dosya adını gerekirse gerçek kaynakla değiştir. Edinme tarihini YYYY-AA-GG biçiminde yaz. Kullanım iznini bilmiyorsan boş bırak. Bu beyan doğrulanmaz. **Kimlik** sütununu kontrol et. Aynı kimlikle farklı ölçümler, eksik kimlikler ve ondalık işaretiyle karışabilecek binlik ayırıcılar inceleme için işaretlenir. İlk özette ISO tarih ve saatlerin farklı UTC farkları da gösterilir. Saatler dönüştürülmez.

**Sıra dışı değerler** · En az sekiz ölçüm varsa uygulama kapsayıcı çeyrekleri kullanır. Alt çeyreğin 1,5 çeyrekler arası farktan daha fazla altında veya üst çeyreğin aynı miktardan daha fazla üstünde kalan değerler işaretlenir. İki grup karşılaştırılırken bu denetim her grup için ayrı yapılır. Bu eşik bir inceleme tercihidir. Uygulama işaretlenen ölçümleri hesapta tutar. Raporda kimlikler ve kaynak bilgileri de yer alır. Paylaşmadan önce hassas alanları denetle.

![İki grubun yerel karşılaştırması](docs/tr/table.png)

**Kapsam.** UTF-8, başlıklı virgül, noktalı virgül veya sekme ayrımlı tablo ya da aynı alanlara sahip düz JSON nesneleri dizisi kullan. En çok 4 MB, 50.000 satır, 100 sütun, 500.000 hücre. Nokta veya virgül ondalık işaretidir. Binlik ayırıcı kullanma. Birim sütununu boş bırakırsan tüm değerlerin aynı ölçekte olduğunu kendin kontrol et. Dönüşümler ms/s/min/h, mg/g/kg, mm/cm/m/km ve Wh/kWh/MWh grupları içinde yapılır. Diğer birimler bire bir eşleşmelidir.

### Hangi hesap uygun?

**Örneği aç** ile tabloyu yükle. Soruyu boş bırakıp **Hesap öner** düğmesine bas. Uygulama seçili sütunu, kapsamı ve ölçüm protokolünü inceler. Öneriyi değiştirebilir veya **Yöntemler** ile on hesabın gerekçelerini ve sınırlarını okuyabilirsin. **Seçimi incele** ve **Onayla ve hesapla** adımlarıyla ilerle.

![Örnek sürelerin dağılımı](docs/tr/distribution.png)

Dört uygun ölçüm 100, 200, 300 ve 500 ms. Ortanca 250 ms. Sıralı değerler arasında doğrusal ara değerleme ile alt ve üst çeyrekler 175 ve 350 ms çıkar. Bunlar gelecekteki bir ölçümün sınırları değildir.

| Kısa soru | Sonuç |
|---|---|
| `sayım` | Geçerli sayısal satır sayısı. Aynı kimlik birden fazla satırda bulunabilir. |
| `özet` | Ortalama ve ortanca. En az iki ölçümde her defasında bir kayıt çıkarıp ortalamanın nasıl değiştiğini gösterir. Özgün hesap tüm geçerli satırları korur. |
| `dağılım` | En az dört ölçümde çeyrekler, farklı değer sayısı ve tekrarlanan en sık değerlerden en fazla beşi. |
| `toplamların oranı` | Ölçüm protokolünde pozitif payda gerekir. Toplamların oranı ile satır oranlarının eşit ağırlıklı ortalamasını karşılaştırır. |

Soru boşken tek ölçümde sayım, iki veya üç ölçümde özet, en az dört ölçümde dağılım önerilir. Sıra dışı ölçüm işaretlendiyse ortanca önceliklidir. Ondalık işareti belirsizse, referans sınırı aşılmışsa veya veri kalmamışsa otomatik öneri verilmez. Bu kurallar başlangıç içindir. Hangi ölçümlerin birlikte yorumlanabileceğini sen onaylarsın.

### Aynı fark yeni ölçümlerde de görülüyor mu?

Yukarıdaki ilk karşılaştırma keşif amaçlıydı. Ortalamalar arasında 250 ms fark bulduk. Diyelim ki B grubunun ortalamasının yeni ölçümlerde de A grubundan **200 ms’den fazla** yüksek olup olmadığını merak ediyorsun.

1. Grupları karşılaştırdıktan sonra **Yeni veride sına** düğmesine bas. Yön için `>`, eşik için `200`, grup başına en az kayıt için `3`, planlanan sınama sayısı için `1` gir. Örneklemde kimlerin eksik kalabileceğini ve farkı başka neyin açıklayabileceğini yaz. Bu örnekte **Alt grup sütunu (isteğe bağlı)** alanını boş bırak.
2. İkinci örneklemi incelemeden önce **Planı kaydet** düğmesine bas. **Yeni dosyayı aç** ile [yapay ikinci örneklemi](examples/measurement-followup.csv) seç. Kuralı ve kayıt sayısını inceleyip **Onayla ve sına** düğmesine bas.
3. Yeni ortalamalar A için 120 ms, B için 310 ms. Fark 190 ms, yani eşiğin 10 ms altında. B hâlâ daha yüksek ama belirlediğin koşul karşılanmadı. **Sonucu kaydet** ayrı bir yerel dosya oluşturur. Dosyada kimlikler, ölçümler ve alt grup adları bulunabilir.
4. Hesabı daha sonra tekrarlamak için ilk hesabı aynı kaynak ve ayarlarla geri getir. **Yeni veride sına**, **Kayıtlı planı aç**, **Yeni dosyayı aç** ve **Kaydı yeniden sına** adımlarını izle. İki kaynak dosyasını, planı ve sonucu sakla.

![Yeni ölçümler için eşik belirleme](docs/tr/followup.png)

Birim sütunu ve hedef birim seçildiğinde ortalama, ortanca veya iki grup ortalamasının farkı sınanabilir. Bu adım ek ölçüm protokolünü desteklemiyor. İki dosyada aynı sistemden gelen, dolu ve benzersiz kimlikler kullan. Ortak kimlik varsa hesap durur. Örneklem küçükse veya kapsam içinde kullanılamayan ölçümler varsa sonuç belirsiz kalır. Grupların bileşimini incelemek için planı kaydetmeden önce konum gibi bir alt grup sütunu seçebilirsin. Her alt grupta iki tarafın da yeterli ölçümü olmalı. Farkın yönü tüm alt gruplarda tersine dönerse uygulama bunu işaretler.

Yerel dosyalar kuralı tekrar kullanmayı sağlar. Kuralın ne zaman belirlendiğini veya örneklemlerin bağımsızlığını doğrulayamaz. Çok sayıda deneme tesadüfi uyum riskini artırır. Tüm sonuçları bildir. Varsayılan karşılaştırma gözlemleri özetler. Kanıt veya nedensellik göstermez.

### Gruplar arasındaki fark atamadan kaynaklanabilir mi?

**Örneği aç** ile başlayıp süzgeç kullanmadan **İki grubun ortalamasını karşılaştır** yöntemini seç. Hesabı onayladıktan sonra **Yeni veride sına** düğmesine bas. Bu yapay örnekte beklentiyi `> 200` ms, grup başına en az kayıt sayısını dört, sınama sayısını iki olarak belirle. Katılım kaybını ve sıcaklık gibi alternatif bir açıklamayı yaz. Diğer seçenekleri boş bırak.

1. **Araştırma tasarımını incele** düğmesine bas. Bu alıştırmada grup büyüklükleri sabit, her atama eş olasılıklı, atama ölçümden önce yapılmış, birimler birbirini etkilemiyor, ölçüm yöntemi ortak ve plan önceden belirlenmiş kabul ediliyor. Gerçek veride emin olmadığın soruları **Bilmiyorum** olarak bırak. Rastgele örneklem seçmek, grupların rastgele oluşturulduğu anlamına gelmez.
2. Açıklamanı hangi gözlemin zayıflatacağını yaz. **Atama listesi aç** ile [ilk grupları](examples/assignments.csv) yükle. Dosyada yalnızca kimlik ve grup sütunları bulunmalı. Plan kimlikleri, atamaları ve notları içerir. **Plana ekle** ve **Planı kaydet** düğmelerini kullan.
3. **Yeni dosyayı aç** ile [ölçümleri](examples/assigned-readings.csv) seçip **Onayla ve sına** düğmesine bas. Eksik, fazladan veya grubu değişmiş kimlik, geçersiz ölçüm veya doğrulanmamış varsayım varsa atama hesabı yapılmaz. Uygun gözlemlerin özeti yine gösterilir.

![Yapay atama listesi ve araştırma koşulları](docs/tr/study.png)

B grubunun ortalaması A’dan 200 ms yüksek. Fark eşiğe eşit olduğu için “200 ms’den büyük” koşulu karşılanmıyor. Şimdi atamanın hiçbir birimin sonucunu değiştirmediğini varsayalım. Sekiz birimden dördünü B grubuna atamanın eş olasılıklı 70 yolu var. Bunların ikisinde mutlak fark en az gözlenen kadar büyük. Fisher rastgele atama sınamasının iki yönlü p değeri 2/70, iki sınama için Bonferroni düzeltmesiyle 2/35. Bu sayılar nedensel açıklamanın doğru olma olasılığını vermez.

![Gözlenen eşik ve koşullu atama hesabı](docs/tr/assignment.png)

Hesap en fazla 20 birimin tüm olası atamalarını tarar. Yalnızca büyüklükleri önceden sabit iki grup için geçerlidir. Bu basit tasarımda süzgeç, tekrarlı ölçüm, alt grup veya diğer örnekleme seçenekleri kullanılmaz. Uygulama atamanın nasıl yapıldığını veya planın ne zaman yazıldığını doğrulayamaz.

### Merkezlerin tamamı birlikte atanırsa ne olur?

Okul, ekip veya merkez bütünüyle bir gruba atanmışsa karşılaştırmada her kaynağın ağırlığı eşit olur. Bu yapay örnekte yedi ölçüm **dört merkezden** geliyor. Olası atamalar incelenirken aynı merkezdeki kayıtlar birlikte kalıyor.

1. **Verimi açıkla** içinde [ilk tabloyu](examples/sites-first.csv) aç. **İki grubun ortalamasını karşılaştır** yöntemini seç ve **Hedef birim** alanını `ms` yap. Seçimi inceleyip onayla. **Yeni veride sına** ekranında **Tekrarlı ölçüm kaynağı (isteğe bağlı)** için `site` seç. İlk aşamayı boş bırak.
2. Beklentiyi `> 6` ms, grup başına en az kaynak sayısını iki, sınama sayısını bir olarak belirle. Olası merkez kapanmalarını ve donanım farkını yaz. **Araştırma tasarımını incele** ekranını aç. Bu alıştırmada her gruba iki merkez eş olasılıkla atanıyor. Üyelikler ve plan atamadan önce sabit, merkezler birbirini etkilemiyor ve ölçüm yöntemi aynı. Gerçek çalışmada emin olmadığın koşulları **Bilmiyorum** olarak bırak.
3. Açıklamanı zayıflatacak bir gözlem yaz. **Atama listesi aç** ile [ilk listeyi](examples/sites-assigned.csv) yükle. Sütunlar kayıt kimliği, kaynak kimliği ve gruptur. **Plana ekle** ve **Planı kaydet** düğmelerini kullan. Plan bu kimlikleri içerir.
4. **Yeni dosyayı aç** ile [ölçümleri](examples/sites-next.csv) seçip **Onayla ve sına** düğmesine bas. Merkez ortalamaları A grubunda 2 ve 6 ms, B grubunda 9 ve 11 ms. İki grubun farkı **6 ms**. Her satıra eşit ağırlık verseydik yaklaşık 7,33 ms bulacak ve eşik kararını değiştirecektik.

![Atama öncesi merkez üyelikleri ve koşullar](docs/tr/sites-plan.png)

![Dört merkezin altı olası ataması](docs/tr/sites.png)

Atamanın hiçbir birimi etkilemediği varsayımıyla altı olası dağılımın ikisinde mutlak fark en az gözlenen kadar büyük. Bu hesap, merkezlerin bütünüyle ve tamamen rastgele atandığı sabit büyüklükte iki grup içindir. Atama yöntemini veya nedenselliği doğrulamaz. Üyelikler değişirse veya bir koşul belirsizse test yapılmaz. Üst sınırlar 20 kaynak, 500 kayıt, atama listesi için 100.000 bayt ve plan için 200.000 bayttır.

### B iki bölgede de daha yavaşken genelde neden daha hızlı görünüyor?

Bu yapay örnekte A grubundaki 6 ölçümün 4’ü, B grubundaki 5 ölçümün 2’si daha yavaş olan W bölgesinden geliyor. Kayıtlar birleşince B yaklaşık **0,67 ms daha hızlı** görünüyor. Oysa her bölgede B’nin süresi **2 ms daha uzun**.

1. **Verimi açıkla** ekranında **CSV / JSON aç** ile [ilk tabloyu](examples/blocks-first.csv) yükle. **İki grubun ortalamasını karşılaştır** seçeneğini seç. **Hedef birim** alanına `ms` yaz. **Seçimi incele** ve **Onayla ve hesapla** düğmelerine bas.
2. **Yeni veride sına** ekranında **Alt grup sütunu (isteğe bağlı)** alanına `region` yaz. Tekrarlı kaynak alanını boş bırak. Eşiği `> 0`, her bölgede grup başına en az kayıt sayısını 2 ve planlanan sınama sayısını 1 yap. Eksik merkezleri ve donanım farklarını olası sorunlar olarak kaydet.
3. **Araştırma tasarımını incele** ekranında bu örnek için tüm koşulların sağlandığını varsay. Bölgeler önceden belirlenmiş, her bölgede grup sayıları sabit tutularak eş olasılıklı atama yapılmış ve bölgelerdeki atamalar birbirinden bağımsız. Gerçek veride emin olmadığın koşulları belirsiz bırak. Bu durumda atama testi yapılmaz. Açıklamanı zayıflatabilecek gözlem olarak bölgelerde farkın yön değiştirmesini yaz.
4. **Atama listesi aç** ile [kimlik, bölge ve grup listesini](examples/blocks-assigned.csv) yükle. **Plana ekle** ve **Planı kaydet** düğmelerine bas. **Yeni dosyayı aç** ile [ölçümleri](examples/blocks-next.csv) yükle ve **Onayla ve sına** düğmesine bas.

![Genel fark ve bölgeler içindeki farklar](docs/tr/blocks.png)

Genel fark eşiği aşmıyor. Ayrı yapılan atama testinde bölgelerin ağırlıkları birim sayılarından geliyor (5/11 ve 6/11). Atamanın hiçbir sonucu değiştirmediğini varsayarsak 10 × 15 olası atamanın yalnızca birinde ağırlıklı farkın büyüklüğü en az 2 ms. İki yönlü p değeri 1/150, belirtilen koşullara bağlı. Nedenselliği kanıtlamaz. En fazla 20 birim atanabilir. Birlikte atanan her kaynak tek birim sayılır.

### Her cihaz bir kez mi sayılıyor?

Bir cihaz üç ölçüm, diğeri tek ölçüm yolluyor. Ortalama bir cihazı anlatmak istiyorsan iki cihazın ortalamasına eşit ağırlık ver. Kaydedilen ölçümlerin ortalamasını istiyorsan kaynak sütununu boş bırak. Seçim sonucu değiştirebilir.

1. **Verimi açıkla** içinde **CSV / JSON aç** ile [ilk cihaz tablosunu](examples/devices-first.csv) yükle. **Kimlik** alanında `id` seçili olmalı. **Ortalama** yöntemini seç, **Hedef birim** alanına `ms` yaz. **Seçimi incele** ve **Onayla ve hesapla** adımlarını izle.
2. **Yeni veride sına** düğmesine bas. Önce **Tekrarlı ölçüm kaynağı (isteğe bağlı)** alanında `device` seç. Beklentiyi `> 5` ms, en az kaynak sayısını iki, sınama sayısını bir olarak belirle. Çevrimdışı cihazların eksik kalabileceğini ve kalibrasyon farkını alternatif açıklama olarak yaz. Bu örnekte güven aralığı seçeneğini kapalı bırak.
3. **Planı kaydet** düğmesine bas. **Yeni dosyayı aç** ile [ikinci cihaz tablosunu](examples/devices-next.csv) seç ve **Onayla ve sına** düğmesine bas. P cihazının ortalaması 2 ms, Q cihazınınki 10 ms. **Cihazların ortalaması 6 ms** ile eşiği aşıyor. Dört ölçüme eşit ağırlık verirsen sonuç 4 ms.

![Her cihazın kaynak satırları ve iki farklı ortalama](docs/tr/devices.png)

Bu seçenek ortalama ve iki grup ortalamasının farkı için kullanılabilir. Benzersiz satır kimliğine ek olarak konum veya katılımcı gibi sabit bir kaynak kimliği seç. İki örneklemde ortak kaynak olmamalı. Yeni örneklemde her kaynak tek bir gruba ve varsa tek bir alt gruba ait olmalı. Eşik ve örneklem sayıları kaynak ortalamalarına uygulanır. Bildirilen ölçüm sınırları her ölçüm için geçerlidir. Güven aralığı için kaynakların bağımsız ve rastgele seçilmesi, ölçüm düzeninin önceden sabitlenmesi gerekir. Yöntem, kaynakların birlikte etkilendiği olayları modellemez.

### Bir cihaz hiç veri göndermediyse ne olur?

Yukarıdaki cihaz örneğini tekrarla. Planı kaydetmeden önce **Eksik katılımın etkisini sına** seçeneğini aç. Envanterde üç cihaz bulunduğunu ve her ölçümün 0 ile 10 ms arasında olması gerektiğini bildiğini varsay. Gözlenen cihazların hedef kitleye ait olduğunu ve her cihazı bir kez saydığını onayla. Hedef kitleyi tanımla. **Toplam kaynak** alanına `3`, **Alt sınır** alanına `0`, **Üst sınır** alanına `10` yaz. Planı kaydedip aynı ikinci dosyayı sına.

Veri gönderen iki cihazın ortalaması 6 ms. Üç cihazın ortalaması **4 ile yaklaşık 7,33 ms** arasında olabilir. Genel ortalamanın 5 ms’yi aşması için üçüncü cihazın ortalaması **3 ms’den yüksek** olmalı. Bu cihazı ölçmek kararı değiştirebilir.

![Bir cihaz eksikken tüm cihazların olası ortalamaları](docs/tr/coverage.png)

Toplamı ve ölçüm sınırlarını örneklemden bağımsız bir kaynaktan öğren. Gözlenen en küçük ve en büyük değerleri olası sınırlar olarak kullanma. Bu hesap rastgele örnekleme varsaymadan sonlu bir listedeki eksiklerin olası etkisini gösterir. Olasılık vermez ve seçim yanlılığını düzeltmez. Güven aralığı ayrı bir seçenektir. İki grubu karşılaştırırken her grubun toplamını gir. Uygulama bir ek ölçümün aralığı en çok daraltacağı grubu önerir. Eşleştirmede tek aşaması eksik kaynaklarla hiç görünmeyen kaynaklar ayrı sayılır.

### Aynı cihazlarda ne değişti?

Her cihazın her aşamadaki ölçümünü ayrı satıra yaz. İlk tablo hesap ayarlarını belirler. Yeni dosyada farklı cihazlar yer almalı ve her cihaz için iki aşama da bulunmalı.

1. **Verimi açıkla** içinde [ilk örneklemi](examples/paired-first.csv) aç. **İki grubun ortalamasını karşılaştır** yöntemini seç. **Grup sütunu** için `phase`, **Hedef birim** için `ms` seç. **Seçimi incele**, **Onayla ve hesapla** ve **Yeni veride sına** adımlarını izle.
2. **Tekrarlı ölçüm kaynağı (isteğe bağlı)** alanında `device`, ardından **Eşleştirme için ilk aşama** alanında `T0` seç. Çıkarma yönünü kontrol et (`T1 − T0`). Beklentiyi `> 2` ms, en az çift sayısını iki, sınama sayısını bir olarak belirle. Olası bir yanlılığı ve alternatif açıklamayı yaz. Güven aralığı seçeneğini kapalı bırakıp **Planı kaydet** düğmesine bas.
3. **Yeni dosyayı aç** ile [karışık sıradaki ölçümleri](examples/paired-next.csv) seç ve **Onayla ve sına** düğmesine bas. X cihazındaki değişim 2 ms, Y cihazındaki değişim 4 ms. **Ortalama değişim 3 ms**. Bu karşılaştırma değişimin nedenini belirlemez.

![Her cihazın iki kaynak satırı ve ölçümler arasındaki fark](docs/tr/paired.png)

Eksik, tekrarlı veya geçersiz ölçüm varsa sonuç belirsiz kalır. Uygulama bu kayıtları kendiliğinden silmez veya ortalamaz. Ayrı bir alıştırmada dört bağımsız rastgele çift planlandığını ve ölçüm sınırlarının önceden 0 ile 10 ms olarak bilindiğini varsay. [Eksik örneklemde](examples/paired-gaps.csv) iki eksik ölçümün alacağı değerlere göre ortalama değişim −1,75 ile 3,25 ms arasında olabilir. Bu sınırlar eksik kayıtların etkisini gösterir. Güven aralığı verilmez.

Bütün çiftler tam ve örnekleme koşulları uygunsa güven aralığı her bağımsız kaynak için tek bir fark üzerinden hesaplanır. İki ölçümün farkı için olası aralığın genişliği tek ölçümün iki katıdır. Eşleştirme iki aşamayı destekler, alt grup analizi içermez. Kayıtlı kararda `pairing.estimate` kullanılır. Ayrı satır özeti özgün grup sıralamasını korur.

### Örneklem bize ne kadar bilgi veriyor?

**Örneği aç** ile başlayıp **Ortanca**, **Seçimi incele**, **Onayla ve hesapla** ve **Yeni veride sına** adımlarını izle. Bu yapay örnekte beklentiyi `> 200` ms, en az kayıt sayısını `6`, sınama sayısını `1` olarak belirle. Olası bir örnekleme yanlılığını ve alternatif açıklamayı yaz.

**Güven aralığı için örnekleme koşullarını belirt** seçeneğini aç. Bu alıştırmada altı yeni ölçümün aynı kitleden bağımsız ve rastgele alındığını, sayının da önceden belirlendiğini varsayalım. Üç koşulu onayla, hedef kitleyi yaz ve **Kayıt sayısı** alanına `6` gir. **Planı kaydet** düğmesine bas. **Yeni dosyayı aç** ile [ikinci tabloyu](examples/measurement-followup.csv) seçip **Onayla ve sına** düğmesine bas.

Örneklemin ortancası **220 ms**, yani 200 ms’nin üzerinde. Hedef kitlenin ortancası için güven aralığı **100–320 ms**. Aralık 200 ms’yi içerdiğinden kitlenin ortancasının hangi tarafta kaldığı belirsiz. Bu aralık bir sonraki ölçümü tahmin etmez.

![Örneklem eşiği aşıyor ancak aralık eşiği içeriyor](docs/tr/interval.png)

Gerçek veride koşullardan emin değilsen seçeneği kapalı bırak. Ortanca hesabında sıralı ölçümler ve binom dağılımının kesin kuyruk olasılıkları kullanılır. Ortalama ve iki grubun ortalama farkı için tek bir ölçümün alabileceği sınırlar örneklemden bağımsız olarak bilinmeli ve hedef birimde girilmeli. Hoeffding sınırı olası aralığın tamamını kapsayabilir. Alt grup farkları yalnızca gözlemleri özetler.

Önceden planlanan `m` sınama için her iki taraflı aralığın hedefini kaçırma olasılığı en çok `0,05/m` olacak şekilde Bonferroni düzeltmesi uygulanır. Beyan edilen koşullarda aynı plan tekrarlanırsa tüm aralıklar birlikte hedeflerini en az %95 oranında kapsar. Birlikte yorumlayacağın sınamaların tamamını sonuçlara bakmadan önce say. İki sınama planlandığında altı ölçüm ortanca aralığı için yetersiz kalır. Kayıt sayısı değişirse, geçersiz ölçüm varsa veya bildirilen sınırlar aşılırsa da aralık verilmez. Uygulama rastgele seçimi ve bildirilmeyen denemeleri denetleyemez.

### Zaman içinde ne değişti?

**Verimi açıkla** bölümünde **CSV / JSON aç** ile [12 yapay ölçümü](examples/series-readings.csv) yükle. `eğilim` yazıp **Hesap öner** düğmesine bas. **Ölçüm** için `value`, **Tarih sütunu (YYYY-AA-GG)** için `date` seç. **Seçimi incele**, **Onayla ve hesapla** ve **Grafik** adımlarını izle. Bir noktaya tıklayarak kaynak satırı görebilirsin. **Neye dayanıyor?** ile ölçümleri ve dışlanan kayıtları incele.

Ölçümlere uydurulan doğru günde yaklaşık 2,36 birim yükseliyor. 6 Ocak’tan 7 Ocak’a ölçüm 15’ten 29’a sıçramış. Bunu yorumlamadan önce iki günün ölçüm koşullarını kontrol et. İki kayıt da hesaba dahil. Çizgi yalnızca ölçülen dönemi özetliyor, ertesi günü tahmin etmiyor.

![Turuncu nokta sıra dışı değişimin bittiği 7. kaydı gösteriyor](docs/tr/trend.png)

İki ölçümü karşılaştırmak için `ilişki` yazıp **Hesap öner** düğmesine bas. **İkinci sayısal sütun** için `load` seç. Seçimini yeniden incele ve onayla. Bu örnekte yüksek değerler genellikle birlikte görülüyor (Spearman sıra ilişki katsayısı ≈ 0,885). Bunun nedenini bu hesapla belirleyemeyiz.

İki hesap için de en az dört geçerli çift gerekir. Varsayılan eğilim hesabında tarihler farklı olmalı. Arada ölçüm yapılmayan günler varsa fark geçen gün sayısına bölünür. Sıra dışı değişimler en az sekiz aralık varsa taranır. Sabit sütunda sıra ilişkisi hesaplanamaz. İkinci sütundaki değerler aynı ölçekte olmalı.

### Eğilimin yönü hesaplama yöntemine göre değişiyor mu?

**Verimi açıkla** ekranında [altı yapay ölçümü](examples/trend-comparison.csv) aç. `eğilim` yazıp **Hesap öner** düğmesine bas. **Tarih sütunu (YYYY-AA-GG)** için `date` seç. **Eğilimi ikinci bir yöntemle karşılaştır** seçeneğini işaretle. **Seçimi incele** ve **Onayla ve hesapla** düğmelerine bas.

Ölçümler ilk beş günde 10’dan 6’ya düşüyor, 3 Mart’ta 30’a çıkıyor. Ölçümlere uydurulan doğru **günde 2,57 birim yükseliyor**. Oysa 15 tarih çiftinin günlük değişimlerinin ortancası **−1**. Çiftlerin 10’u ilk beş gün içinde ve her birinin eğimi −1. Önce 3 Mart’taki ölçüm koşullarını incele. O günü dışarıda bırakırsak iki yöntem de −1 veriyor. Ana karşılaştırmada altı kayıt da korunuyor.

![Altı ölçümün iki farklı yönde yorumlanması](docs/tr/comparison.png)

**Grafik** üzerinde kesikli mavi çizgi en küçük kareler doğrusunu, mor çizgi Theil–Sen doğrusunu gösterir. **Neye dayanıyor?** bölümünde ortancayı belirleyen tarih çiftlerini görebilirsin. Aynı ölçüde etkili günler varsa ilk tarih önerilir ve ayrıntılarda hepsi listelenir.

![Aynı altı tarihe göre hesaplanan iki doğru](docs/tr/comparison-plot.png)

Tek bir seride 4–120 farklı gözlem günü gerekir. **Günlük ortalama** iki hesaba da uygulanır. En az beş gün varsa uygulama her günü sırayla dışarıda bırakarak ilk eğimi en çok değiştiren günü bulur. Eksik gün sınırları yalnızca en küçük kareler hesabına uygulanır. Yöntemlerin uyuşması veya ayrışması hangi modelin doğru olduğunu belirlemez, ölçüm hatasını kanıtlamaz ve gelecek tahmini vermez.

### Bazı günlerde daha sık ölçüm yapmak eğilimi tersine çevirebilir mi?

**Verimi açıkla** ekranında **CSV / JSON aç** ile [dört güne ait sekiz ölçümü](examples/repeated-days.csv) yükle. `eğilim` yazıp **Hesap öner** düğmesine bas. **Tarih sütunu (YYYY-AA-GG)** için `date` seç. **Hedef birim** alanına `ms` yaz. **Günlük ortalama** seçeneğini işaretle. **Seçimi incele** ve **Onayla ve hesapla** düğmelerine bas. Bu seçeneği yalnızca aynı seriye ait karşılaştırılabilir ölçümlerde kullan.

Günlük ortalamalar sırasıyla 2, 10, 1 ve 6 ms. Her günü bir kez sayınca **günde 0,30 ms artış**, sekiz ölçüme eşit ağırlık verince **günde 1,25 ms düşüş** görülüyor. Ortadaki iki günde üçer ölçüm var. Bu yüzden aralarındaki keskin düşüş sonucu daha çok etkiliyor. Eğilimi yorumlamadan önce bu iki günde neden daha sık ölçüm yapıldığını araştır.

![Sık ölçüm yapılan günlerin ağırlığı arttığında yön değişiyor](docs/tr/repeats.png)

Her günden tek bir kayıt seçildiğinde eğim en az −0,10 ve en fazla +0,70 ms/gün oluyor. **Neye dayanıyor?** bölümünde kaynak satırları ve iki uç değeri veren seçimleri görebilirsin. **Grafik** her ölçümü gösterir ve doğruyu günlük ortalamalara göre çizer. En az dört farklı günde ölçüm gerekir. Günlük sınırları da girersen eksik gün hesabında gözlenen günlerin ortalamaları sabit tutulur. Bu hesaplar istatistiksel güveni ölçmez ve örnekleme yanlılığını gidermez.

### Eksik günler eğilimin yönünü değiştirebilir mi?

[Dört yapay ölçümü](examples/daily-gaps.csv) aç. `eğilim` yazıp **Hesap öner** düğmesine bas. **Tarih sütunu (YYYY-AA-GG)** için `date` seç. **Günlük sınırlar (isteğe bağlı)** alanlarını boş bırak. **Seçimi incele** ve **Onayla ve hesapla** düğmelerine bas. Dört ölçüme uydurulan doğru günde yaklaşık **0,23 birim yükseliyor**. Üç günün kaydı eksik.

Bu örnekte her gün bir ölçüm beklendiğini ve değerlerin 0 ile 12 arasında kalabileceğini varsay. **Alt** alanına `0`, **Üst** alanına `12` yazıp seçimi yeniden incele ve onayla. Haftanın tamamında eğim **günde −0,21 ile +0,64 birim** arasında olabilir. Yön bile belirsiz. Önce 29 Şubat kaydını ara. Bu ölçüm bulunursa eğim aralığı günde yaklaşık 0,43 birim daralır. 2 Mart kaydı da aynı katkıyı sağlar. Eşitlikte önceki tarih önerilir.

![Ölçülen günlerdeki artış ve üç eksik günün yönü değiştirme olasılığı](docs/tr/gaps.png)

Hesap ilk ve son geçerli tarih arasını kapsar. Sınırları hesapta kullanılan birimde gir. Tüm geçerli ölçümleri kapsamalı. Her gün ölçüm beklemek veya sınır belirlemek için dayanağın yoksa alanları boş bırak. Her eksik değer sınırlar içinde serbestçe değişebilir. Bu senaryo aralığına güven düzeyi atanmaz. **Neye dayanıyor?** bölümünde uç değerlerin hesabını görebilirsin. Grafik yalnızca ölçülen değerleri içerir. **Raporu kaydet** ile varsayımları saklayıp **Raporu yeniden sına** ile hesabı tekrarlayabilirsin.

### Ölçüm protokolü ve satır başına oran

**Ölçüm gir** ile aşağıdaki temsili verileri yaz. Yeniden hesaplamak için **Girdiyi kaydet** ile aynı metni sakla. **Tabloyu incele** ile devam et.

```csv
distance;hours
1;1
6;3
2;0
```

**Ölçüm** alanında `distance`, hesap olarak **Ortalama** seç. **Ölçüm protokolü** penceresinde ölçüm birimine `km`, payda sütununa `hours`, payda birimine `h` gir. **Uygula**, **Seçimi incele** ve **Onayla ve hesapla** düğmeleriyle ilerle.

![Ölçüm birimi ve payda seçimi](docs/tr/protocol.png)

İlk iki satırın hızları 1 ve 2 km/sa. Her yolculuğa eşit ağırlık verilince ortalama 1,5 km/sa olur. **Toplamların oranı** seçeneği toplam mesafeyi toplam süreye böler ve 7/4 = 1,75 km/sa verir. Sıfır süreli üçüncü satır iki hesapta da kullanılmamalı. **Neye dayanıyor?** her bölme işlemini gösterir.

Protokol isteğe bağlıdır. Açarsan ölçüm birimi gereklidir. Payda seçersen bütün satırlarda aynı birimde olmalı. Payda dönüştürülmez. Eksik, sayısal olmayan, sıfır veya negatif paydalar gerekçesiyle gösterilir. En fazla 2.000 geçerli oran işlenir. Kesin kesirlerin ortak paydası 1.500 biti aşarsa işlem durur.

Örnekleme, cihaz, kalibrasyon, yuvarlama, tekrarlar ve belirsizlik kullanıcı beyanıdır. Aynı referansı ölçümden önce ve sonra ölçtüysen iki değeri ve izin verilen mutlak değişimi ölçüm biriminde gir. Sınır aşılırsa uyarı alırsın. Uygulama ölçümleri düzeltmez ve metin notlarından güven aralığı üretmez. Ölçüm sütununu veya birimi değiştirirsen protokolü tekrar gir.

**Kapsam ve tarih** · Aşağıdaki örneği kopyala ve **Tablo yapıştır** düğmesine bas.

```csv
ekip,tarih,değer
A,2025-01-01,10
B,2025-01-02,100
A,2025-01-03,30
A,2025-02-01,80
```

`ekip = A ve tarih 2025-01-01 ile 2025-01-31 arasında ortalama` yazıp **Hesap öner** düğmesine bas. **Ölçüm** alanında `değer` seçili olmalı. **Seçimi incele** ile 1 ve 3 numaralı kayıtları gör. **Onayla ve hesapla** ile ortalama 20 çıkar. **Son** tarihini 2025-02-01 yapıp yeniden incele. Değişen kapsamı onaylarsan ortalama 40 olur.

Tek bir metin koşulu (`=` veya `!=`) ve iki ucu da dahil bir tarih aralığını ayrı ayrı veya birlikte kullanabilirsin. Boşluklu adları çift tırnağa al. Baş ve sondaki boşluklar silinir, büyük ve küçük harfler farklı sayılır. Boş bir etiket eşitsizlik koşulunu da sağlamaz. Tarih biçimi YYYY-AA-GG olmalı. Geçersiz tarihler ve saat içeren değerler, aralık dışındaki tarihlerden ayrı gösterilir.

Kısa sorularla ortalama, ortanca, aralık veya iki grubun ortalamasını karşılaştırmayı önerebilirsin. Ölçüm sütunu, birim ve grup seçimi sana aittir. Soru tam eşleşmezse veya seçimi değiştirirsen ekrandaki kapsam için ayrıca onay istenir. Diğer koşullar, göreli tarihler ve saat dilimi dönüşümleri desteklenmez. Hesabı yalnızca ekrandaki seçimler belirler. Seçilen koşullar ve satır numaraları rapora kaydedilir.

## Kendi sorundan başla

**Çevrimdışı** · “20 üretim partisinden rastgele 5 tanesini inceledim. Toplam hata sayısını tahmin edebilir miyim?” yaz ve **Yol öner** düğmesine bas. **Öneriyi kullan** ile örneklem hesabına geç. Her parti için saydığın hataları kendin gir.

**Modelle** · Örneğin “Yarın dört türbin ne kadar enerji üretir?” sorusunu yazıp **Sorumu modele yorumlat** düğmesine bas. Önce **Uzman modu** üzerinden modeli ayarla. Onay verirsen sorunun tamamı seçtiğin sağlayıcıya gönderilir. Modelin önerdiği amacı, varsa iddiayı ve sorundan alıntıları kontrol et. Bir ayrıntı sorarsa yanıtını ilk metne ekle ve tekrar yorumlat.

Yorumu kabul ediyorsan **Doğru anladın, yanıt öner** ile soruyu ve yorumu ikinci kez gönderebilirsin. Bu yanıt doğrulanmamış bir öneridir. Alternatif olarak **Öneriyi kullan** ile önerilen çalışmayı açabilirsin. Model ölçüm, koşul veya deney sonucu kaydetmez. Alıntının metinde geçmesi, modelin bağlamı doğru anladığını garanti etmez.

![Üretim partileri için örneklem önerisi](docs/tr/goals.png)

**Yol öner** Türkçe ve İngilizce yerel kurallarla çalışır. Amaç belirsizse soruyu netleştir veya kendin seç. Cümledeki sayılar soruda kalır. Ağaç sayısı tek başına ürün kaybını belirlemez. Senaryo olasılıklarını, kayıpları, eşiği ve başlangıç ağırlığını sen girersin. Hesaptan önce varsayımları gözden geçir. İlk soru yerel kayıtta korunur.

- `n^2 > n` yazarak ifadeyi incele ve 1–100 arasındaki tam sayılarda karşı örnek ara. Sonlu tarama genel geçerliliği kanıtlamaz. `prime(97)` için ifadeyi gözden geçirip ayrı bir Lean denetimi isteyebilirsin.
- “BSD” yazıp öneriyi onayladığında ilgili deney açılır. Girdileri, koşulları ve bağımsız gözlemleri kendin belirt. Beş şablonda da soru ve ölçüm ayrı tutulur.
- İki öngörüyü kıyaslamak için **Açıklamaları karşılaştır** seçeneğinde `A | 12` ve `B | 18` ifadelerini ayrı satırlara yaz. Olay ve birim aynıysa onayla. **Gerçek sonucu gir** ile 14 kaydettiğinde farkları 2 ve −4 olarak görürsün. Tek gözlem nedeni belirlemez.

Görünürlük, gelecek tahmini ve sınıflandırma hesapları yalnızca aynı seri ve koşullarda açıkça onayladığın bağımsız gözlemlerle güncellenir. Kendi sorunda yüklediğin örnek alıştırma olarak işaretlenir. Modele veri göndermek ayrı bir seçimdir.

## Bölgesel planları karşılaştır

“İki bölgede enerji ve su açığını hangi plan azaltır?” gibi bir soru yazıp **Bölgesel planları karşılaştır** düğmesine bas. **Örneği incele** ile [temsili tabloyu](examples/regions.csv) aç. Verileri ve varsayımları inceledikten sonra kutuyu işaretle ve **Karşılaştır** düğmesine bas. Dosya modele gönderilmez. Soru rapora eklenir. Hangi ölçütlerin kullanılacağını aşağıdaki hesap belirler.

![İki bölgeli temsili plan karşılaştırması](docs/tr/regions.png)

Örnekte 20 M bütçeyle A ve B kalır. A en ucuz plandır. B, 15 M karşılığında elektrik açığını giderir. Su açığı en kötü durumda ikisinde de 15/105 olur. D, B'den pahalıdır ve elektrik açığı daha büyüktür. Bütçeyi 25 M yapıp tekrar onaylarsan C de seçeneklere girer. C her iki açığı da giderir. M temsili bir bütçe birimidir.

**CSV / JSON aç** ile kendi tablonu yükle. UTF-8, virgülle ayrılmış başlıkları örnekle aynı sırada olan CSV veya aynı anahtarlarla JSON nesneleri dizisi kullan. Her plan, senaryo, yıl, bölge ve kaynak birleşimi için tam bir satır gerekir. Eksik ölçüme sıfır yazma.

| Alan | Anlamı |
|---|---|
| `plan,scenario,year,region` | Alternatif, senaryo, dört basamaklı yıl ve bölge kimliği |
| `resource,unit` | Kaynak ve o kaynak için bütün tabloda aynı ölçü birimi |
| `supply,demand` | Yıllık arz ve talep. Gerekirse daha küçük birime çevirip negatif olmayan tam sayılar kullan. |
| `cost` | Bu satırın ek maliyeti. Her harcamayı ilgili plan ve senaryoda yalnızca bir kez yaz. Bütçe ile aynı fiyat bazı ve birimi kullan. |
| `links` | Yıllık tek yönlü aktarım sınırları. Örneğin `R2=25;R3=10`. Boşsa çıkış yoktur. |
| `source` | Kaynak, sürüm veya tarih. Temsili veride `synthetic` yaz. |

Yıl ve kaynak başına önce yerel ihtiyaç karşılanır. Kalan arz, belirtilen ağda toplam açığı en aza indirecek şekilde aktarılır. Depolama, iletim kaybı ve sektörler arası etki hesaba katılmaz. Bölgesel dağılım tek olmayabilir. Her plan için en yüksek senaryo maliyeti ve her kaynağın yıllar ve senaryolar boyunca en yüksek açık oranı karşılaştırılır. Talep sıfırsa açık payı sıfır kabul edilir. Her ölçütte en az aynı, birinde daha iyi olan bütçe içi alternatif varsa plan elenir. Senaryo olasılığı veya siyasi öncelik varsayılmaz.

**Raporu kaydet** ile soruyu, girdileri, dosyanın SHA-256 değerini, varsayımları ve sonuçları yerel JSON olarak sakla. Rapor ham girdileri içerir. Yeniden hesaplamak için özgün tabloyu sakla. Sınırlar 8 MB, 30.000 satır, 100.000 bağlantı, 60 plan, 100 senaryo, 100 yıl, 200 bölge ve 30 kaynaktır. Gerçek ülke verileriyle doğrulama henüz yapılmadı.

## İlk tahminini yap

1. **Bir miktarı tahmin et** düğmesine bas. **Hangi soruya yanıt arıyorsun?** listesinden **Yarın ne olabilir?** seçeneğini aç.
2. **Hiçbir şeyim yok, bana yol göster** ile dört örnek senaryoyu yükle. Her satırda bir olasılık ve kayıp sayısı bulunur. Alıştırma için seri adını ve koşulları boş bırakıp **Devam et** düğmesine bas.
3. Bu örnekte senaryoların birbirini dışladığını ve bütün olasılıkları kapsadığını kabul ediyoruz. **Evet** ve ardından **Sonucu göster** düğmesine bas. Gerçek bir çalışmada emin değilsen **Bilmiyorum** ile ilerleyebilirsin. Sistem bu koşulu yeniden kontrol etmeni önerir.

![Beklenen kayıp 40, en olası kayıp 10 ve 100’ü aşma olasılığı yüzde 5](docs/tr/forecast.png)

En olası kayıp 10, olasılıklarla ağırlıklandırılmış ortalama 40’tır. Yalnızca 220 kayıplı senaryo 100 eşiğini aşıyor. Bu nedenle eşiğin aşılma olasılığı %5’tir. Bu sonuçlar girilen senaryolara bağlıdır.

- **Neden bu sonuç?** bölümünde **Kısa gerekçe**, **Kanıtları göster** ve **Teknik ayrıntı** seçeneklerini incele. **Güveni nasıl artırırım?** ile önerilen adıma geç.
- Gözlemin varsa **Gerçek sonucu gir** düğmesine bas. Örneğin 35 yazıp **Kaydet ve karşılaştır** seçeneğini kullanırsan gerçek değer ile tahmin arasındaki fark −5 çıkar. Sonucu henüz bilmiyorsan **Adımı atla** ile ilerle.
- **Araştırma kaydını dışa aktar** ile özeti Markdown olarak kaydet. **Aynı seride yeni ölçüm** ile aynı çalışmanın girdilerini tekrar aç.

## Aynı menüdeki diğer seçenekler

| Menü seçeneği | Ne hesaplanır? |
|---|---|
| Ölçümlerin ortalaması | Ortalama ve gözlenen aralık. Yeni bir ölçümün bu aralıkta kalacağı garanti edilmez. |
| Şu an kaç tane var? | Gözlenen sayı ve tam sayım için gereken beş koşul. |
| Ne kadarı açıklanamıyor? | Eklenen, alınan ve kaybolan miktarlardan sonra açıklanamayan fark. Sayım hatası da fark doğurabilir. |
| Birkaç ölçümden toplamı tahmin et | Grup büyüklüklerine göre ağırlıklandırılmış toplam ve sonraki ölçüm önerisi. |
| Görünmeyenleri hesaba kat | Görülen sayının görünürlük oranına bölünmesiyle bulunan tahmin ve oran sınırlarına bağlı aralık. |
| Ortak bir olay riski nasıl değiştirir? | 10.000 benzetimde ortak olayların ve grup etkilerinin kayıplara etkisi. |
| Koşullar zararı nasıl etkiler? | Girdiğin katsayılarla hesaplanan ağırlıklı toplam. |
| Hangisi daha olası? | Gözlemle güncellenen sınıf olasılıkları. |
| Kaç farklı tür olabilir? | Gözlenen tür sayısı ve seyrek görülen türlerden hesaplanan Chao1 tahmini. |

### Geri bildirim ve gizlilik

**Kaydet ve karşılaştır** bilgileri `~/.langlands-solver/feedback.jsonl` dosyasına düz metin olarak ekler. İki dil aynı dosyayı kullanır. Hassas bilgi girme. Görünürlük, senaryo ve sınıflandırma hesaplarında **Seri adı** ile **Koşullar** alanlarını doldur. Varsayımlar geçerliyse ve bağımsız bir ölçüm yaptıysan **Bağımsız gözlem · aynı koşullardaki yeni tahminlerde kullan** kutusunu işaretle.

Dil değiştirirken seri adını, koşulları ve sınıf veya senaryo tanımlarını aynı tut. Örnek verileri gerçek seriye ekleme. Yerel hesaplar güncellenir, dil modeli eğitilmez. [Ölçüm, geri bildirim ve çevrimdışı cihaz örnekleri](docs/estimation.md) bölümünde ayrıntılar bulunur.

## Deney defteri

Hedef ekranında **Deney defteri** düğmesine bas. Teorem veya formül burada gözlemle karşılaştırılabilecek bir tahmin üretir. **Bu istatistik teoremi kanıtlamaz; hangi senaryoda güvenilir olduğunu ölçer.** “Tuttu” yalnızca incelenen değerlerin uyuştuğunu bildirir. Kayıtların seçim biçimi, ölçüm hataları ve eksik koşullar oranı etkiler.

1. Üst listeden bir şablon seç. **Örnek yükle** ile biçimi incele. Örneği düzenlesen de istatistiğe girmez. Kendi verin için **Yeni deney** ile boş bir form aç.
2. Teorem adını, girdileri, bağımsız gözlemi ve ölçüm yöntemini yaz. Örneğin A şablonunda eğri için `[-1,0]`, asallar için `5,7` gir. 5 asalında 8 nokta sayılır ve tahmin `5+1−8 = −2` olur. Ayrı bir kaynaktan aldığın katsayıları `5:-2,7:0` biçiminde yaz. Tahmini gözlem olarak kopyalama.
3. **Tahmini ve gözlemi karşılaştır** ile farkları incele. Koşulları **Evet**, **Hayır** veya **Bilmiyorum** olarak işaretle. Koşullar karşılaştırmayı bağlama yerleştirir. Bir koşulun geçerliliğini karşılaştırmanın kendisi göstermez.
4. Fark varsa ölçüm hatası, eksik koşul veya karşı örnek adayı seçebilirsin. Emin değilsen sınıflandırmayı boş bırak. **Sonucu ve sınıflandırmayı onaylıyorum** kutusunu işaretleyip **Deneyi kaydet** düğmesine bas. Model tahmin, gözlem, sonuç veya sınıflandırma yazamaz.
5. **İstatistikler** içinde teorem, koşul, fark ve kayıt sekmelerini incele. Her deney bir kez sayılır. Bir asal için fark bulunması deneyin tamamını “Tutmadı” yapar. Hiç fark yoksa ve istenen bir ölçüm eksikse sonuç “Belirsiz” olur. Oran, tutan deney sayısının örnekler ve yeniden incelenecek kayıtlar çıkarıldıktan sonra belirsizler dahil kalan deney sayısına bölümüdür. Koşul satırları da deney düzeyindedir. Örneğin `divides_level@5` satırı yalnız 5 asalına ait bir başarı oranı vermez. Aynı teorem için tutarlı bir ad kullan.

| Şablon | Hesabın kapsamı |
|---|---|
| A · Eliptik eğri / BSD | `[a,b]` kısa Weierstrass denklemi veya `[a1,a2,a3,a4,a6]` kullanılır. Kısa tam sayılı modelde isteğe bağlı abs(x) sınırıyla iki katının x koordinatı tam sayı olmayan bir nokta aranır. Nagell–Lutz ile rank ≥1 elde edilir. Nokta bulunamazsa sonuç belirsizdir. Yalnızca LMFDB etiketi girersen sayımı elle ver. Analitik rank için s=1 noktasındaki sıfır mertebesini gir. Daha az bağımsız nokta bulmak belirsizdir. Eşitlik bile üst sınırı kanıtlamaz. |
| B · Galois ve otomorfik katsayılar | Polinomu en yüksek dereceden başlayarak yaz. Örneğin `[1,0,-2]` için 5 asalında desen `[2]`, 7 asalında `[1,1]` olur. Permütasyon izi doğrusal çarpan sayısı, standart iz bundan bir eksiktir. Başka temsiller için beklenen izleri belirt. Tekrarlı çarpanlar belirsiz kalır. |
| C · Sıfırlar ve büyüme | Örneğin `2*n^((k-1)/2)` ile mutlak katsayıları karşılaştır. En yakın indis ve sınır eksi büyüklük kaydedilir. Sıfırlar için normalizasyonu, doğruyu, toleransı ve arama yöntemini açıkla. Sayısal sapma yalnızca adaydır. |
| D · Motif / varyete | Weierstrass eğrilerinde yerel sayım yapılır. Boyutu 1 olan eğrilerde zeta payı `P(T)=1+c₁T+…` için `N=q+1+c₁` ve katsayı karşılıklılığı sınanır. Diğer varyetelerde bağımsız beklenen ve gözlenen sayıları gir. |
| E · Ağırlık 0 veya 1 | a+b√d için `[a,b,d]` gir. Örnek olarak `["1/2","1/2",5]` kullan. İrrasyonel ikinci derece sayılarda iz ve norm tam sayı olmalı. Rasyonel girdiler için cebirsel tam sayılığın karşılığı tam sayılıktır. Beklenen sonlu iz listesini girersen üyelik de sınanır. Sonlu örneklerden temsilin sonlu görüntülü olduğu çıkarılamaz. |

**Şablon öner** girdiğin Türkçe veya İngilizce sorudaki ayırt edici ifadeleri cihazda arar. Birden fazla aday çıkarsa mevcut form korunur. Uygun boş formu açmaya sen karar verirsin.

Canlı karşılaştırma için yeni deneyde A şablonuna `11.a1` etiketi ve `2,3,5,7` asallarını yaz. **LMFDB** düğmesini seçip yeni form etiketi olarak `11.2.a.a` gir. İsteği onayla ve forma eklemeden önce değerleri incele. Yalnızca etiketler gönderilir. Kayıtta adresler, alınma zamanı ve seçilen değerler saklanır. Etiket eşleşmesi matematiksel karşılıklılığı göstermez. Veritabanındaki rank bağımsız nokta araması yerine kullanılmaz. Elle eklediğin ölçümlerin yöntemini ayrıca yaz. Nokta araması yoksa rank karşılaştırması belirsiz kalır. B, C ve E şablonlarında da seçtiğin bir boyutlu yeni formdan katsayı alabilirsin. Çakışan veriler reddedilir. Aktarılan veriyi değiştirmek için yeni deney aç.

**Tüm kayıtlar** altında **Dışa aktar · JSON / CSV** ve **İçe aktar · JSON / CSV** ile güvendiğin defter kayıtlarını taşı. CSV hücrelerinde JSON değerleri bulunur. Örnekler ve bağlantılar korunur. Aynı kayıt atlanır, kimlik çakışırsa işlemin tamamı geri alınır. Onaydan önce incele. Değerler yeniden hesaplanmaz. Sınır 8 MB ve 10.000 kayıt.

**Aylık geçmiş** deneyleri UTC ayına göre gruplar. Teoremi seçince sırasıyla tutan, tutmayan ve belirsiz kayıt sayılarını, toplamı ve tutma oranını görürsün.

**İstatistikler → Bağlantılar** sekmesinde bir deneyi ve dayandığı önceki deneyi seç. **Bu eski deneye bağla** işlemini onayla. Bağlantıları sen belirlersin. Yeni bir gözlem bir yanıtı çürütürse ilk deneyde o yanıtı seç ve **Yanıtı çürütüldü olarak işaretle** işlemini onayla. Bu deney ve ona doğrudan veya dolaylı olarak bağlı deneyler **Yeniden incelenecek** olarak işaretlenir. Geçmiş sonuçlar korunur. **Çürütme işaretini kaldır** işlemi, başka inceleme nedeni kalmadıysa kayıtları yeniden oranlara dahil eder.

Öneri sırasıyla inceleme bekleyen kayıtlara, bilinmeyen koşullara, farklara, eksik gözlemlere ve en az sınanan gruba öncelik verir. Sayılar aynı şablon ve teorem grubunda sorunun kaç kez görüldüğünü, grup tekrarı içinse grubun tüm gerçek deneyler içindeki payını gösterir. **Yeni sınama başlat** girdileri ve teorem adını kopyalar. Gözlemleri, kaynakları ve yanıtları yeniden gir.

C için form alanına `Riemann zeta`, başlangıca `0.6,14` gir. Sınırlı Newton araması 35 ve 60 basamakta çalışır. İki kalıntı da 1e−25 altında olmalı ve kökler 1e−20 içinde uyuşmalı. Kritik çizgiye uzaklık 1e−18 üzerindeyse yalnızca sayısal aday kaydedilir. Bu kontrol belirsiz kalır.

D için eğri alanını boş bırak. Varyeteye xy=1 için `FpAffine:[[1,1,1],[-1,0,0]]` veya XZ=Y² için `FpProjective:[[1,1,0,1],[-1,0,2,0]]` yaz. Her satır bir terimin katsayısını ve sırasıyla üslerini verir. Terimlerin toplamı sıfıra eşitlenir. Beklenen sayıları bağımsız gir. Projektif denklem homojen olmalı. Düzgünlük, boyut ve zeta ilişkisi otomatik çıkarılmaz.

Yerel asal sınırı 2003, polinom derecesi en fazla 12, liste uzunluğu en fazla 40’tır. D şablonunda asal olmayan asal kuvvetlerinde q ≤ 125 desteklenir. Tekil indirgemeden otomatik iz çıkarılmaz. Etiket üzerinden otomatik ağ isteği yapılmaz. Desteklenmeyen hesaplar için **Elle karşılaştır** ile tahmin ve gözlemi metin olarak gir. Metinler birebir karşılaştırılır. Kesirleri listelerde çift tırnak içine al.

Onaylanan her kayıt `~/.langlands-solver/experiments.sqlite3` dosyasına ayrı bir işlemle yazılır. Bu dosya normal tahmin geri bildiriminden ayrıdır. Bozuk JSON satırları sayılıp atlanır. Örnekler kayıtlarda görünür, istatistiklerden çıkarılır. Girilen değerler ve ham kayıt anahtarları çevrilmez.

## Uzman modu

**Uzman modu** ile model ayarlarına, biçimsel denetimlere ve dış veri araçlarına ulaşabilirsin. Çalışmana dönmek için **← Basit moda dön** düğmesini kullan. Kullanıcı girdileri, model yanıtları ve araçların ham çıktıları özgün dilinde kalır.

![Türkçe uzman panelinde model ayarları, hesap ve denetim araçları](docs/tr/expert.png)

### İnternet gerektirmeyen kontroller

- **Problemi düzenle** ile “Selberg varsayımı ve Maass formları nasıl ilişkilidir?” yaz. **Kaynak bul** yerel dizindeki eşleşmeleri gösterir. Eşleşme, kaynağın iddiayı desteklediği anlamına gelmez.
- **Karşı örnek ara** ile `n^2 <= 2*n` ifadesini 1’den 100’e kadar tüm tam sayılar için sına. İlk karşı örnek n=3 olur. Sol taraf 9, sağ taraf 6’dır. Yalnızca asal sayıları da seçebilirsin. Sonlu aralıkta karşı örnek bulunmaması genel kanıt sağlamaz.
- **Parametreler** ile n=7, k=2 ve ε=0.01 belirle. **Formülü işle** ile `2*n^((k-1)/2)` ifadesini hesapla. Sonuç yaklaşık 5,2915’tir. **Sınırı çiz** formülü görselleştirir. Asalın seviyeyi bölmediğini denetlemez.
- **Formülü diz** bir formül önizlemesi, **L-fonksiyonları** ise kritik doğru üzerinde sayısal bir grafik açar. Örneklenen küçük değerler sıfırların yerini veya katlılığını kanıtlamaz.

### Model ve dış veriler

1. Sağlayıcıyı ve model adını seç. Gerekiyorsa API anahtarını gir. **Bağlantıyı sına** gerçek bir istek gönderir. Ücret oluşabilir.
2. **Problemi düzenle** ile sorunu gir. **İddiayı parçala** modelden gerekçe, formül ve iddia içeren adımlar ister. **Geçmiş** son yanıtların özetlerini gösterir.
3. **Otomatik hesap** formülleri yerel olarak işler. **Formül döngüsü** problemi ve hesap örneklerini yorumlaması için modele iletir. **Adımları düzenle** ile değişiklik yaptıktan sonra **Adımları denetle** ile yerel kontrolleri yeniden çalıştır.
4. **Modelleri karşılaştır** soruyu iki model yapılandırmasına iletir. **Eleştir** için farklı bir model seç. Onay verirsen rapor seçilen sağlayıcıya gönderilir.
5. **LMFDB sorgusu** ile `11.a1` etiketini dene. **LMFDB öner** problemden en fazla üç aday iletken çıkarır. **Sonucu oluştur** raporu gösterir, **MD dışa aktar** dosyaya kaydeder.

**Oturumu kaydet** girdileri, geçmişi ve raporu düz metin olarak saklar. API anahtarı alanı kaydedilmez. **İptal** bekleyen sonuçları bırakır. Başlamış istekler arka planda tamamlanabilir. **Sage çalıştır** yerel kodu kullanıcı yetkilerinle çalıştırır. Yalnızca güvendiğin kodu çalıştır.

### Lean ile denetim

Git kurulu ve birkaç GB boş disk alanı bulunan güvenilir bir makinede **Lean kur** düğmesiyle indirmeyi başlat. İlk kurulum internet gerektirir. Ardından **Lean 4** ile `2 * 3 = 6`, `(x+y)^2 = x^2 + 2*x*y + y^2` veya `n != 0 => n/n = 1` ifadelerini dene. Son örnekte sıfırdan farklılık koşulu ifadenin parçasıdır.

Denetim yalnızca gösterilen ifadeye uygulanır. Zaman aşımı veya başarısız bir kanıt denemesi, ifadenin yanlış olduğunu göstermez. **Oturumu aç** sonrasında yerel kontrolleri yeniden çalıştır.

## Testler

`python -m unittest -v` testleri çalıştırır. Tk testleri için grafik masaüstü veya sanal ekran gerekir. `python desktop_check.py` düğmeleri, iptali, kaynak aramayı ve grafiği denetler. İki dilde toplam yedi ekran görüntüsünü yeniler. Başka pencerelerin görüntüye girmemesi için ayrı bir ekran kullan.

### Masaüstü ZIP paketi

Hedef işletim sisteminde `python package_desktop.py --smoke` komutu `dist/` altında paket oluşturur ve geçici dizinde iki defter dilini sınar. Masaüstü oturumu veya Xvfb gerekir. Paketi aç, bağımlılıkları kur ve `python langlands_solver.py` çalıştır. Başlatıcılar Windows için `start.cmd`, macOS için `start.command`, Linux için `start.sh` dosyalarıdır. Python, Tk, Lean ve erişim anahtarları pakete dahil değildir.

### Kaynak bağlantılarını okuma

**Kaynak bul** her tam adı ayrı arar. Metinde bulunmayan adlar için dışa aktarılan Lean türlerine bakar. Örneğin `LocalLanglandsTheory.Datum.IsLanglands` koşulu `Results.grandRiemann` içinde `type_of%` üzerinden yer alır. Bu dolaylı bağlantı asıl bildirimin altında gösterilir. Dış tablodaki 259 adın tamamında beklenen bildirim kümeleriyle eşleşme sağlandı. Aynı tablo geliştirme sırasında kullanıldı. Bu ölçüm doğal dildeki bir soruya uygunluk veya bir teoremin doğruluğu hakkında kanıt sunmaz.

### Kör kaynak değerlendirmesi

UTF-8 kullanan bir kabukta `python review_questions.py > review.json` ile form oluştur. Bağımsız değerlendirici sıralamayı görmeden dokuz tanımı inceleyebilir. Değerlendirici ve veri kaynağı alanlarını doldurup her soru için kabul edilen satırları, uygun kaynak yoksa boş listeyi girer. `python review_questions.py --score review.json` ilk sıranın isabet oranını, olumsuz örnekleri ve olumlu sorularda ilk üç sonuç için ortalama ters sırayı verir. Beyan edilen bilgiler bağımsızlığı kanıtlamaz.

### Gözlemden sınamaya

“Örüntü ara” yazıp **Yol öner** ve **Öneriyi kullan** düğmelerine bas. Sorunu, ölçüm birimini, sırayla 4–100 ölçümü ve kaç yeni değerle sınayacağını (1–10) gir. **Önerileri üret** ilk verileri sabitler. Tam uyuşan sabit fark, ikinci fark, oran veya tekrarlanan blok önerilerinden birini seç. Kural seçiminde kullanmadığın gözlemleri ve kaynağını girip ayrımı onayla. Örneğin `1 4 9 16 25` dizisinde sabit ikinci fark kuralı 36 öngörür. Yeni gözlem 37 ise fark 1 olur.

**İstatistikler → Farklar** içinde tutmayan deneyi seç. **Koşulları yeniden incele** ile yeni bir sınama başlat. Önce yanıtı bilinmeyen koşul gösterilir. Yoksa aynı girdi ve tahminle tutmuş bir deneyden koşul önerilebilir. Yeni soru ancak onayla eklenir. Nedeni ve koşulun yanıtını sen değerlendirirsin.

`x > 0, y > 0 => x*y <= 5` için −10 ile 10 arasındaki tam sayı aramasını onayla. İlk karşı örnek mutlak değerler toplamını en aza indirir. Eşitlikte sözlük sırası kullanılır. Ek serbest metin koşulu varsa tarama yapılmaz. **Bağlantılar** altında **Bağlantı grafiği** ile dayanaklardan bağlı deneylere ilerle. Yöntemi ve koşulları görmek için düğüme tıkla.

**İstatistikler → Tüm kayıtlar → Kuralları karşılaştır** aynı şablon, ortak girdi ve gözlemle kaydedilen farklı kuralları gruplar. Örneğin aynı formda iki farklı katsayı sınırı dene. Her kuralın koşullarını ayrı incele. Örnekler, inceleme bekleyenler, elle karşılaştırmalar ve belirsiz deneyler bu görünümün dışında kalır.

`python research_metrics.py` kayıtları değiştirmeden rapor üretir. Alternatif dosyalar için `--ledger` ve `--feedback` kullan. Uygun deneylerin ilk üçte ikisinden seçilen grubun sonraki uyuşmazlık oranını ilk grubunkiyle karşılaştır. İki grubun örnek sayılarına bak. Geçmiş kayıtlar tek başına ölçüm seçiminin etkisini kanıtlamaz. Eşik tahminlerinde Brier kaybı (düşük değer daha iyi) ve on olasılık diliminde gözlenen oranlar %95 Wilson aralıklarıyla verilir. Boş dilimler gösterilmez. Bağımsız gözlemler ve doğru zaman damgaları gerekir. Veri yoksa puan verilmez.

Desteklenen bir eşitsizlikte ilk yöntem başarısız olursa yerel Lean denetleyicisi kalan süre içinde karelerin negatif olmadığını kullanarak bir kez daha deneyebilir. Önerme ve varsayımlar aynı kalır. Deneme listesini, üretilen kodu ve aksiyom raporunu incele. Yöntemin başarısızlığı önermeyi çürütmez.

**İstatistikler → Tüm kayıtlar** altında deneyi seçip **Yeniden hesapla** düğmesine bas. Yeni kayıtlar local-v1 girdi sürümünü taşır. Tahmin, gözlem, sonuç ve farklar karşılaştırılır. Eski kayıt değişmez. Dış kaynaklardan alınmış değerler çevrimdışı kullanılır. Bu işlem ölçümü yinelemez, varsayımları ve kaynağı doğrulamaz, eski yazılımı kurmaz. Sürüm bilgisi olmayan kayıtlar okunabilir.
