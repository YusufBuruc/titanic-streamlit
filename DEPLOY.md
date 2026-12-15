# Streamlit Community Cloud'a Yayınlama — Adım Adım Rehber

Bu rehberin sonunda uygulama `https://<seçtiğin-ad>.streamlit.app` gibi herkese açık bir canlı linkte çalışır.
Toplam süre 15–20 dakikadır. Her şey ücretsizdir.

> GitHub ve Streamlit arayüzleri İngilizcedir. Bu yüzden rehberde tıklanacak buton ve alan adları
> **"tırnak içinde, İngilizce"** yazılmıştır. Açıklamalar Türkçedir.

**Genel akış:**

```
[1] GitHub hesabı → [2] GitHub'da yeni repository → [3] Dosyaları yükle
   → [4] Streamlit hesabı (GitHub ile giriş) → [5] Create app → Deploy → [6] Test et → [7] Linki rapora ekle
```

---

## 0. Başlamadan önce kontrol

- [ ] Uygulama yerelde çalışıyor mu? Klasörde PowerShell aç (bkz. 3A-1) ve şunu çalıştır:
  ```powershell
  .venv\Scripts\streamlit run app.py
  ```
  Tarayıcıda `http://localhost:8501` açılmalı. Kapatmak için terminalde `Ctrl + C`.
- [ ] Klasörde şu dosyalar var mı: `app.py`, `features.py`, `validation.py`, `requirements.txt`,
  `.streamlit\config.toml`, `model\titanic_model.joblib`, `model\metrics.json`.
- [ ] Bilgisayarda Git kurulu mu? PowerShell'de `git --version` yaz; sürüm numarası görünmeli.
  Kurulu değilse https://git-scm.com/download/win adresinden indirip varsayılan ayarlarla kur.

**Depoya gitmeyecek dosyalar:** `.gitignore` bunları otomatik dışarıda bırakır:

| Dosya / klasör | Neden gitmiyor |
|---|---|
| `.venv\` | Sanal ortam; Streamlit Cloud paketleri `requirements.txt`'ten kendisi kurar |
| `data\` | Ham veri; uygulama buna ihtiyaç duymaz, `train.py` gerekirse yeniden indirir |
| `Rapor.docx`, `ODEV_2.docx` | Kişisel bilgilerin herkese açık depoya gitmemesi için |

---

## 1. GitHub hesabı oluşturma (hesabın varsa 2. adıma geç)

1. https://github.com adresine git, sağ üstteki **"Sign up"** butonuna tıkla.
2. E-posta adresini, bir şifre ve bir **kullanıcı adı (username)** gir.
   Kullanıcı adı linklerde görünür; örneğin `https://github.com/kullaniciadi`.
3. Doğrulama bulmacasını çöz ve e-postana gelen kodu gir.
4. Karşılama sorularını **"Skip personalization"** ile geçebilirsin.

---

## 2. GitHub'da yeni repository (depo) oluşturma

1. https://github.com adresinde giriş yapmış olarak sağ üst köşedeki **"+"** simgesine tıkla.
2. Açılan menüden **"New repository"** seç. Doğrudan https://github.com/new adresine de gidebilirsin.
3. **"Create a new repository"** sayfasındaki alanları şöyle doldur:

   | Alan | Ne yazılacak / seçilecek |
   |---|---|
   | **"Owner"** | Kendi kullanıcı adın (varsayılan olarak seçilidir) |
   | **"Repository name"** | `titanic-streamlit` |
   | **"Description"** (isteğe bağlı) | `Titanic hayatta kalma tahmini - Streamlit uygulaması` |
   | Görünürlük | **"Public"** seç. Hocanın ve Streamlit'in erişebilmesi için en kolay seçenek budur |
   | **"Add README"** | **Kapalı / işaretsiz** bırak. Klasörde zaten README.md var |
   | **"Add .gitignore"** | **"No .gitignore"** bırak. Klasörde zaten var |
   | **"Add license"** | **"No license"** bırak |

   > ⚠️ README, .gitignore veya license eklersen depo boş olmaz ve sonraki `git push` komutu reddedilir.
   > Yanlışlıkla eklediysen sondaki *Sorun giderme* tablosuna bak.

