import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from validation import validate_inputs  # noqa: E402

VALID = {
    "pclass": 1,
    "sex": "female",
    "age": "29",
    "sibsp": "0",
    "parch": "0",
    "fare": "211,34",
    "embarked": "S",
    "title": "Miss",
}


def with_(**changes):
    raw = dict(VALID)
    raw.update(changes)
    return raw


class ValidInputTests(unittest.TestCase):
    def test_valid_input_is_cleaned(self):
        clean, errors, warnings = validate_inputs(VALID)
        self.assertEqual(errors, {})
        self.assertEqual(warnings, [])
        self.assertEqual(clean["age"], 29.0)
        self.assertEqual(clean["fare"], 211.34)  # virgüllü ondalık
        self.assertIsInstance(clean["sibsp"], int)

    def test_dot_decimal_and_spaces(self):
        clean, errors, _ = validate_inputs(with_(age=" 0.5 ", fare="7.25"))
        self.assertEqual(errors, {})
        self.assertEqual(clean["age"], 0.5)

    def test_integer_written_as_float(self):
        clean, errors, _ = validate_inputs(with_(sibsp="2.0"))
        self.assertEqual(errors, {})
        self.assertEqual(clean["sibsp"], 2)


class MissingInputTests(unittest.TestCase):
    def test_empty_form_reports_every_field(self):
        raw = {k: None for k in VALID}
        clean, errors, _ = validate_inputs(raw)
        self.assertIsNone(clean)
        self.assertEqual(set(errors), set(VALID))
        self.assertIn("boş bırakılamaz", errors["age"])
        self.assertIn("seçin", errors["pclass"])

    def test_blank_text(self):
        _, errors, _ = validate_inputs(with_(fare="   "))
        self.assertIn("Bilet ücreti alanı boş bırakılamaz", errors["fare"])


class InvalidInputTests(unittest.TestCase):
    def test_letters_in_age(self):
        _, errors, _ = validate_inputs(with_(age="abc"))
        self.assertIn("Yaş sayı olmalıdır", errors["age"])

    def test_nan_and_inf_rejected(self):
        for bad in ("nan", "inf", "-inf"):
            _, errors, _ = validate_inputs(with_(fare=bad))
            self.assertIn("fare", errors, bad)

    def test_negative(self):
        _, errors, _ = validate_inputs(with_(age="-3"))
        self.assertIn("negatif olamaz", errors["age"])

    def test_out_of_range(self):
        _, errors, _ = validate_inputs(with_(age="150", sibsp="25", fare="5000"))
        self.assertIn("arasında olmalıdır", errors["age"])
        self.assertIn("sibsp", errors)
        self.assertIn("fare", errors)

    def test_age_zero(self):
        _, errors, _ = validate_inputs(with_(age="0"))
        self.assertIn("0 olamaz", errors["age"])

    def test_non_integer_count(self):
        _, errors, _ = validate_inputs(with_(parch="1,5"))
        self.assertIn("tam sayı olmalıdır", errors["parch"])

    def test_unknown_select_value(self):
        _, errors, _ = validate_inputs(with_(embarked="X"))
        self.assertIn("Geçersiz seçim", errors["embarked"])


class LogicTests(unittest.TestCase):
    def test_female_with_male_title(self):
        _, errors, _ = validate_inputs(with_(sex="female", title="Mr"))
        self.assertIn("uyuşmuyor", errors["title"])

    def test_male_with_female_title(self):
        _, errors, _ = validate_inputs(with_(sex="male", title="Mrs"))
        self.assertIn("uyuşmuyor", errors["title"])

    def test_rare_title_any_sex(self):
        _, errors, _ = validate_inputs(with_(sex="female", title="Rare"))
        self.assertEqual(errors, {})


class WarningTests(unittest.TestCase):
    def test_adult_master_warns(self):
        clean, errors, warnings = validate_inputs(with_(sex="male", title="Master", age="40"))
        self.assertEqual(errors, {})
        self.assertIsNotNone(clean)
        self.assertTrue(any("Master" in w for w in warnings))

    def test_child_mr_warns(self):
        _, _, warnings = validate_inputs(with_(sex="male", title="Mr", age="6"))
        self.assertTrue(any("Mr" in w for w in warnings))

    def test_zero_fare_warns(self):
        clean, _, warnings = validate_inputs(with_(fare="0"))
        self.assertIsNotNone(clean)
        self.assertTrue(any("0 girildi" in w for w in warnings))

    def test_beyond_training_range_warns(self):
        clean, _, warnings = validate_inputs(with_(age="92"))
        self.assertIsNotNone(clean)
        self.assertTrue(any("eğitim verisindeki" in w for w in warnings))


if __name__ == "__main__":
    unittest.main()
