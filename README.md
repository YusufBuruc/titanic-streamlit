# 🚢 Titanic Yolcusu Hayatta Kalma Tahmini — Streamlit Uygulaması

Bir Titanic yolcusunun hayatta kalıp kalmayacağını tahmin eden makine öğrenmesi modeli ve bu modeli
kullanıcıya sunan Türkçe Streamlit web uygulaması.

- **Veri:** OpenML Titanic (data_id 40945, 1309 yolcu)
- **Model:** Lojistik Regresyon, Random Forest ve Gradient Boosting GridSearchCV + 5-katlı CV ile
  karşılaştırıldı. En iyi CV skorunu veren model seçildi (Lojistik Regresyon, test doğruluğu %83,2).
- **Uygulama:** 8 özellik girişi, olasılık ve sınıf adıyla tahmin, alan bazlı Türkçe hata mesajları,
  model bilgisi paneli, özellik önem grafiği, hazır örnek yolcular.

## Dosyalar

| Dosya | Görev |
|---|---|
| `app.py` | Streamlit arayüzü |
| `train.py` | Veriyi indirir, modelleri karşılaştırır, en iyisini `model/` klasörüne kaydeder |
| `features.py` | Ortak özellik tanımları, unvan çıkarma, Türkçe etiketler |
| `validation.py` | Girdi doğrulama (boş / hatalı / aralık dışı / mantık hataları) |
| `make_report.py` | `Rapor.docx` dosyasını `model/metrics.json` verileriyle üretir |
| `tests/test_validation.py` | Doğrulama birim testleri |
| `DEPLOY.md` | Streamlit Community Cloud'a yayınlama rehberi |

## Kurulum ve çalıştırma (Windows PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\pip install -r requirements-dev.txt

.venv\Scripts\python train.py                      # modeli eğit (≈30 sn, ilk seferde veriyi indirir)
.venv\Scripts\python -m unittest discover tests    # testleri çalıştır
.venv\Scripts\streamlit run app.py                 # uygulamayı aç: http://localhost:8501
.venv\Scripts\python make_report.py                # Rapor.docx'i yeniden üret
```

Eğitilmiş model depoda hazır olduğu için uygulamayı çalıştırmak üzere `train.py` adımı zorunlu değildir.