4. Sayfanın altındaki yeşil **"Create repository"** butonuna tıkla.
5. Açılan **"Quick setup"** sayfasında, HTTPS seçiliyken görünen adresi kopyala (yanındaki kopyalama simgesi):
   ```
   https://github.com/KULLANICI_ADIN/titanic-streamlit.git
   ```
   Bu sayfayı açık tut. 3. adımda bu adres kullanılacak.

---

## 3. Dosyaları GitHub'a yükleme

İki yol var. **A yolu (Git ile)** önerilir: tek seferde ve hatasız yükler. Git kullanmak istemezsen **B yolu**nu izle.

### 3A. Git ile yükleme (önerilen)

**3A-1. Proje klasöründe PowerShell aç**

1. Dosya Gezgini'nde `Masaüstü\ai_odev` klasörünü aç.
2. Üstteki adres çubuğuna tıkla, `powershell` yaz ve **Enter**'a bas. Açılan pencere doğrudan bu klasörde başlar.

**3A-2. Git'e kimliğini tanıt (bilgisayarda ilk kez Git kullanıyorsan, yalnızca bir kez)**

```powershell
git config --global user.name "Adın Soyadın"
git config --global user.email "github-hesabindaki-eposta@ornek.com"
```

**3A-3. Depoyu hazırla ve ilk kaydı (commit) oluştur**

> ℹ️ **Bu klasörde bu adım zaten yapıldı.** Depo oluşturuldu ve ilk kayıt alındı. Emin olmak için
> `git log --oneline` çalıştır. En az bir satır görüyorsan aşağıdaki komutları **atla**,
> doğrudan **"Kontrol: kayıtta hangi dosyalar var?"** kısmına geç.

Depoyu ilk kez hazırlıyorsan:

```powershell
git init
git add .
git commit -m "Titanic hayatta kalma tahmini - Streamlit uygulaması"
git branch -M main
```

**Kontrol: kayıtta hangi dosyalar var?**

Kayda giren dosyaların tamamını görmek için şu komutu çalıştır:

```powershell
git ls-files
```

Çıktı tam olarak şu 16 dosya olmalı:

```
.gitignore
.streamlit/config.toml
DEPLOY.md
README.md
app.py
features.py
make_report.py
model/metrics.json
model/titanic_model.joblib
reports/feature_importance.png
reports/model_comparison.png
requirements-dev.txt
requirements.txt
tests/test_validation.py
train.py
validation.py
```

- ✅ Uygulamanın bulutta çalışması için **mutlaka** bulunması gerekenler: `app.py`, `features.py`, `validation.py`,
  `requirements.txt`, `.streamlit/config.toml`, `model/titanic_model.joblib`, `model/metrics.json`
- ❌ Listede şunlar **olmamalı**: `.venv/`, `data/`, `__pycache__/`, `Rapor.docx`, `ODEV_2.docx`.
  Bunların dışarıda bırakıldığını `git status --ignored` ile görebilirsin; *"Ignored files"* başlığı altında listelenirler.

> 💡 **`git add .` sonrası `git status` "nothing to commit, working tree clean" diyorsa hata yok.**
> `git status` deponun tamamını değil, yalnızca **son kayıttan sonra değişen** dosyaları gösterir.
> Bu mesaj, her şeyin zaten kayıtta olduğu ve eklenecek yeni bir değişiklik olmadığı anlamına gelir.
> Depodaki dosyaların tamamını görmek için `git status` yerine `git ls-files` kullan.

**3A-4. GitHub'a gönder (push)**

Göndermeden önce `git status` çalıştır. *"nothing to commit, working tree clean"* görmelisin.
Değişmiş dosya listeleniyorsa (ör. `modified: DEPLOY.md`), önce onları da kaydet:

```powershell
git add .
git commit -m "Değişikliğin kısa açıklaması"
```

Sonra depoyu GitHub'a bağla ve gönder. `KULLANICI_ADIN` kısmını kendi kullanıcı adınla değiştir.
2-5. adımda kopyaladığın adresi de yapıştırabilirsin:

```powershell
git remote add origin https://github.com/KULLANICI_ADIN/titanic-streamlit.git
git push -u origin main
```

- İlk push'ta bir **GitHub giriş penceresi** açılır. **"Sign in with your browser"** seçeneğine tıkla,
  tarayıcıda açılan sayfada izni onayla (**"Authorize"**) ve pencereye geri dön.
- GitHub şifresi komut satırında kabul edilmez. Tarayıcıyla giriş bu yüzden gereklidir.
- Sonunda `branch 'main' set up to track 'origin/main'` benzeri bir satır görürsen yükleme tamamdır.

**3A-5. Kontrol:** GitHub'daki depo sayfasını yenile (**F5**). Dosya listesinde `.streamlit`, `model`, `reports`,
`tests` klasörleri ve `app.py` görünmelidir.

### 3B. Tarayıcıdan yükleme (Git kullanmadan)

1. 2. adımda açık kalan depo sayfasında **"uploading an existing file"** bağlantısına tıkla.
   Depo boş değilse **"Add file"** → **"Upload files"** yolunu izle.
2. Dosya Gezgini'nden `ai_odev` klasöründeki şu öğeleri seçip tarayıcıdaki
   **"Drag files here..."** alanına **sürükle-bırak**:
   - Dosyalar: `app.py`, `features.py`, `validation.py`, `train.py`, `make_report.py`, `requirements.txt`,
     `requirements-dev.txt`, `README.md`, `DEPLOY.md`, `.gitignore`
   - Klasörler: `model`, `reports`, `tests`, `.streamlit`
   - ❌ **Yükleme:** `.venv`, `data`, `__pycache__`, `Rapor.docx`, `ODEV_2.docx`
3. Sayfanın altındaki **"Commit changes"** butonuna tıkla.
4. Depo sayfasında `.streamlit` klasörünün göründüğünden emin ol. Görünmüyorsa elle oluştur:
   - **"Add file"** → **"Create new file"**
   - Dosya adı kutusuna `.streamlit/config.toml` yaz (`/` yazınca klasör kendiliğinden oluşur).
   - İçeriğe şunu yapıştır:
     ```toml
     [theme]
     base = "light"
     primaryColor = "#257de0"

     [browser]
     gatherUsageStats = false
     ```
   - **"Commit changes..."** → açılan pencerede tekrar **"Commit changes"**.
5. `model` klasörünü aç ve içinde `titanic_model.joblib` ile `metrics.json` bulunduğunu kontrol et.

---

## 4. Streamlit Community Cloud hesabı oluşturma

1. https://share.streamlit.io adresine git.
2. **"Continue to sign-in"** → **"Continue with GitHub"** seç.
3. GitHub izin ekranında Streamlit'e erişim izni ver (**"Authorize..."**).
4. Açılan hesap formunu doldur ("Primary email" önceden doludur) ve en alttaki **"Continue"** butonuna tıkla.
5. Sol üstte **"Workspaces"** yazısının yanında ⚠️ uyarı simgesi görürsen GitHub henüz bağlanmamıştır:
   - **"Workspaces"** → **"Connect GitHub account"** → GitHub bilgilerini gir → **"Authorize streamlit"**.

---

## 5. Uygulamayı yayınlama (deploy)

