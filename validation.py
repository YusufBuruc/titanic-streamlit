"""Kullanıcı girdilerinin doğrulanması.

Streamlit'ten bağımsız, saf fonksiyonlardan oluşur; bu sayede birim testleriyle sınanabilir.
`validate_inputs` üç şey döndürür:
  clean    -> modele verilecek, tipleri düzeltilmiş sözlük (hata varsa None)
  errors   -> {alan: mesaj}  tahmini engelleyen hatalar
  warnings -> [mesaj]        tahmine izin veren ama kullanıcının bilmesi gereken durumlar
"""

import math

from features import EMBARKED_LABELS, PCLASS_LABELS, SEX_LABELS, TITLE_LABELS

# Kabul edilen aralıklar (makul fiziksel sınırlar)
LIMITS = {
    "age": (0.0, 100.0),
    "sibsp": (0, 10),
    "parch": (0, 10),
    "fare": (0.0, 600.0),
}

# Eğitim verisindeki en büyük değerler: üstü kabul edilir ama uyarı verilir
DATA_MAX = {"age": 80, "sibsp": 8, "parch": 9, "fare": 512.33}

SELECT_MESSAGES = {
    "pclass": "Lütfen bilet sınıfını seçin.",
    "sex": "Lütfen cinsiyeti seçin.",
    "embarked": "Lütfen biniş limanını seçin.",
    "title": "Lütfen unvanı seçin.",
}

ALLOWED = {
    "pclass": set(PCLASS_LABELS),
    "sex": set(SEX_LABELS),
    "embarked": set(EMBARKED_LABELS),
    "title": set(TITLE_LABELS),
}

MALE_TITLES = {"Mr", "Master"}
FEMALE_TITLES = {"Mrs", "Miss"}


def _fmt(x) -> str:
    """Sayıyı Türkçe ondalık virgülle yazar: 0.5 -> '0,5', 29.0 -> '29'."""
    if float(x).is_integer():
        return str(int(x))
    return f"{x:g}".replace(".", ",")


def parse_number(text, label: str, *, integer: bool, low, high, example: str):
    """Metin kutusundaki değeri sayıya çevirir. (değer, hata_mesajı) döndürür."""
    if text is None or str(text).strip() == "":
        return None, f"{label} alanı boş bırakılamaz."

    cleaned = str(text).strip().replace(" ", "")
    if cleaned.count(",") == 1 and "." not in cleaned:
        cleaned = cleaned.replace(",", ".")  # Türkçe ondalık virgül: 29,5 -> 29.5

    try:
        value = float(cleaned)
    except ValueError:
        return None, f"{label} sayı olmalıdır (ör. {example}). Girilen: '{text}'."
    if not math.isfinite(value):
        return None, f"{label} geçerli bir sayı olmalıdır (ör. {example})."

    if integer:
        if not value.is_integer():
            return None, f"{label} tam sayı olmalıdır (ör. 0, 1, 2). Girilen: '{text}'."
        value = int(value)

    if value < 0:
        return None, f"{label} negatif olamaz."
    if value < low or value > high:
        return None, f"{label} {_fmt(low)} ile {_fmt(high)} arasında olmalıdır. Girilen: {_fmt(value)}."
    return value, None


def validate_inputs(raw: dict):
    errors: dict[str, str] = {}
    warnings: list[str] = []
    clean: dict = {}

    # 1) Seçim alanları
    for field, message in SELECT_MESSAGES.items():
        value = raw.get(field)
        if value is None or value == "":
            errors[field] = message
        elif value not in ALLOWED[field]:
            errors[field] = f"Geçersiz seçim: '{value}'. Lütfen listeden bir değer seçin."
        else:
            clean[field] = value

    # 2) Sayısal alanlar
    specs = {
        "age": dict(label="Yaş", integer=False, example="29 veya 0,5"),
        "sibsp": dict(label="Kardeş/eş sayısı", integer=True, example="1"),
        "parch": dict(label="Ebeveyn/çocuk sayısı", integer=True, example="0"),
        "fare": dict(label="Bilet ücreti", integer=False, example="32,5"),
    }
    for field, spec in specs.items():
        low, high = LIMITS[field]
        value, error = parse_number(raw.get(field), low=low, high=high, **spec)
        if error:
            errors[field] = error
        else:
            clean[field] = value

    if "age" in clean and clean["age"] == 0:
        errors["age"] = "Yaş 0 olamaz. 1 yaşından küçük bebekler için ondalık girin (ör. 0,5)."
        del clean["age"]

    # 3) Mantık kontrolleri (hata: tahmin yapılmaz)
    sex, title = clean.get("sex"), clean.get("title")
    if sex == "female" and title in MALE_TITLES:
        errors["title"] = (
            f"Unvan ile cinsiyet uyuşmuyor: '{title}' unvanı erkek yolcular içindir, "
            "ancak cinsiyet 'Kadın' seçildi. Cinsiyeti veya unvanı düzeltin."
        )
    elif sex == "male" and title in FEMALE_TITLES:
        errors["title"] = (
            f"Unvan ile cinsiyet uyuşmuyor: '{title}' unvanı kadın yolcular içindir, "
            "ancak cinsiyet 'Erkek' seçildi. Cinsiyeti veya unvanı düzeltin."
        )

    # 4) Uyarılar (tahmin yapılır)
    age = clean.get("age")
    if age is not None and "title" not in errors:
        if title == "Master" and age >= 15:
            warnings.append(
                f"'Master' unvanı 1912'de genellikle 15 yaş altı erkek çocuklar için kullanılırdı "
                f"(girilen yaş: {_fmt(age)}). Yetişkin erkekler için 'Mr' daha uygundur."
            )
        if title == "Mr" and age < 12:
            warnings.append(
                f"'Mr' unvanı yetişkin erkekler içindir (girilen yaş: {_fmt(age)}). "
                "Erkek çocuklar için 'Master' kullanılırdı."
            )
        if title == "Mrs" and age < 14:
            warnings.append(
                f"'Mrs' unvanı evli kadınlar içindir; girilen yaş ({_fmt(age)}) için olağan dışı."
            )
    if clean.get("fare") == 0:
        warnings.append(
            "Bilet ücreti 0 girildi. Veri setinde ücretsiz seyahat eden çok az yolcu var; "
            "sonucu dikkatle yorumlayın."
        )
    for field, label in (("age", "yaş"), ("sibsp", "kardeş/eş sayısı"),
                         ("parch", "ebeveyn/çocuk sayısı"), ("fare", "bilet ücreti")):
        if field in clean and clean[field] > DATA_MAX[field]:
            warnings.append(
                f"Girilen {label} ({_fmt(clean[field])}) eğitim verisindeki en yüksek değerden "
                f"({_fmt(DATA_MAX[field])}) büyük; model bu aralıkta daha az güvenilirdir."
            )

    if errors:
        return None, errors, warnings
    return clean, errors, warnings
