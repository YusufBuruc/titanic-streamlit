"""Titanic Hayatta Kalma Tahmini — Streamlit web uygulaması.

Çalıştırma:  streamlit run app.py
"""

import json
from pathlib import Path

import altair as alt
import joblib
import pandas as pd
import streamlit as st

from features import (
    CLASS_NAMES,
    EMBARKED_LABELS,
    FEATURE_LABELS,
    FEATURES,
    PCLASS_LABELS,
    SEX_LABELS,
    TITLE_LABELS,
)
from validation import validate_inputs

ROOT = Path(__file__).resolve().parent
MODEL_PATH = ROOT / "model" / "titanic_model.joblib"
METRICS_PATH = ROOT / "model" / "metrics.json"

st.set_page_config(page_title="Titanic Hayatta Kalma Tahmini", page_icon="🚢", layout="wide")


def pct(x: float) -> str:
    """0.834 -> '%83,4' (Türkçe yazım)."""
    return f"%{x * 100:.1f}".replace(".", ",")


def num(x: float, digits: int = 3) -> str:
    return f"{x:.{digits}f}".replace(".", ",")


# ---------------------------------------------------------------- model yükleme
@st.cache_resource(show_spinner="Model yükleniyor...")
def load_model():
    return joblib.load(MODEL_PATH)


@st.cache_data
def load_metrics():
    with open(METRICS_PATH, encoding="utf-8") as fh:
        return json.load(fh)


if not MODEL_PATH.exists() or not METRICS_PATH.exists():
    st.error(
        "Model dosyası bulunamadı. Uygulamayı başlatmadan önce modeli eğitmek için "
        "proje klasöründe `python train.py` komutunu çalıştırın."
    )
    st.stop()

try:
    model = load_model()
    metrics = load_metrics()
except Exception as exc:  # bozuk dosya, sürüm uyuşmazlığı vb.
    st.error(
        "Model yüklenemedi. Dosya bozuk olabilir veya scikit-learn sürümü uyumsuz olabilir. "
        "`requirements.txt` içindeki sürümleri kurup `python train.py` ile modeli yeniden eğitin."
    )
    with st.expander("Teknik ayrıntı"):
        st.code(repr(exc))
    st.stop()


# ---------------------------------------------------------------- form durumu ve örnek yolcular
FIELDS = ["pclass", "sex", "age", "sibsp", "parch", "fare", "embarked", "title"]
EMPTY = {"pclass": None, "sex": None, "embarked": None, "title": None,
         "age": "", "sibsp": "", "parch": "", "fare": ""}

EXAMPLES = {
    "👩 1. sınıf genç kadın": {"pclass": 1, "sex": "female", "age": "24", "sibsp": "0",
                              "parch": "0", "fare": "120", "embarked": "C", "title": "Miss"},
    "👨 3. sınıf yetişkin erkek": {"pclass": 3, "sex": "male", "age": "30", "sibsp": "0",
                                  "parch": "0", "fare": "8,05", "embarked": "S", "title": "Mr"},
    "👦 2. sınıf erkek çocuk": {"pclass": 2, "sex": "male", "age": "4", "sibsp": "1",
                               "parch": "1", "fare": "26", "embarked": "S", "title": "Master"},
    "⚠️ Hatalı girdi örneği": {"pclass": 3, "sex": "female", "age": "yirmi", "sibsp": "-1",
                              "parch": "", "fare": "abc", "embarked": None, "title": "Mr"},
}

for field in FIELDS:
    st.session_state.setdefault(f"in_{field}", EMPTY[field])


def fill_form(values: dict):
    for field in FIELDS:
        st.session_state[f"in_{field}"] = values[field]


# ---------------------------------------------------------------- kenar çubuğu: model bilgisi
best = metrics["best_model"]
tm = metrics["test_metrics"]
ds = metrics["dataset"]