1. Streamlit çalışma alanında (workspace) sağ üstteki **"Create app"** butonuna tıkla.
2. **"Do you already have an app?"** sorusuna **"Yup, I have an app"** cevabını ver.
3. Deploy formunu doldur:

   | Alan | Değer |
   |---|---|
   | **Repository** | `KULLANICI_ADIN/titanic-streamlit` (listede çıkmazsa elle yaz) |
   | **Branch** | `main` |
   | **Main file path** | `app.py` |
   | **App URL** (isteğe bağlı) | Örn. `titanic-tahmin-adin` → `https://titanic-tahmin-adin.streamlit.app`. Ad başkası tarafından alınmışsa farklı bir ad dene. Boş bırakırsan otomatik bir ad verilir |

   > Kısayol: **"Paste GitHub URL"** seçeneğine şu adresi yapıştırırsan üç alan kendiliğinden dolar:
   > `https://github.com/KULLANICI_ADIN/titanic-streamlit/blob/main/app.py`

4. **"Advanced settings"** bağlantısına tıkla:
   - **Python version:** **3.12** seçili olsun. Model bu sürümle eğitildi; varsayılan zaten 3.12'dir, yine de kontrol et.
   - **Secrets** kutusunu **boş** bırak. Bu uygulama gizli anahtar kullanmıyor.
   - **"Save"** butonuna tıkla.

   > ⚠️ Python sürümü deploy edildikten sonra **değiştirilemez**. Yanlış seçildiyse uygulamayı silip
   > aynı adla yeniden oluşturmak gerekir (bkz. *Sorun giderme*).

5. **"Deploy"** butonuna tıkla.
6. Sayfanın sağında **kurulum kayıtları (Cloud logs)** akmaya başlar: paketler `requirements.txt`'ten kurulur.
   Bu işlem genellikle **1–3 dakika** sürer. Bitince uygulama aynı sayfada açılır.
7. Tarayıcının adres çubuğundaki linki kopyala, örneğin `https://titanic-tahmin-adin.streamlit.app`.
   Bu senin **canlı demo linkin**dir.

---

## 6. Canlı uygulamayı test etme

Linki **gizli pencerede** aç (Chrome/Edge: `Ctrl + Shift + N`). Böylece giriş yapmamış biri gibi görürsün:

- [ ] Sol panelde **Kullanılan model: Lojistik Regresyon** ve **Test doğruluğu %83,2** görünüyor.
- [ ] **"👩 1. sınıf genç kadın"** → **Tahmin Et** → *Hayatta Kalır*, **%96,0**.
- [ ] **"👨 3. sınıf yetişkin erkek"** → **Tahmin Et** → *Hayatta Kalamaz*, **%9,1**.
- [ ] **"⚠️ Hatalı girdi örneği"** → **Tahmin Et** → alanların altında kırmızı hata mesajları ve
      *"Tahmin yapılamadı — 6 alanda sorun var"* özeti.
- [ ] Sayfanın altında **"Model hangi özelliklere bakıyor?"** grafiği çiziliyor.

---

## 7. Linkleri rapora ekleme

1. `Rapor.docx` dosyasını Word'de aç.
2. `[Streamlit Cloud linki]` yazan yere canlı linki, `[GitHub deposu linki]` yazan yere
   `https://github.com/KULLANICI_ADIN/titanic-streamlit` adresini yapıştır.
3. `[Ad Soyad]`, `[Öğrenci No]` ve `[Ders Adı]` alanlarını doldurup kaydet.

> ⚠️ Raporu `python make_report.py` ile yeniden üretirsen yer tutucular geri gelir.
> Bu düzenlemeleri en son Word'de yap.

---

## 8. Sonradan güncelleme

- **Git ile:** Kodu değiştirdikten sonra proje klasöründe şunları çalıştır. Streamlit Cloud değişikliği
  algılayıp uygulamayı birkaç saniye ile birkaç dakika içinde kendiliğinden günceller:
  ```powershell
  git add .
  git commit -m "Değişikliğin kısa açıklaması"
  git push
  ```
- **Tarayıcıdan:** GitHub'da dosyayı aç → sağ üstteki **kalem (✏️ Edit)** simgesi → değiştir →
  **"Commit changes..."** → **"Commit changes"**.
- **Model yeniden eğitildiyse** (`python train.py`): `model/` klasöründeki iki dosya değişir; onları da push etmeyi unutma.

---

