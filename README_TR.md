# Stok Yönetim Sistemi

**IBM PC/XT sınıfı makineler (Intel 8088)** için metin kipinde çalışan bir
stok (envanter) yönetim programıdır. Tamamen 8088 assembly dilinde,
[flat assembler (FASM)](https://flatassembler.net) için yazılmıştır.
**MDA, CGA, Hercules, EGA, PGC, MCGA ve VGA** görüntü bağdaştırıcılarında
her zaman aynı siyah üzerine yeşil görünümle çalışır.

## Özellikler

- DOS 2.0 veya üstü ve yaklaşık 128 KB RAM bulunan bir 8088 üzerinde çalışır;
  yalnızca 8086/8088 komutlarını kullanır.
- Doğrudan metin belleğine yazar (bkz. [Görüntü bağdaştırıcıları](#görüntü-bağdaştırıcıları)).
- Ürün koduna göre sıralı tutulan en fazla 1000 ürün.
- Bölümler yalnızca F1-F10 işlev tuşlarıyla seçilir; ok tuşlu bir menü
  yoktur. F11 ve F12 kullanılmaz; F7 ve F8, seçenekleri rakam tuşlarıyla
  seçilen alt menüler açar:

| Tuş | Bölüm   | Açıklama |
|-----|---------|----------|
| F1  | Search  | Yazdıkça ürünleri koda veya ada göre süzer (büyük/küçük harf ayrımı yapmaz). PgUp/PgDn sonuçlar arasında sayfa çevirir, Esc aramayı temizler. |
| F2  | Add     | Yeni bir ürün ekler. |
| F3  | Update  | Bir ürünü koduyla yükler ve düzenler. `+n` veya `-n` biçimindeki bir miktar stoğa ekler veya stoktan düşer; kodun değiştirilmesi ürünü yeniden sıralar. |
| F4  | Delete  | Bir ürünü koduyla bulur, gösterir ve siler (isteğe bağlı olarak bir Y/N onayından sonra). |
| F5  | Config  | `STOCK.CFG` dosyasında saklanan ayarları düzenler. |
| F6  | Help    | Tuş özeti ve program hakkında bilgi. |
| F7  | Reports | Alt menü: **1** stoğu azalan ürünler, **2** stoğu tükenen ürünler, **3** stok değeri (toplam miktar ve miktar x fiyat). Listelerde PgUp/PgDn ile sayfa çevrilir, Esc menüye döner. |
| F8  | Tools   | Alt menü: **1** `DATA.DAT` dosyasını diskten yeniden yükler, **2** veritabanını `DATA.BAK` dosyasına yedekler, **3** görüntü bağdaştırıcısı bilgileri. |
| F9  | Save    | `DATA.DAT` dosyasını hemen yazar. |
| F10 | Exit    | Programdan çıkar (kaydedilmemiş değişiklikleri kaydetmeyi önerir). |

Programın arayüzü İngilizcedir; bölüm adları ekranda yukarıdaki gibi
görünür. Alttaki tuş çubuğu tuşları alışılmış DOS biçiminde gösterir
(`1Search 2Add ... 10Exit`, sayı işlev tuşunu belirtir).

Formlarda: **Enter/Tab** sonraki alana, **Shift+Tab** önceki alana geçer,
**Backspace** siler, **Esc** iptal eder. **Son alanda Enter** tuşuna basmak
formu kaydeder. Fiyat alanında ondalık nokta yerine virgül de yazılabilir.

F7 ve F8 alt menülerinde rakam tuşları bir seçenek seçer, bir seçeneğin
içindeyken **Esc** menüye döner. F1-F8 başka bir bölüme geçer, F9 kaydeder
ve F10 her yerden, alt menülerden de, çıkış yapar.

İleti satırındaki Y/N soruları (silme, yeniden yükleme, çıkmadan önce
kaydetme) **Y**, **N** veya **Esc** ile yanıtlanmalıdır; bir soru açıkken F9
kaydetmez. Çıkmadan önce kaydetme sorusunda bir bölüm tuşuna
(F1-F8) basılırsa çıkış iptal edilir ve o bölüm açılır.

Miktarı ayarlanan düşük stok düzeyinde veya altında olan ürünler arama
listesinde ve raporlarda parlak yazıyla gösterilir ve `LOW` olarak
işaretlenir.

## Dosyalar

### `DATA.DAT` - veritabanı (düz metin)

Her satırda bir ürün bulunur, alanlar `;` ile ayrılır:

```
# STOCK.COM database - one item per line:
# CODE;NAME;QUANTITY;UNIT;PRICE
```

| Alan     | Kurallar |
|----------|----------|
| CODE     | Zorunlu, benzersiz, en fazla 10 karakter: `A-Z 0-9 - _ . /` (büyük harfle saklanır). Daha uzun bir kod satırı geçersiz kılar. |
| NAME     | Zorunlu, en fazla 30 karakter (daha uzun adlar kısaltılır) |
| QUANTITY | 0-65535 (baştaki sıfırlara izin verilir) |
| UNIT     | En fazla 6 karakter, örneğin `PCS`, `BOX`, `M` (daha uzun birimler kısaltılır) |
| PRICE    | En fazla 7 basamak ve 2 ondalık, ondalık ayırıcı olarak `.` veya `,`; `0.00` biçiminde saklanır |

Alanların çevresindeki boşluklar kaldırılır. `#` ile başlayan satırlar ve
boş satırlar yok sayılır. 127 karakterden uzun (veya NUL baytı içeren) bir
satır, son alanları tam olarak okunamayacağından geçersizdir. Ad ve
birimlerde DOS kod sayfasının ulusal karakterleri kullanılabilir (örneğin
CP857'deki Türkçe harfler). Dosya yoksa program boş bir veritabanıyla
başlar.

Geçersiz ve yinelenen satırlar yükleme sırasında atlanır ve ileti satırında
sayıları bildirilir. Bu satırlar kaybolmaz: böyle bir yüklemeden sonraki ilk
kayıt eski `DATA.DAT` dosyasını `DATA.BAK` olarak saklar; böylece atlanan
satırlar orada düzeltilip geri kopyalanabilir.

### `DATA.BAK` - yedek

F8, 2. seçenek (bellekteki veritabanının bir kopyası) veya yükleme sırasında
satırlar atlandıktan sonraki ilk kayıt (eski `DATA.DAT`, bkz. yukarısı)
tarafından yazılır. Daha eski bir `DATA.BAK` dosyasının yerini alır.

### `STOCK.CFG` - yapılandırma (düz metin)

```
COMPANY=
LOWSTOCK=10
CONFIRM=YES
AUTOSAVE=YES
```

| Anahtar  | Anlamı |
|----------|--------|
| COMPANY  | Başlık çubuğunda gösterilen şirket adı (en fazla 30 karakter, varsayılan olarak boş) |
| LOWSTOCK | Miktarı bu düzeyde veya altında olan ürünler `LOW` olarak işaretlenir |
| CONFIRM  | `YES`/`NO` - bir ürünü silmeden önce sorar |
| AUTOSAVE | `YES`/`NO` - her değişiklikten sonra `DATA.DAT` dosyasını yazar; `NO` ile F9 kullanılır veya çıkarken kaydedilir |

`;` veya `#` ile başlayan satırlar açıklamadır. Dosya yoksa varsayılan
değerlerle oluşturulur; var olan ama okunamayan bir dosya değiştirilmeden
bırakılır ve varsayılan değerler kullanılır.

### Güvenli kayıt

`DATA.DAT`, `DATA.BAK` ve `STOCK.CFG` önce `STOCK.$$$` dosyasına yazılır; bu
dosya ancak tamamen yazıldıktan sonra asıl dosyanın yerini alır. Bu yüzden
dolu bir disk veya bir yazma hatası önceki sürümü hiçbir zaman bozmaz.
Program çalışırken Ctrl+C ve Ctrl+Break yok sayılır; DOS 3.1 ve üstünde
disk hataları (DOS'un bir dosyayı kapatırken bildirdikleri de) "Abort,
Retry, Fail?" sorusu yerine ileti satırında bildirilir. `DATA.DAT` var olup
okunamıyorsa program, eksik bir veritabanıyla başlamak yerine hiçbir şeyi
değiştirmeden durur.

## Görüntü bağdaştırıcıları

Bağdaştırıcı başlangıçta algılanır (VGA/MCGA ve EGA BIOS çağrıları, geçerli
görüntü kipi, Hercules dikey eşzamanlama biti ve PGC iletişim arabelleği).
İki bağdaştırıcı takılıysa kullanımda olan seçilir. F8, 3. seçenek sonucu
gösterir.

| Bağdaştırıcı | Metin kipi | Görünüm |
|--------------|------------|---------|
| MDA, Hercules | 7 (`B000:0000`) | tek renkli öznitelikler: normal, parlak, altı çizili, ters |
| Tek renkli monitörlü EGA / VGA | 7 (`B000:0000`) | yukarıdaki gibi |
| CGA, PGC (CGA öykünmesi), renkli monitörlü EGA, MCGA, VGA | 3 (`B800:0000`) | siyah üzerine yeşil: yeşil, açık yeşil, yeşil üzerine siyah; renkli bağdaştırıcılar altı çizemediğinden giriş alanları `_` ile doldurulur |

Renkli bir EGA/VGA, program başlatıldığında 7. kip etkin olsa bile her
zaman 3. kipe alınır; böylece ekran siyah üzerine yeşil kalır.

CGA'da ekrana yapılan her yazma yatay geri dönüşü bekler; bu sayede özgün
IBM CGA'da "kar" görülmez. Başlangıçta etkin olan görüntü kipi çıkışta geri
yüklenir (43 veya 50 satır kipindeki bir EGA/VGA 25 satırla döner).

## Derleme

Derleme için Linux'ta veya `make` bulunan herhangi bir sistemde FASM ve
(belgeler için) Python 3 gerekir:

```
make
```

Bu komut `bin` dizininde (depoda saklanmaz) şunları oluşturur:

| Dosya | İçerik |
|-------|--------|
| `STOCK.COM`    | Program |
| `READMEUS.TXT` | Amerikan İngilizcesi belgeler (CP437) |
| `READMEUK.TXT` | İngiliz İngilizcesi belgeler (CP437) |
| `READMETR.TXT` | Türkçe belgeler (CP857) |

Metin dosyaları `README_*.md` dosyalarından `tools/md2txt.py` ile üretilir
(78 sütunda kaydırılır, CR/LF satır sonları); böylece DOS'ta `TYPE` veya
`MORE` ile okunabilir. `READMETR.TXT` dosyasındaki Türkçe harfler için
CP857 kod sayfası gerekir. `make clean` `bin` dizinini siler.

DOS'ta yalnızca program doğrudan FASM ile derlenebilir:

```
MD BIN
FASM SRC\STOCK.ASM BIN\STOCK.COM
```

## Çalıştırma

`STOCK.COM` dosyasını bir dizine kopyalayın ve `STOCK` komutunu oradan
çalıştırın. Veri dosyaları geçerli dizinden okunur ve oraya yazılır; ikisi
de gerektiğinde oluşturulur. Kayıt için, yazılan dosyanın fazladan bir
kopyasına (`STOCK.$$$`) yer gerekir.

DOSBox'ta bağdaştırıcı `machine=` ile seçilir (`hercules`, `cga`, `ega`,
`vgaonly`); DOSBox-X ayrıca `mda` ve `mcga` seçeneklerini sunar.

## Kaynak düzeni

| Dosya | İçerik |
|-------|--------|
| `src/STOCK.ASM`    | Giriş noktası, ana döngü |
| `src/CONST.INC`    | Sabitler, kayıt düzeni, makrolar |
| `src/VIDEO.INC`    | Bağdaştırıcı algılama, görüntü kipi, doğrudan metin çıktısı (CGA'da karsız), imleç, hoparlör sesi |
| `src/STRING.INC`   | Dizgi ve sayı yordamları (64 bitlik toplamlar dahil), dizgi oluşturucu |
| `src/FILEIO.INC`   | Arabellekli DOS dosya G/Ç |
| `src/DB.INC`       | Bellek içi veritabanı, `DATA.DAT` yükleme/kaydetme |
| `src/CONFIG.INC`   | `STOCK.CFG` yükleme/kaydetme |
| `src/UI.INC`       | Ekran çerçevesi, ileti satırı, klavye, alt menüler, form motoru |
| `src/SECTIONS.INC` | Search, Add, Update, Delete, Config, Help, Reports ve Tools bölümleri |
| `src/DATA.INC`     | Dizgiler, formlar ve değişkenler |
| `tools/md2txt.py`  | `READMEUS.TXT`, `READMEUK.TXT` ve `READMETR.TXT` dosyaları için kullanılan Markdown'dan düz metne dönüştürücü |

## Lisans

MIT - bkz. [LICENSE](LICENSE).

Telif hakkı (c) 2026 Ercan Ersoy. Claude Opus 5.5 modeli ile yazılmıştır.