with st.sidebar:
    st.header("📊 Model bilgisi")
    st.markdown(f"**Kullanılan model:** {best['name']}")
    st.caption("Parametreler: " + ", ".join(f"{k}={v}" for k, v in best["params"].items()))

    c1, c2 = st.columns(2)
    c1.metric("Test doğruluğu", pct(tm["accuracy"]))
    c2.metric("F1 skoru", num(tm["f1"]))
    c1.metric("ROC-AUC", num(tm["roc_auc"]))
    c2.metric("CV doğruluğu", pct(best["cv_accuracy"]),
              help="Eğitim setinde 5-katlı çapraz doğrulama ortalaması")

    st.subheader("Model karşılaştırması")
    rows = "\n".join(
        f"| {'**' + c['model'] + '**' if c['model'] == best['name'] else c['model']} "
        f"| {pct(c['cv_accuracy'])} | {pct(c['test_accuracy'])} |"
        for c in metrics["comparison"]
    )
    st.markdown("| Model | CV | Test |\n|---|---|---|\n" + rows)
    st.caption(
        "Üç model GridSearchCV ile ayarlandı. Seçim, test setine bakılmadan en yüksek "
        "çapraz doğrulama (CV) doğruluğuna göre yapıldı; test seti yalnızca son değerlendirme içindir."
    )

    with st.expander("Karışıklık matrisi (test seti)"):
        (tn, fp), (fn, tp) = metrics["confusion_matrix"]
        st.markdown(
            "Satırlar gerçek durumu, sütunlar modelin tahminini gösterir.\n\n"
            "| | Kalamaz | Kalır |\n|---|---|---|\n"
            f"| **Kalamadı** | {tn} | {fp} |\n"
            f"| **Kaldı** | {fn} | {tp} |"
        )
        st.caption(f"Kesinlik {num(tm['precision'])} · Duyarlılık {num(tm['recall'])}")

    with st.expander("Veri seti"):
        st.markdown(
            f"- Kaynak: **OpenML – Titanic** (veri kimliği 40945)\n"
            f"- Yolcu sayısı: **{ds['n_rows']}** (eğitim {ds['n_train']} / test {ds['n_test']})\n"
            f"- Genel hayatta kalma oranı: **{pct(ds['survival_rate'])}**\n"
            f"- Eksik yaş: {ds['missing'].get('age', 0)}, eksik ücret: {ds['missing'].get('fare', 0)}, "
            f"eksik liman: {ds['missing'].get('embarked', 0)} (eğitimde medyan / en sık değer ile dolduruldu)"
        )


# ---------------------------------------------------------------- ana sayfa
st.title("🚢 Titanic Yolcusu Hayatta Kalma Tahmini")
st.markdown(
    "1912'deki Titanic faciasında bir yolcunun hayatta kalıp kalamayacağını, eğitilmiş bir "
    "makine öğrenmesi modeliyle tahmin edin. Yolcu bilgilerini girip **Tahmin Et** butonuna basın "
    "veya hazır bir örnek yolcu seçin."
)

st.markdown("**Hazır örnek yolcular**")
cols = st.columns(len(EXAMPLES) + 1)
for col, (name, values) in zip(cols, EXAMPLES.items()):
    col.button(name, on_click=fill_form, args=(values,), width="stretch")
cols[-1].button("🧹 Formu temizle", on_click=fill_form, args=(EMPTY,), width="stretch")