## 9. Uyku modu (teslimden önce önemli)

- Ücretsiz uygulamalar **12 saat boyunca hiç ziyaret edilmezse uykuya geçer**.
- Uyuyan uygulama açıldığında *"Zzzz. This app has gone to sleep due to inactivity."* yazısı çıkar.
  **"Yes, get this app back up!"** butonuna basmak yeterlidir; uygulama yaklaşık 30 saniye ile 1 dakika içinde açılır.
  Bu butona linke erişimi olan herkes basabilir, hocan da dahil.
- **Teslimden veya sunumdan hemen önce** linki bir kez açıp uygulamayı uyandır.

---

## 10. Uygulamayı yönetme

| İşlem | Nasıl yapılır |
|---|---|
| Kayıtları (log) görmek | Uygulamayı aç → sağ alttaki **"Manage app"** → sağda kayıtlar görünür. İndirmek için **⋮** → **"Download log"** |
| Yeniden başlatmak | share.streamlit.io çalışma alanında uygulamanın yanındaki **⋮** → **"Reboot"** → onay için tekrar **"Reboot"** |
| Silmek | Çalışma alanında **⋮** → **"Delete"** → istenen onay metnini yaz → **"Delete"**. Uygulama adı hemen tekrar kullanılabilir olur |
| Ayarlar / ziyaret istatistikleri | Çalışma alanında **⋮** → **"Settings"** veya **"Analytics"** |

---

## Sorun giderme

| Belirti | Sebep ve çözüm |
|---|---|
| `git push` sırasında **rejected / fetch first** hatası | Depo README veya .gitignore ile oluşturulmuş, yani boş değil. Önce `git pull origin main --allow-unrelated-histories --no-rebase --no-edit`, sonra tekrar `git push -u origin main` çalıştır |
| **remote origin already exists** | Adres daha önce eklenmiş. Düzeltmek için: `git remote set-url origin https://github.com/KULLANICI_ADIN/titanic-streamlit.git` |
| `git add .` sonrası `git status` **"nothing to commit, working tree clean"** diyor | Hata değil. Dosyalar zaten kayıtta ve son kayıttan beri değişiklik yok. Kayıttaki dosyaları `git ls-files` ile kontrol et (bkz. 3A-3), sonra 3A-4 ile push et |
| `git push` sırasında **"No configured push destination"** veya **"'origin' does not appear to be a git repository"** | GitHub adresi henüz eklenmemiş. 3A-4'teki `git remote add origin ...` komutunu çalıştır |
| **Author identity unknown** | 3A-2 adımındaki iki `git config` komutunu çalıştır, sonra `git commit` komutunu tekrarla |
| `git` komutu tanınmıyor | Git kurulu değil veya PowerShell kurulumdan önce açıldı. Git'i kur ve PowerShell'i kapatıp yeniden aç |
| Streamlit'te depo listede görünmüyor | GitHub bağlı değil (4-5. adım) veya liste eksik. Depo adını elle yaz ya da **"Paste GitHub URL"** kullan |
| Kayıtlarda `ModuleNotFoundError` | `requirements.txt` deponun **kök** klasöründe değil. GitHub'da dosya listesinin ilk seviyesinde görünmeli |
| Uygulamada **"Model dosyası bulunamadı"** | `model/titanic_model.joblib` ve `model/metrics.json` yüklenmemiş. GitHub'daki `model` klasörünü kontrol et |
| Uygulamada **"Model yüklenemedi"** | Python sürümü 3.12 değil. Uygulamayı **Delete** ile sil, aynı App URL ile yeniden oluştur ve **"Advanced settings"** içinde 3.12 seç |
| **App URL** kabul edilmiyor | Ad başkası tarafından alınmış veya geçersiz karakter içeriyor. Yalnızca küçük harf, rakam ve `-` kullan |
| Yerelde çalışıyor, bulutta çalışmıyor | **"Manage app"** ile kayıtları aç. Kırmızı hata satırı genellikle sebebi doğrudan söyler |
