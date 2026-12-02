# Design Assistant — Kaynağa Dayalı HTML/CSS Üretici

**Repo:** `design-assistant`
**GitHub açıklaması:** A RAG-based assistant that generates and refines HTML/CSS from natural language, grounded in real design guidelines with cited sources.
**Tek cümleyle:** Kullanıcının doğal dille anlattığı arayüzü, gerçek tasarım rehberlerinden bulunan ilkelere dayanarak HTML/CSS'e çeviren (veya mevcut kodu düzenleyen) ve hangi kararı hangi kaynağa dayandırdığını gösteren web uygulaması.

---

## 1. Projenin amacı

İki temel kullanım:

1. **Yeni tasarım:** “Kitap yorumlarının paylaşıldığı bir sosyal medya ana sayfası oluştur.”
2. **Mevcut tasarımı düzenleme:** “Bu HTML/CSS içindeki görsel karmaşayı azalt, içerikleri koru.”

Kullanıcıya verilen çıktı:

- Kopyalanabilir ve indirilebilir HTML/CSS.
- Sonucun canlı önizlemesi (yalıtılmış `iframe`).
- Başlıca tasarım kararlarının kısa açıklaması.
- Kullanılan kaynaklar (başlık + bağlantı).
- Kullanıcı belirtmediği için yapılan önemli varsayımlar.

> [!IMPORTANT]
> **Ürün iddiası:** Kaynaklara dayalı tasarım kararlarıyla kod üretmek. Kusursuz tasarım veya tam erişilebilirlik garantisi vermek **değil**.

### Temel kavramlar (ilk kez yapanlar için)

| Kavram | Basitçe ne demek? |
|---|---|
| **RAG** (Retrieval-Augmented Generation) | LLM'e cevap üretmeden önce bir veritabanından ilgili bilgileri bulup vermek. Model “ezberinden” değil, verilen kaynaklardan yararlanır. |
| **İlke** | Bilgi tabanındaki en küçük birim. Örn. “Gövde metninde satır uzunluğu 45–75 karakter olmalı.” |
| **Embedding** | Bir metnin anlamını temsil eden sayı dizisi. Anlamca yakın metinlerin sayıları da yakındır. Böylece “okunabilir yazı” araması “satır uzunluğu” ilkesini bulabilir. |
| **FTS** (Full-Text Search) | Klasik anahtar kelime araması. PostgreSQL'de hazır gelir. |
| **pgvector** | PostgreSQL'e embedding saklama ve benzerlik araması ekleyen eklenti. |
| **Hibrit arama** | FTS + vektör aramasını birlikte kullanmak. Biri kelimeyi, diğeri anlamı yakalar. |
| **RRF** (Reciprocal Rank Fusion) | İki arama sonucunun sıralamalarını tek listede birleştirme formülü. Puanı “doğruluk olasılığı” değildir. |
| **Pydantic** | Python'da veri şeması tanımlayıp LLM çıktısının doğru formatta olup olmadığını kontrol eden kütüphane. |

---

## 2. MVP kapsamı

### Dâhil

- Tek sayfa veya tek bileşen üretimi.
- Mevcut tek sayfalık HTML/CSS üzerinde düzenleme.
- Türkçe kullanıcı istekleri (kaynaklar çoğunlukla İngilizce olabilir).
- Aşamalı büyüyen tasarım bilgi tabanı (önce ~50, hedef 500+ ilke).
- Hibrit arama (FTS + pgvector + RRF).
- Tek LLM sağlayıcısı.
- Kod çıktısı, kaynaklar, karar özeti.
- **Yalıtılmış önizleme** (`<iframe sandbox>`; script çalıştırmaz).
- Basit web arayüzü.
- Kullanım sınırlarıyla yayımlanmış demo.

Başlangıçta test edilip desteklenecek arayüz türleri:

- İçerik akışı / sosyal medya ana sayfası.
- Makale veya okuma sayfası.
- Basit ürün tanıtım sayfası.

Bunlar zorunlu şablon değildir, yalnızca test ederek desteklediğimizi bildiğimiz alanlardır.

### Kapsam dışı