placeholders = {}
with st.form("passenger_form"):
    left, middle, right = st.columns(3)

    with left:
        st.markdown("##### 👤 Kişisel bilgiler")
        sex = st.selectbox(FEATURE_LABELS["sex"], list(SEX_LABELS), format_func=SEX_LABELS.get,
                           placeholder="Seçiniz...", key="in_sex")
        placeholders["sex"] = st.empty()
        title = st.selectbox(FEATURE_LABELS["title"], list(TITLE_LABELS),
                             format_func=TITLE_LABELS.get, placeholder="Seçiniz...", key="in_title",
                             help="Yolcunun isminde geçen unvan (ör. 'Braund, **Mr.** Owen').")
        placeholders["title"] = st.empty()
        age = st.text_input(FEATURE_LABELS["age"], placeholder="ör. 29", key="in_age",
                            help="Yıl olarak (0–100). 1 yaşından küçük bebekler için ondalık girin (ör. 0,5).")
        placeholders["age"] = st.empty()

    with middle:
        st.markdown("##### 👨‍👩‍👧 Gemideki aile")
        sibsp = st.text_input(FEATURE_LABELS["sibsp"], placeholder="ör. 1", key="in_sibsp",
                              help="Gemideki kardeş + eş sayısı, tam sayı (0–10).")
        placeholders["sibsp"] = st.empty()
        parch = st.text_input(FEATURE_LABELS["parch"], placeholder="ör. 0", key="in_parch",
                              help="Gemideki ebeveyn + çocuk sayısı, tam sayı (0–10).")
        placeholders["parch"] = st.empty()

    with right:
        st.markdown("##### 🎫 Bilet bilgileri")
        pclass = st.selectbox(FEATURE_LABELS["pclass"], list(PCLASS_LABELS),
                              format_func=PCLASS_LABELS.get, placeholder="Seçiniz...", key="in_pclass")
        placeholders["pclass"] = st.empty()
        fare = st.text_input(FEATURE_LABELS["fare"] + " (£)", placeholder="ör. 32,5", key="in_fare",
                             help="1912 İngiliz sterlini, 0–600. Veride ortanca ≈ 14,5 £; "
                                  "1. sınıf ortalaması ≈ 87 £.")
        placeholders["fare"] = st.empty()
        embarked = st.selectbox(FEATURE_LABELS["embarked"], list(EMBARKED_LABELS),
                                format_func=EMBARKED_LABELS.get, placeholder="Seçiniz...",
                                key="in_embarked")
        placeholders["embarked"] = st.empty()

    submitted = st.form_submit_button("🔮 Tahmin Et", type="primary", width="stretch")


# ---------------------------------------------------------------- tahmin
if submitted:
    raw = {"pclass": pclass, "sex": sex, "age": age, "sibsp": sibsp, "parch": parch,
           "fare": fare, "embarked": embarked, "title": title}
    clean, errors, warnings = validate_inputs(raw)

    if errors:
        for field, message in errors.items():
            placeholders[field].error(message, icon="⚠️")
        ordered = [FEATURE_LABELS[f] for f in FIELDS if f in errors]
        st.error(
            f"**Tahmin yapılamadı — {len(errors)} alanda sorun var:** {', '.join(ordered)}. "
            "Formda ⚠️ ile işaretlenen mesajlara göre düzeltip tekrar deneyin.",
            icon="🚫",
        )
    else:
        for w in warnings:
            st.warning(w, icon="ℹ️")
        try:
            X = pd.DataFrame([clean])[FEATURES]
            proba = float(model.predict_proba(X)[0, 1])
        except Exception as exc:
            st.error(
                "Tahmin sırasında beklenmeyen bir hata oluştu. Girdileri kontrol edip tekrar deneyin; "
                "sorun sürerse modeli `python train.py` ile yeniden eğitin."
            )
            with st.expander("Teknik ayrıntı"):
                st.code(repr(exc))
        else:
            label = 1 if proba >= 0.5 else 0
            margin = abs(proba - 0.5)
            confidence = "yüksek" if margin >= 0.3 else "orta" if margin >= 0.15 else "düşük (sınırda)"

            with st.container(border=True):
                icon = "🛟" if label == 1 else "⚓"
                st.subheader(f"{icon} Tahmin: {CLASS_NAMES[label]}")
                m1, m2, m3 = st.columns(3)
                m1.metric("Hayatta kalma olasılığı", pct(proba))
                m2.metric("Hayatta kalamama olasılığı", pct(1 - proba))
                m3.metric("Modelin eminlik düzeyi", confidence.split(" ")[0].capitalize(),
                          help="Olasılığın %50 karar eşiğinden uzaklığına göre: "
                               "≥30 puan yüksek, 15–30 puan orta, <15 puan düşük.")
                st.progress(proba, text=f"Hayatta kalma olasılığı: {pct(proba)}")
                st.markdown(
                    f"Model bu yolcunun hayatta kalma olasılığını **{pct(proba)}** olarak tahmin ediyor "
                    f"ve %50 eşiğine göre **{CLASS_NAMES[label].lower()}** sınıfına atıyor "
                    f"(eminlik: {confidence}). Karşılaştırma için veri setindeki tüm yolcuların "
                    f"hayatta kalma oranı {pct(ds['survival_rate'])}."
                )
                with st.expander("Modele gönderilen değerler"):
                    shown = {
                        FEATURE_LABELS["pclass"]: PCLASS_LABELS[clean["pclass"]],
                        FEATURE_LABELS["sex"]: SEX_LABELS[clean["sex"]],
                        FEATURE_LABELS["age"]: clean["age"],
                        FEATURE_LABELS["sibsp"]: clean["sibsp"],
                        FEATURE_LABELS["parch"]: clean["parch"],
                        FEATURE_LABELS["fare"]: clean["fare"],
                        FEATURE_LABELS["embarked"]: EMBARKED_LABELS[clean["embarked"]],
                        FEATURE_LABELS["title"]: TITLE_LABELS[clean["title"]],
                    }
                    st.dataframe(pd.DataFrame(shown.items(), columns=["Özellik", "Değer"]).astype(str),
                                 hide_index=True, width="stretch")


