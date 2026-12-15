"""Rapor.docx üretir. Tüm sayılar model/metrics.json'dan okunur (önce train.py çalıştırılmalı).

Çalıştırma:  python make_report.py
"""

import json
from datetime import date
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent
METRICS = json.loads((ROOT / "model" / "metrics.json").read_text(encoding="utf-8"))
OUT = ROOT / "Rapor.docx"

ACCENT = RGBColor(0x00, 0x00, 0x00)  # siyah-beyaz biçim
INK = RGBColor(0x00, 0x00, 0x00)


def pct(x, d=1):
    return f"%{x * 100:.{d}f}".replace(".", ",")


def num(x, d=3):
    return f"{x:.{d}f}".replace(".", ",")


def set_cell_bg(cell, hex_color):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tc_pr.append(shd)


def para(doc, text="", *, bold_prefix=None, size=None, align=None, space_after=2):
    p = doc.add_paragraph()
    if bold_prefix:
        r = p.add_run(bold_prefix)
        r.bold = True
    if text:
        add_rich(p, text)
    if size:
        for r in p.runs:
            r.font.size = Pt(size)
    if align is not None:
        p.alignment = align
    p.paragraph_format.space_after = Pt(space_after)
    return p


def add_rich(p, text):
    """'**kalın**' ve '[[yer tutucu]]' işaretlerini destekleyen basit biçimlendirici."""
    import re

    for part in re.split(r"(\*\*[^*]+\*\*|\[\[[^\]]+\]\]|`[^`]+`)", text):
        if not part:
            continue
        if part.startswith("`"):
            r = p.add_run(part[1:-1])
            r.font.name = "Consolas"
            r.font.size = Pt(9.5)
        elif part.startswith("**"):
            r = p.add_run(part[2:-2])
            r.bold = True
        elif part.startswith("[["):
            p.add_run(f"[{part[2:-2]}]")
        else:
            p.add_run(part)


def bullet(doc, text, bold_prefix=None):
    p = doc.add_paragraph(style="List Bullet")
    if bold_prefix:
        r = p.add_run(bold_prefix)
        r.bold = True
    add_rich(p, text)
    p.paragraph_format.space_after = Pt(0)
    return p


def heading(doc, text):
    h = doc.add_heading(text, level=2)
    h.paragraph_format.space_before = Pt(5)
    h.paragraph_format.space_after = Pt(1)
    for r in h.runs:
        r.font.size = Pt(12)
        r.font.color.rgb = ACCENT
        r.font.name = "Calibri"
    return h