- React, Vue, Next.js proje üretimi.
- Figma entegrasyonu.
- JavaScript işlevleri ve gerçek backend bağlantısı.
- Çok sayfalı uygulama üretimi.
- Kullanıcı kodunu sunucuda çalıştırma.
- Otomatik site yayımlama, görsel üretimi.
- İstek başına internette otomatik kaynak tarama.
- Çok ajanlı mimari, mikroservisler, hesap/ödeme sistemi.

Üretilen arayüzdeki beğeni, arama, giriş gibi kontroller işlevsel değilse bu açıkça belirtilir.

---

## 3. Kullanıcı isteğinden tasarım kararına

Örnek istek:

> “Kitap yorumlarının olduğu bir sosyal medya ana sayfası tasarla. Sade olsun, mobilde de kullanılabilsin.”

```mermaid
flowchart TD
    A["Kullanıcı isteği"] --> B["A. Yapılandırılmış tasarım özeti"]
    B --> C["B. Arama konuları (TR + EN)"]
    C --> D["Hibrit arama: FTS + vektör"]
    D --> E["RRF birleştirme + tekrar azaltma"]
    E --> F["C. Uygulanabilir ilkeleri seç"]
    F --> G["D. LLM ile HTML/CSS üretimi"]
    G --> H["Çıktı doğrulama"]
    H --> I["Kod + önizleme + kararlar + kaynaklar"]
```

### A. İsteği yapılandır

LLM, Pydantic ile doğrulanan bir tasarım özeti çıkarır:

```json
{
  "gorev": "yeni_tasarim",
  "sayfa_turu": "icerik_akisi",
  "ana_eylem": "gönderileri okumak ve keşfetmek",
  "icerik": ["tekrarlanan gönderiler", "yazar bilgisi", "etkileşim alanları"],
  "tercihler": ["sade görünüm"],
  "ekranlar": ["mobil", "masaüstü"],
  "korunacak_icerik": [],
  "belirsizlikler": ["renk/marka bilgisi verilmemiş"]
}
```

Her belirsizlik için soru sorulmaz. Geri alınabilir görsel tercihlerde makul varsayım yapılır ve kullanıcıya belirtilir. Birbirine aykırı talepler varsa açıklama istenir.

### B. Arama konularını çıkar

İstek 3–6 arama konusuna ayrılır. Her konu **hem Türkçe hem İngilizce** ifade edilir, çünkü FTS diller arası çalışmaz:

- Akış düzeninde görsel hiyerarşi / *visual hierarchy in feeds*
- Metin ağırlıklı kartlarda okunabilirlik / *readability of text-heavy cards*
- Mobil gezinme / *mobile navigation*
- Tekrarlanan bileşenlerde tutarlılık / *consistency in repeated components*
- Renklerin işlevsel kullanımı / *functional use of color*

### C. Uygulanabilir ilkeleri seç

Bulunan her kaynak otomatik kullanılmaz:

- Bu ilke bu sayfayla ilgili mi?
- Belirli bir tasarım sistemine mi özgü (ör. Material'in marka rengi)?
- Kullanıcının talebiyle çelişiyor mu?
- Seçilen başka bir kuralla çelişiyor mu?
- Aynı ilkeyi tekrar eden gereksiz kayıt var mı?

### D. Kodu oluştur

LLM'e yapılandırılmış özet, seçilen ilkeler ve varsa mevcut kod verilir. Çıktı şu şemayla alınır: `html`, `css`, `kararlar[]`, `kaynak_idleri[]`, `varsayimlar[]`.

Backend, kaynak kimliklerinin gerçekten getirilen kayıtlara ait olup olmadığını kontrol eder. Kaynakta karşılığı olmayan yorumlar “tasarım tercihi” olarak etiketlenir, kaynak alıntısı gibi gösterilmez.

---

## 4. Bilgi tabanı: belgeleri nasıl işleyeceğiz?

Amaç bağlamı korunmuş, aranabilir ilkeler oluşturmak. Kaynak sayısı **aşamalı olarak büyütülecek**. Çok kaynak, retrieval'ı daha anlamlı kılar (her şey bağlama sığmaz), ama işleme hattı önce küçük ölçekte oturmalı.

### 4.1. İşleme hattı (pipeline)

```mermaid
flowchart LR
    A["1. Kaynak seç + lisans kontrolü"] --> B["2. Sayfayı indir, düz metne çevir"]
    B --> C["3. Başlıklara göre bölümlere ayır"]
    C --> D["4. LLM ile ilke çıkarma (JSON)"]
    D --> E["5. İnsan kontrolü"]
    E --> F["6. Tekrar tespiti"]
    F --> G["7. Embedding + veritabanına yükleme"]
```

**1. Kaynak seç + lisans kontrolü**
Her kaynak için kullanım koşullarını oku ve `sources.yaml` dosyasına not et (URL, lisans, kontrol tarihi). Lisansı belirsiz kaynakları alma.

**2. İndir ve düz metne çevir**
`httpx` + `trafilatura` (veya `BeautifulSoup`). Ham HTML'i `data/raw/` altına sakla, böylece tekrar indirmeden yeniden işleyebilirsin.

**3. Bölümlere ayır**
Metin rastgele karakter sayısıyla bölünmez, sayfanın kendi başlıklarına (`h2`, `h3`) göre bölünür. Böylece bir kuralın koşulu ve istisnası aynı bölümde kalır.

**4. LLM ile ilke çıkarma**
Her bölüm LLM'e verilir: “Bu metindeki tasarım ilkelerini aşağıdaki şemaya göre çıkar. Metinde olmayan bir şey uydurma.” Çıktı Pydantic ile doğrulanır.

**5. İnsan kontrolü**
- İlk 50 ilke: **hepsini** tek tek kontrol et.
- Sonrası: her kaynaktan rastgele %20'sini kontrol et. Hata oranı yüksekse o kaynağın tamamına bak veya istemi (prompt) düzelt.
- Kontrol edilen kayıtlara `inceleme_durumu: onaylandi` yazılır.

**6. Tekrar tespiti**
Embedding benzerliği çok yüksek (ör. > 0.92) olan ilkeler gruplanır. Silinmez, `grup_id` ile bağlanır ki aramada aynı fikir 5 kez gelmesin.

**7. Yükleme**
Script embedding'leri hesaplar ve PostgreSQL'e yazar. Her ilkenin metninden `hash` alınır. Kaynak değişince yalnızca değişen ilkeler yeniden işlenir.

### 4.2. Kayıt şeması

| Alan | Amaç | Örnek |
|---|---|---|
| `id` | Benzersiz kimlik | `material-typo-012` |
| `kaynak_basligi`, `url` | İzlenebilirlik | Material Design – Typography |
| `bolum` | Kaynak içindeki yer | “Line length” |
| `ilke_metni` | Aranacak asıl içerik | “Gövde metninde satır uzunluğu 45–75 karakter…” |
| `ilke_turu` | `gereklilik` / `baglama_bagli_oneri` / `stil_tercihi` | `baglama_bagli_oneri` |
| `uygulama_kosulu` | Nerede geçerli | Uzun okuma metinleri |
| `istisnalar` | Nerede yanlış olur | Butonlar, kısa etiketler |
| `etiketler` | Konu | `["tipografi", "okunabilirlik"]` |
| `kaynak_ailesi` | Hangi sisteme ait | `material` / `apple-hig` / `wcag` / `editoryal` |
| `dil`, `surum` | Arama ve güncellik | `en`, `M3` |
| `kontrol_tarihi`, `hash` | Değişiklik takibi | `2026-12-05`, `a3f9…` |
| `inceleme_durumu` | Kalite | `onaylandi` / `otomatik` |
| `grup_id` | Tekrar gruplama | `g-0041` |

> [!NOTE]
> Bir tasarım sistemine özgü kurallar (ör. Material'in marka rengi) bütün web siteleri için zorunlu kural gibi kullanılmaz. `kaynak_ailesi` ve `ilke_turu` alanları bunu sağlar.

### 4.3. Kaynak adayları (araştırılacak)

| Kaynak ailesi | Neden faydalı | Kontrol edilecek |
|---|---|---|
| **WCAG 2.2 + W3C WAI eğitimleri** | Erişilebilirlik gereklilikleri, kontrast, odak | W3C belge lisansı |
| **MDN Web Docs** | HTML/CSS doğru kullanım, semantik | CC-BY-SA, atıf koşulu |
| **Material Design 3** | Tipografi, yerleşim, bileşen rehberleri | Kullanım koşulları |
| **Apple Human Interface Guidelines** | Mobil düzen, dokunma alanları | Kullanım koşulları (kısıtlı olabilir) |
| **GOV.UK Design System** | Sade, içerik odaklı tasarım; açık lisans | OGL / MIT |
| **U.S. Web Design System (USWDS)** | Kamu malı, erişilebilirlik odaklı | Public domain |
| **Nielsen Norman Group makaleleri** | Kullanılabilirlik araştırmaları | Telif — alıntı yerine özet + bağlantı |
| **Editoryal notlar** | Kendi önerilerin | `kaynak_ailesi: editoryal` olarak etiketle |

### 4.4. Büyüme planı

| Aşama | Kaynak | İlke sayısı | Kontrol |
|---|---|---|---|
| **Aşama 1** (Faz 1) | 1–2 aile (ör. GOV.UK + WCAG) | ~50 | %100 elle |
| **Aşama 2** (Faz 2–3) | 3–4 aile | ~200 | %20 örneklem |
| **Aşama 3** (Faz 5 sonrası) | 6+ aile | 500–1000 | %10–20 örneklem + otomatik kontroller |

---

## 5. Teknik mimari

```text
Web arayüzü (HTML/CSS/JS + iframe önizleme)
     ↓
FastAPI: girdi doğrulama, boyut ve kullanım sınırı
     ↓
İstek → yapılandırılmış tasarım özeti (LLM + Pydantic)
     ↓
Arama konuları (TR + EN)
     ↓
PostgreSQL FTS + pgvector araması
     ↓
RRF ile birleştirme + tekrar/kapsam kontrolü
     ↓
LLM ile HTML/CSS üretimi
     ↓
Çıktı doğrulama (şema, kaynak id, script, korunan içerik)
     ↓
Kod + önizleme + kararlar + kaynaklar
```

### Teknolojiler

| Katman | Seçim |
|---|---|
| Dil / API | Python 3.12, FastAPI, Pydantic |
| Veritabanı | PostgreSQL 16 + pgvector, SQLAlchemy, Alembic |
| Embedding | Çok dilli hazır model (ör. `multilingual-e5`, `bge-m3`) veya embedding API'si — Faz 2'de karşılaştırılacak |
| LLM | Tek sağlayıcı, ince istemci katmanı (değiştirilebilir) |
| İçerik çıkarma | `httpx`, `trafilatura` / `BeautifulSoup` |
| Arayüz | Sade HTML/CSS/JS, `iframe sandbox` önizleme |
| Araçlar | pytest, Docker Compose, GitHub Actions, `ruff` |

> [!NOTE]
> PostgreSQL FTS, BM25 olarak adlandırılmaz. İlk sürümde Redis, görev kuyruğu, ayrı arama sunucusu yoktur. İhtiyaç ancak ölçümle ortaya çıkarsa eklenir.

### Önerilen klasör yapısı

```text
design-assistant/
├── app/                # FastAPI uygulaması
│   ├── api/            # endpoint'ler
│   ├── core/           # ayarlar, LLM istemcisi
│   ├── retrieval/      # FTS, vektör, RRF
│   ├── generation/     # özet çıkarma, kod üretimi, istemler
│   └── validation/     # çıktı kontrolleri
├── ingest/             # bilgi tabanı işleme hattı
│   ├── sources.yaml
│   ├── fetch.py
│   ├── extract.py
│   └── load.py
├── data/raw/           # indirilen ham sayfalar (git dışı)
├── eval/               # değerlendirme seti ve scriptleri
├── web/                # arayüz
├── migrations/         # Alembic
├── tests/
├── docker-compose.yml
└── README.md
```

---

## 6. Uygulama fazları

> [!TIP]
> **Altın kural:** 2. haftanın sonunda, sahte de olsa uçtan uca çalışan bir örnek olmalı. Bilgi tabanının tamamlanmasını bekleyip üretim kısmını sona bırakma.

### Faz 0 — Ürün sözleşmesi ve hazırlık (Hafta 1)

- [ ] Repo, Docker Compose (PostgreSQL + pgvector), temel FastAPI iskeleti.
- [ ] Yeni üretim için 10, düzenleme için 5 örnek istek yaz.
- [ ] Desteklenen HTML/CSS kapsamını belirle (ör. script yok, dış font sadece Google Fonts).
- [ ] Girdi/çıktı boyut sınırlarını taslak olarak belirle (ör. girdi kod ≤ 30 KB).
- [ ] Düzenlemede korunacakları tanımla: metinler, bağlantılar, form alanları, `alt`, `aria-*`, `name`, `id`.
- [ ] Bir “ideal çıktı” örneğini elle hazırla.
- [ ] LLM'e 3–5 deneme isteği gönder, süre ve token maliyetini not et.

**Çıktı:** Ürünün ne aldığı ve ne verdiği net. Çalışan boş iskelet.

### Faz 1 — Sahte retrieval ile uçtan uca akış + ilk bilgi tabanı (Hafta 2–3)

- [ ] Elle yazılmış ~15 ilkelik sabit bir liste ile **sahte retrieval** kur.
- [ ] Tasarım özeti çıkarma + kod üretimi akışını bu sabit listeyle çalıştır.
- [ ] Paralelde: Aşama 1 kaynaklarını seç, lisansları `sources.yaml`'a yaz.
- [ ] `fetch.py`: sayfaları indir, düz metne çevir, başlıklara göre böl.
- [ ] `extract.py`: LLM ile ilke çıkar, Pydantic ile doğrula.
- [ ] ~50 ilkeyi tamamen elle kontrol et.
- [ ] PostgreSQL tablolarını (Alembic) ve `load.py`'yi yaz. Tekrar çalıştırılabilir ve hash tabanlı olsun.

**Çıktı:** İstekten HTML/CSS'e kaba ama çalışan akış + ~50 ilkelik gerçek bilgi tabanı.

### Faz 2 — Hibrit arama (Hafta 4–5)

- [ ] FTS baseline'ını çalıştır (`tsvector`, İngilizce ve basit Türkçe yapılandırma).
- [ ] En fazla iki embedding modelini 20–30 örnek sorgu üzerinde karşılaştır.
- [ ] Türkçe istek → İngilizce kaynak aramasını özellikle test et.
- [ ] Arama konularını TR + EN üret; kullanıcının asıl niyetini koru.
- [ ] pgvector aramasını ekle.
- [ ] RRF ile birleştir (`k = 60` ile başla).
- [ ] `grup_id` ile tekrarları azalt; aynı konudan en fazla N sonuç al.
- [ ] Sahte retrieval'ı gerçek arama ile değiştir.
- [ ] Bilgi tabanını Aşama 2'ye (~200 ilke) büyüt.

**Basit ölçüm:** 20–30 sorgu için “bulunması gereken ilkeler” listesini elle hazırla, `recall@10` hesapla.

**Çıktı:** “Mobilde okunabilir içerik akışı” gibi isteklerde ilgili ilkeler ilk 10 sonuçta geliyor.

### Faz 3 — Üretim kalitesi ve düzenleme modu (Hafta 6–7)

- [ ] Yeni üretim ve düzenleme için ayrı istemler (prompt).
- [ ] İlke seçim adımı (Bölüm 3.C) — ilgisiz/çelişen ilkeleri ele.
- [ ] Çıktı şeması doğrulama; biçimsiz çıktıda **en fazla bir** kontrollü düzeltme denemesi.
- [ ] Kod içindeki yorumları ve kaynak metinlerini talimat olarak kabul etme (prompt injection önlemi).
- [ ] Varsayımları ve “tasarım tercihi” etiketlerini çıktıya ekle.

**Çıktı:** İstekten kaynaklı HTML/CSS çıktısına güvenilir çalışan servis, iki mod da hazır.

### Faz 4 — Otomatik kontroller (Hafta 8)

Temel otomatik kontroller:

- [ ] HTML ve CSS bölümleri mevcut ve ayrıştırılabilir mi?
- [ ] Çıktı boyut sınırında mı?
- [ ] Kaynak kimlikleri gerçekten getirilen kayıtlara ait mi?
- [ ] `<script>`, `onclick` gibi desteklenmeyen öğeler var mı?
- [ ] Düzenleme görevinde korunması gereken metin ve alanlar kaybolmuş mu?
- [ ] İzin verilmeyen dış bağımlılıklar eklenmiş mi?
- [ ] Bunları pytest + GitHub Actions'a bağla.

> [!WARNING]
> Bu kontroller görsel kalitenin veya tam erişilebilirliğin kanıtı değildir; yalnızca temel hataları yakalar.

**Çıktı:** Hataları görünür, regresyonları yakalanabilen sistem.

### Faz 5 — Web arayüzü ve dağıtım (Hafta 9–10)

Arayüz:

- [ ] “Yeni oluştur” / “Kodu düzenle” sekmeleri.
- [ ] İstek alanı; düzenleme için HTML ve CSS girişleri.
- [ ] Sonuç kodu, kopyalama ve indirme (`.html` dosyası).
- [ ] `iframe sandbox` önizleme (mobil / masaüstü genişlik düğmesi).
- [ ] Karar özeti, varsayımlar ve kaynak listesi.
- [ ] Bekleme, zaman aşımı ve hata durumları.

Dağıtım:

- [ ] API anahtarları yalnızca backend'de.
- [ ] Gönderilen kod sunucuda çalıştırılmaz.
- [ ] Kullanıcı kodu ve istekleri varsayılan olarak kalıcı kaydedilmez.
- [ ] Sağlayıcıya hangi içeriğin gönderildiği kullanıcıya açıklanır.
- [ ] İstek sıklığı, eşzamanlı işlem ve günlük toplam harcama sınırları.
- [ ] Sağlayıcı hatalarında sınırlı yeniden deneme.
- [ ] Süre, token, hata oranı, bilgi tabanı sürümü loglanır; ham kullanıcı kodu loglanmaz.
- [ ] Gerçek sunucuda bellek ve küçük eşzamanlı yük ölçümü.

**Çıktı:** Kontrollü kullanıma açık demo.

### Faz 6 — Değerlendirme çalışması (Hafta 11–12)

Bölüm 7'deki deneyi yürüt, sonuçları README'ye veya kısa bir rapora yaz. Bu faz projenin “neden var?” sorusuna cevap verir.

---

## 7. Projenin katkısını nasıl ölçeceğiz?

Asıl soru:

> **Kaynak getirmek, aynı modelin kaynak olmadan ürettiği tasarıma ne katıyor?**

Aynı model ve ayarlarla dört koşul karşılaştırılır:

| # | Koşul | Ne test ediyor? |
|---|---|---|
| 1 | Yalnızca kullanıcı isteği | Modelin ham bilgisi |
| 2 | Sabit genel tasarım kontrol listesi | Basit bir checklist yeterli mi? |
| 3 | İsteğe göre kaynak getiren sistem (Design Assistant) | Retrieval'ın katkısı |
| 4 | Bilgi tabanının tamamı bağlamda (sığdığı sürece) | Retrieval gerçekten gerekli mi? |

> [!NOTE]
> Bilgi tabanı büyüdükçe 4. koşul bağlama sığmaz veya çok pahalılaşır. Bu, retrieval'ın değerini gösteren doğal bir kanıttır. Bu karşılaştırmayı farklı bilgi tabanı boyutlarında (50 / 200 / 500 ilke) tekrarlamak güçlü bir sonuç verir.

### Ölçütler

- Kullanıcı talebine uyum.
- İlgili ilkelerin bulunması (`recall@10`).
- İlgisiz kuralların uygulanmaması.
- Açıklamadaki iddiaların kaynaklarla desteklenmesi.
- Mevcut içeriğin korunması (düzenleme modu).
- Geçerli çıktı oranı.
- İstek başına süre ve maliyet.

### Yöntem

- Değerlendirme seti: 30–40 istek (farklı sayfa türleri, kısa/ayrıntılı istekler, sadeleştirme, tercih–öneri çatışması, bilgi tabanında karşılığı olmayan istekler).
- Görselleri sabit ekran boyutlarında (375px ve 1280px) karşılaştır, **hangi koşulun ürettiğini gizleyerek** değerlendir.
- “Güzel görünüyor” değerlendirmesini otomatik teknik kontrollerle karıştırma.
- İstem geliştirmede kullanılan örneklerden **ayrı** bir test seti tut.

**Başarı:** RAG'in her durumda kazanması değil, nerede fayda sağladığını ve nerede gereksiz maliyet oluşturduğunu göstermek.

---

## 8. Zaman planı

Haftada 8–12 saat varsayımıyla **10–12 hafta**.

| Hafta | Faz | Ana hedef |
|---|---|---|
| 1 | Faz 0 | İskelet + örnekler + maliyet ölçümü |
| 2–3 | Faz 1 | Sahte retrieval ile uçtan uca akış, ~50 ilke |
| 4–5 | Faz 2 | Hibrit arama, ~200 ilke |
| 6–7 | Faz 3 | Üretim kalitesi + düzenleme modu |
| 8 | Faz 4 | Otomatik kontroller + CI |
| 9–10 | Faz 5 | Arayüz, önizleme, demo yayını |
| 11–12 | Faz 6 | Değerlendirme çalışması + rapor |

En çok zamanı alabilecek işler: kaynak temizliği/kontrolü ve değerlendirme. Gecikme olursa Faz 6 kısaltılabilir (daha az istek, 3 koşul), ama atlanmamalı.

---

## 9. Araştırmaya nereden başlamalı?

Önerilen okuma/deneme sırası:

1. **RAG temelleri:** “Retrieval-Augmented Generation nedir” — kısa bir giriş yazısı + bir örnek proje incele.
2. **PostgreSQL FTS:** `tsvector`, `tsquery`, `ts_rank` — resmi dokümantasyon.
3. **pgvector:** kurulum, `vector` tipi, `<=>` operatörü, HNSW indeksi.
4. **Embedding modelleri:** çok dilli modeller (`bge-m3`, `multilingual-e5`) — Türkçe/İngilizce desteği.
5. **RRF:** formül çok kısa (`1 / (k + sıra)`); bir blog yazısı yeterli.
6. **LLM structured output:** seçeceğin sağlayıcının JSON/şema çıktısı özelliği + Pydantic.
7. **Kaynak lisansları:** Bölüm 4.3'teki her kaynağın kullanım koşulları.
8. **`iframe sandbox`:** MDN'deki `sandbox` niteliği açıklaması.

---

## 10. Sonraki özellikler (MVP sonrası)

| Özellik | Katkısı | Ne zaman? |
|---|---|---|
| **Kod farkı ve geri alma** | Neyin değiştiği görünür. | İlk genişletme |
| **Marka kısıtları** | “Bu renkleri ve fontu koru” gibi gereksinimler. | Üretim akışı kararlı olunca |
| **Seçili bölümü düzenleme** | Sadece kart veya gezinme alanı. | Koruma testleri oturunca |
| **Karar–kaynak eşleştirmesi** | Hangi kaynak hangi kodu etkiledi. | Temel kaynak gösterimi sonrası |
| **Responsive kontrol** | Belirli genişliklerde taşma tespiti (Playwright). | Önizleme oturunca |
| **Reranker deneyi** | Doğru ilkeler alt sıralarda kalıyorsa. | Kanıtlanmış ihtiyaç varsa |
| **Bilgi tabanı Aşama 3** | 500–1000 ilke, daha fazla kaynak ailesi. | Demo sonrası |

**İlk sürüme eklenmeyecekler:** çok ajanlı tasarım ekipleri, otomatik framework seçimi, Kubernetes, sosyal paylaşım, ödeme altyapısı.
