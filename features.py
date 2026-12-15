"""Eğitim, uygulama ve rapor tarafından ortak kullanılan özellik tanımları."""

import re

import numpy as np
import pandas as pd

TARGET = "survived"

NUMERIC = ["age", "fare", "sibsp", "parch"]
CATEGORICAL = ["pclass", "sex", "embarked", "title"]
FEATURES = ["pclass", "sex", "age", "sibsp", "parch", "fare", "embarked", "title"]

# Arayüz, grafik ve raporda kullanılan Türkçe özellik adları
FEATURE_LABELS = {
    "pclass": "Bilet sınıfı",
    "sex": "Cinsiyet",
    "age": "Yaş",
    "sibsp": "Kardeş/eş sayısı",
    "parch": "Ebeveyn/çocuk sayısı",
    "fare": "Bilet ücreti",
    "embarked": "Biniş limanı",
    "title": "Unvan",
}

# Kategorik değerlerin modeldeki kodları -> arayüzde görünen adları
PCLASS_LABELS = {1: "1. sınıf", 2: "2. sınıf", 3: "3. sınıf"}
SEX_LABELS = {"female": "Kadın", "male": "Erkek"}
EMBARKED_LABELS = {
    "S": "Southampton (İngiltere)",
    "C": "Cherbourg (Fransa)",
    "Q": "Queenstown (İrlanda)",
}
TITLE_LABELS = {
    "Mr": "Mr (yetişkin erkek)",
    "Mrs": "Mrs (evli kadın)",
    "Miss": "Miss (bekâr kadın / kız çocuk)",
    "Master": "Master (erkek çocuk)",
    "Rare": "Diğer (Dr, Rev, Col, Kontes...)",
}

CLASS_NAMES = {0: "Hayatta Kalamaz", 1: "Hayatta Kalır"}

_TITLE_MAP = {
    "Mr": "Mr",
    "Mrs": "Mrs",
    "Mme": "Mrs",
    "Miss": "Miss",
    "Mlle": "Miss",
    "Ms": "Miss",
    "Master": "Master",
}

_TITLE_RE = re.compile(r",\s*([^.]+)\.")


def extract_title(name: str) -> str:
    """'Braund, Mr. Owen Harris' -> 'Mr'. Az görülen unvanlar 'Rare' olur."""
    if not isinstance(name, str):
        return "Rare"
    match = _TITLE_RE.search(name)
    if not match:
        return "Rare"
    raw = match.group(1).strip()
    # 'the Countess' gibi önekleri temizle
    raw = raw.split()[-1]
    return _TITLE_MAP.get(raw, "Rare")


def build_feature_frame(df: pd.DataFrame) -> pd.DataFrame:
    """Ham OpenML Titanic tablosundan modelin beklediği 8 sütunlu tabloyu üretir."""
    out = pd.DataFrame(
        {
            "pclass": df["pclass"].astype(int),
            "sex": df["sex"].astype(str),
            "age": pd.to_numeric(df["age"], errors="coerce"),
            "sibsp": pd.to_numeric(df["sibsp"], errors="coerce"),
            "parch": pd.to_numeric(df["parch"], errors="coerce"),
            "fare": pd.to_numeric(df["fare"], errors="coerce"),
            # Eksik liman np.nan kalmalı (SimpleImputer None'u eksik saymaz)
            "embarked": df["embarked"].astype("object").where(df["embarked"].notna(), np.nan),
            "title": df["name"].map(extract_title),
        }
    )
    return out[FEATURES]