# ---------------------------------------------------------------- özellik önemi
st.divider()
st.subheader("🔍 Model hangi özelliklere bakıyor?")
st.caption(
    "Permütasyon önemi: bir özelliğin değerleri test setinde rastgele karıştırıldığında modelin "
    "doğruluğu ortalama kaç yüzde puan düşüyor? Değer büyüdükçe model o özelliğe daha çok dayanıyor."
)

imp = pd.DataFrame(metrics["feature_importance"])
imp["value"] = imp["mean"] * 100
imp["std_pp"] = imp["std"] * 100
imp["value_txt"] = imp["value"].map(lambda v: num(v, 1))
imp["std_txt"] = imp["std_pp"].map(lambda v: num(v, 1))
imp["label_x"] = imp["value"].clip(lower=0)  # negatif değerin etiketi çubuğun üstüne binmesin

# Tema .streamlit/config.toml'da açık (light) olarak sabitlendi; renkler buna göre
bar_color = "#257de0"
text_color = "#191919"

base = alt.Chart(imp).encode(
    y=alt.Y("label:N", sort="-x", title=None, axis=alt.Axis(labelLimit=200, labelFontSize=13)),
    tooltip=[
        alt.Tooltip("label:N", title="Özellik"),
        alt.Tooltip("value_txt:N", title="Doğruluk düşüşü (puan)"),
        alt.Tooltip("std_txt:N", title="Standart sapma"),
    ],
)
bars = base.mark_bar(size=18, cornerRadiusEnd=4, color=bar_color).encode(
    x=alt.X(
        "value:Q",
        title="Doğruluktaki ortalama düşüş (yüzde puan)",
        axis=alt.Axis(tickCount=5, labelExpr="replace(datum.label, '.', ',')"),
        scale=alt.Scale(nice=True),
    )
)
labels = base.mark_text(align="left", dx=5, color=text_color, fontSize=12).encode(
    x="label_x:Q",
    text="value_txt:N",
)
st.altair_chart((bars + labels).properties(height=320), width="stretch")

with st.expander("Tablo olarak göster"):
    st.dataframe(
        imp[["label", "value", "std_pp"]].rename(
            columns={"label": "Özellik", "value": "Doğruluk düşüşü (puan)", "std_pp": "Std"}
        ).round(2),
        hide_index=True,
        width="stretch",
    )

st.caption(
    "Bu uygulama bir ders ödevi kapsamında hazırlanmıştır; tahminler tarihsel veriye dayalı "
    "istatistiksel bir modelin çıktısıdır."
)