def build():
    ds = METRICS["dataset"]
    best = METRICS["best_model"]
    tm = METRICS["test_metrics"]
    comp = METRICS["comparison"]
    imp = METRICS["feature_importance"]
    (tn, fp), (fn, tp) = METRICS["confusion_matrix"]
    n_survived = round(ds["survival_rate"] * ds["n_rows"])
    by_test = max(comp, key=lambda c: c["test_accuracy"])

    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    for side in ("left_margin", "right_margin"):
        setattr(sec, side, Cm(2.0))
    sec.top_margin, sec.bottom_margin = Cm(1.6), Cm(1.6)

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = INK
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
    normal.paragraph_format.space_after = Pt(2)
    normal.paragraph_format.line_spacing = 1.0
    doc.styles["List Bullet"].font.size = Pt(10.5)

    # ---- Başlık
    t = doc.add_paragraph()
    r = t.add_run("Titanic Yolcusu Hayatta Kalma Tahmini")
    r.bold, r.font.size, r.font.color.rgb = True, Pt(17), ACCENT
    t.paragraph_format.space_after = Pt(0)
    st = doc.add_paragraph()
    r = st.add_run("Eğitilmiş bir makine öğrenmesi modelinin Streamlit web uygulaması olarak sunulması")
    r.italic, r.font.size = True, Pt(11)
    st.paragraph_format.space_after = Pt(2)

    para(doc, f"**Ad Soyad:** [[Ad Soyad]] · **Öğrenci No:** [[Öğrenci No]] · "
              f"**Ders:** [[Ders Adı]] · **Tarih:** {date.today().strftime('%d.%m.%Y')}", space_after=0)
    para(doc, "**Canlı demo:** [[Streamlit Cloud linki]] · **Kaynak kod:** [[GitHub deposu linki]]",
         space_after=2)

    # ---- 1. Problem ve veri seti
    heading(doc, "1. Problem ve Veri Seti")
    para(doc,
         "Amaç, 1912 Titanic faciasındaki bir yolcunun **hayatta kalıp kalmadığını** yolcu bilgilerinden "
         "tahmin etmektir (ikili sınıflandırma). Veri olarak **OpenML Titanic** veri seti (data_id 40945) "
         "kullanıldı. Bu veri seti Kaggle \"Titanic\" yarışmasındaki yolcuların tamamını, test bölümü dahil "
         "etiketli olarak içerir ve scikit-learn'ün `fetch_openml` fonksiyonuyla kod içinden indirilir. "
         f"Veride **{ds['n_rows']} yolcu** var. Bunlardan {n_survived} kişi ({pct(ds['survival_rate'])}) hayatta kaldı. "
         f"Eksik değerler: yaş {ds['missing'].get('age', 0)}, bilet ücreti {ds['missing'].get('fare', 0)}, "
         f"biniş limanı {ds['missing'].get('embarked', 0)} kayıt. "
         "**boat** (filika numarası) ve **body** (ceset numarası) sütunları hedef değişkeni doğrudan "
         "sızdırdığı için çıkarıldı: filika numarası olan yolcu neredeyse kesin kurtulmuştur. "
         "Çok eksik veya modelle ilgisiz olan cabin, ticket ve home.dest sütunları da kullanılmadı.")

    # ---- 2. Ön işleme
    heading(doc, "2. Özellikler ve Ön İşleme")
    para(doc,
         "Model **8 özellik** kullanır: bilet sınıfı, cinsiyet, yaş, kardeş/eş sayısı, ebeveyn/çocuk sayısı, "
         "bilet ücreti, biniş limanı ve isimden düzenli ifadeyle çıkarılan **unvan**. Unvan değerleri Mr, Mrs, "
         "Miss, Master ve Diğer'dir (Mlle→Miss, Mme→Mrs; Dr, Rev, Col gibi az görülenler → Diğer). "
         "Unvan, yaş ve sosyal statü bilgisini birlikte taşır; örneğin Master erkek çocuk demektir. "
         "Ön işlemenin tamamı tek bir **scikit-learn Pipeline** içindedir. Sayısal alanlar medyanla doldurulup "
         "standartlaştırılır, kategorik alanlar en sık değerle doldurulup one-hot kodlanır. Böylece uygulamada "
         "kullanıcı girdisi eğitimdekiyle birebir aynı dönüşümden geçer ve eğitim–sunum tutarsızlığı oluşmaz.")

    # ---- 3. Model seçimi
    heading(doc, "3. Model Seçimi ve Sonuçlar")
    para(doc,
         f"Veri tabakalı olarak **%80 eğitim ({ds['n_train']})** ve **%20 test ({ds['n_test']})** "
         "kümelerine ayrıldı. Üç model eğitim kümesinde **GridSearchCV ile 5-katlı çapraz doğrulama (CV)** "
         "kullanılarak ayarlandı:")

    headers = ["Model", "Denenen\nkombinasyon", "En iyi parametreler", "CV doğruluğu\n(± std)",
               "Test\ndoğruluğu", "F1", "ROC-AUC"]
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ""
        run = cell.paragraphs[0].add_run(h)
        run.bold = True
        set_cell_bg(cell, "D9D9D9")  # açık gri başlık satırı
    for c in comp:
        params = ", ".join(f"{k}={v}" for k, v in c["best_params"].items())
        values = [c["model"], str(c["n_candidates"]), params,
                  f"{pct(c['cv_accuracy'])} ± {num(c['cv_std'] * 100, 1)}",
                  pct(c["test_accuracy"]), num(c["test_f1"]), num(c["test_roc_auc"])]
        row = table.add_row()
        for i, v in enumerate(values):
            row.cells[i].text = ""
            run = row.cells[i].paragraphs[0].add_run(v)
            if c["model"] == best["name"]:
                run.bold = True
    for row in table.rows:
        for i, cell in enumerate(row.cells):
            for p in cell.paragraphs:
                p.paragraph_format.space_after = Pt(0)
                if i > 0:
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                for r in p.runs:
                    r.font.size = Pt(9)
    widths = [Cm(3.3), Cm(1.9), Cm(4.6), Cm(2.6), Cm(1.9), Cm(1.4), Cm(1.6)]
    for row in table.rows:
        for w, cell in zip(widths, row.cells):
            cell.width = w

    choice = (
        f"Model seçimi test kümesine bakılmadan, en yüksek CV doğruluğuna göre yapıldı ve "
        f"**{best['name']}** seçildi ({pct(best['cv_accuracy'])} ± {num(best['cv_std'] * 100, 1)}). "
    )
    if by_test["model"] != best["name"]:
        choice += (
            f"{by_test['model']} test kümesinde daha yüksek görünse de ({pct(by_test['test_accuracy'])}) "
            "modeller arasındaki CV farkları standart sapmaların içinde kalıyor. Modeli test sonucuna göre "
            "seçmek, raporlanan başarıyı iyimser yönde yanlı yapardı. "
        )
    if best["name"] == "Lojistik Regresyon":
        choice += (
            "Lojistik regresyon ayrıca en basit ve yorumlanabilir modeldir: katsayıları her özelliğin "
            "etkisinin yönünü gösterir. Model dosyası yalnızca birkaç KB'tır ve tahmin anında üretilir; "
            "bu da web uygulaması için avantajdır. "
        )
    choice += (
        f"Seçilen modelin test sonuçları: doğruluk **{pct(tm['accuracy'])}**, kesinlik {num(tm['precision'])}, "
        f"duyarlılık {num(tm['recall'])}, F1 {num(tm['f1'])}, ROC-AUC {num(tm['roc_auc'])}. "
        f"Karışıklık matrisi: {tn} doğru negatif, {tp} doğru pozitif, {fp} yanlış pozitif, {fn} yanlış negatif."
    )
    p = para(doc, choice)
    p.paragraph_format.space_before = Pt(3)

    doc.add_picture(str(ROOT / "reports" / "feature_importance.png"), width=Cm(12))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.paragraphs[-1].paragraph_format.space_after = Pt(0)
    doc.paragraphs[-1].paragraph_format.keep_with_next = True  # şekil ile altyazısı ayrılmasın

    top = imp[:3]
    weakest = imp[-1]
    imp_text = (
        f"**Şekil 1.** Permütasyon önemi: bir özellik test kümesinde karıştırıldığında doğruluğun ne kadar "
        f"düştüğünü gösterir. En etkili özellik açık farkla **{top[0]['label'].lower()}** "
        f"({num(top[0]['mean'] * 100, 1)} puan); onu {top[1]['label'].lower()} ve {top[2]['label'].lower()} "
        "izliyor. Bu sonuç tarihsel \"önce kadınlar ve çocuklar\" kuralı ve sınıflar arası farkla tutarlıdır."
    )
    if weakest["mean"] <= 0.001:
        imp_text += (f" {weakest['label']} ek katkı sağlamıyor; bu bilginin büyük kısmı muhtemelen "
                     "bilet sınıfında zaten bulunuyor.")
    cap = para(doc, imp_text, size=9)
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # ---- 4. Teknoloji seçimi
    heading(doc, "4. Teknoloji Seçimi ve Gerekçesi")
    bullet(doc, "Ön işleme ve model tek bir Pipeline nesnesinde tutulur. Hiperparametre arama (GridSearchCV) "
                "ve permütasyon önemi kütüphanede hazır gelir. **joblib**, Pipeline'ı tek dosyaya kaydeder; "
                "uygulama bu dosyayı yükleyip doğrudan tahmin yapar.",
           bold_prefix="Python + scikit-learn: ")
    bullet(doc, "Form, seçim kutusu, metrik kartı ve grafik gibi arayüz bileşenleri doğrudan Python ile "
                "yazılır. HTML/CSS/JavaScript şablonu veya ayrı bir sunucu katmanı gerekmez; böylece emek "
                "modelin anlaşılır ve güvenli biçimde sunulmasına harcanır. Flask daha esnektir ama formu, "
                "şablonları ve hata gösterimini elle yazmayı gerektirir. Bu ödevin kapsamında Streamlit daha az "
                "kodla daha etkileşimli bir sonuç verir.",
           bold_prefix="Streamlit (Flask yerine): ")
    bullet(doc, "Uygulama GitHub deposundan ücretsiz olarak yayınlanır ve herkese açık bir canlı demo linki "
                "alınır. Sürümler `requirements.txt` içinde sabitlenmiştir; özellikle scikit-learn sürümü, "
                "kaydedilen modelin sunucuda sorunsuz yüklenmesi için önemlidir.",
           bold_prefix="Streamlit Community Cloud: ")
    bullet(doc, "Özellik önem grafiği etkileşimli Altair ile çizilir; rapordaki statik grafikler matplotlib ile "
                "üretilir.",
           bold_prefix="Altair / matplotlib: ")

    # ---- 5. Uygulama
    heading(doc, "5. Uygulama Özellikleri ve Hata Yönetimi")
    bullet(doc, "Modelin ihtiyaç duyduğu 8 özelliğin hepsi formdan girilir. Bilet sınıfı, cinsiyet, unvan ve "
                "liman seçim kutusuyla; yaş, kardeş/eş sayısı, ebeveyn/çocuk sayısı ve ücret metin kutusuyla "
                "alınır. Virgüllü ondalık da kabul edilir (ör. 0,5).",
           bold_prefix="Girdi: ")
    bullet(doc, "Sınıf adı (\"Hayatta Kalır\" / \"Hayatta Kalamaz\"), hayatta kalma ve kalamama olasılığı (%), "
                "olasılık çubuğu, modelin eminlik düzeyi ve genel hayatta kalma oranıyla kısa bir karşılaştırma "
                "gösterilir.",
           bold_prefix="Çıktı: ")
    bullet(doc, "Boş alan, sayı olmayan değer (ör. \"yirmi\"), negatif veya aralık dışı değer, tam sayı olmayan "
                "aile sayısı ve NaN/sonsuz değer yakalanır. Unvan ile cinsiyet çelişirse (ör. kadın + \"Mr\") de "
                "hata verilir. Her hata ilgili alanın altında Türkçe olarak gösterilir, ayrıca bir özet çıkar ve "
                "tahmin yapılmaz. Olağan dışı ama mümkün durumlar (40 yaşında \"Master\", 0 £ ücret, eğitim "
                "aralığı dışında bir değer) yalnızca uyarı olarak gösterilir. Model dosyası eksik ya da bozuksa "
                "da anlaşılır bir mesaj çıkar.",
           bold_prefix="Hata yönetimi: ")
    bullet(doc, "Kenar çubuğunda model bilgisi paneli (metrikler, model karşılaştırması, karışıklık matrisi), "
                "etkileşimli özellik önem grafiği ve formu tek tıkla dolduran 4 hazır örnek yolcu bulunur. "
                "Bunlardan biri hata mesajlarını göstermek için hazırlanmış hatalı bir girdidir.",
           bold_prefix="Ek özellikler: ")
    bullet(doc, "Doğrulama mantığı arayüzden bağımsız `validation.py` modülündedir ve 19 birim testiyle sınanır. "
                "Arayüz akışları Streamlit AppTest ile test edilmiştir.",
           bold_prefix="Test: ")

    para(doc, "**Kaynak:** Titanic veri seti, OpenML (https://www.openml.org/d/40945).", size=9).paragraph_format.space_before = Pt(3)

    doc.save(OUT)
    print(f"Kaydedildi: {OUT.name}")


if __name__ == "__main__":
    build()
