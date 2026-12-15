"""Unit tests for the v2 re-analysis. Run from the repository root:
    python -I v2/tests/test_core.py
"""
import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cloud  # noqa: E402
import data  # noqa: E402
import stats  # noqa: E402


class TestCoordinatesAndNights(unittest.TestCase):
    def test_packed_latitude_is_converted_to_degrees(self):
        got = data.dms_to_degrees(pd.Series(["333440727"])).iloc[0]
        self.assertAlmostEqual(got, 33 + 34 / 60 + 40.727 / 3600, places=9)

    def test_zero_or_blank_coordinate_is_missing(self):
        got = data.dms_to_degrees(pd.Series(["0", None]))
        self.assertTrue(got.isna().all())

    def test_accident_before_nine_belongs_to_previous_night(self):
        t = pd.Series(pd.to_datetime(["2019-01-02 08:59", "2019-01-02 09:00", "2019-01-02 23:30"]))
        got = data.night_date(t).dt.strftime("%Y-%m-%d").tolist()
        self.assertEqual(got, ["2019-01-01", "2019-01-02", "2019-01-02"])


class TestCloudText(unittest.TestCase):
    def test_single_words(self):
        self.assertAlmostEqual(cloud.text_to_cloud("快晴"), 0.5)
        self.assertAlmostEqual(cloud.text_to_cloud("薄曇"), 6.5)
        self.assertAlmostEqual(cloud.text_to_cloud("晴"), 5.0)
        self.assertAlmostEqual(cloud.text_to_cloud("雨"), 9.5)

    def test_spell_of_rain_makes_a_cloudy_night_cloudier_not_clearer(self):
        self.assertAlmostEqual(cloud.text_to_cloud("曇時々晴"), 7.7)
        self.assertAlmostEqual(cloud.text_to_cloud("曇時々晴一時雨"), 0.7 * 7.7 + 0.3 * 9.5)
        self.assertGreater(cloud.text_to_cloud("曇時々晴一時雨"), cloud.text_to_cloud("曇時々晴"))

    def test_then_separates_the_outermost_periods(self):
        self.assertAlmostEqual(cloud.text_to_cloud("晴後曇一時雨"), 0.5 * 5.0 + 0.5 * 9.5)
        self.assertAlmostEqual(cloud.text_to_cloud("曇後一時雨"), 9.5)

    def test_compound_then_briefly_takes_the_weights_of_briefly(self):
        self.assertAlmostEqual(cloud.text_to_cloud("晴後一時雨"), 0.7 * 5.0 + 0.3 * 9.5)

    def test_unknown_word_beside_a_known_word_is_ignored_and_alone_is_empty(self):
        self.assertAlmostEqual(cloud.text_to_cloud("晴ほげ"), 5.0)
        self.assertAlmostEqual(cloud.text_to_cloud("曇晴"), 5.0)  # checked in the order of CLOUD_BASE, not of the text
        self.assertTrue(np.isnan(cloud.text_to_cloud("晴一時ほげ")))

    def test_accompanying_note_is_dropped(self):
        self.assertAlmostEqual(cloud.text_to_cloud("晴、雷を伴う"), 5.0)
        self.assertAlmostEqual(cloud.text_to_cloud("曇時々晴、あられを伴う"), 7.7)

    def test_missing_and_unknown_texts_are_empty(self):
        for t in ("", "--", "×", None, "ほげ"):
            self.assertTrue(np.isnan(cloud.text_to_cloud(t)), t)

    def test_distance_tokyo_osaka(self):
        km = cloud.great_circle_km(35.6895, 139.6917, 34.6937, 135.5023)
        self.assertTrue(390 < km < 405, km)


def simulated(seed=1):
    rng = np.random.default_rng(seed)
    rows = []
    for s in range(40):
        base = rng.uniform(1, 6)
        for _ in range(4):
            fm = int(rng.random() < 0.3)
            x2 = int(rng.random() < 0.5)
            rows.append((s, fm, x2, rng.poisson(base * np.exp(0.2 * fm - 0.3 * x2))))
    d = pd.DataFrame(rows, columns=["stratum", "fm", "x2", "count"])
    d.loc[d.stratum == 0, "count"] = 3  # a stratum whose counts are all equal
    d.loc[d.stratum == 1, "count"] = 0  # a stratum with no event
    return d


class TestConditionalPoisson(unittest.TestCase):
    def test_matches_poisson_with_one_indicator_per_stratum(self):
        d = stats.informative(simulated())
        fit = stats.conditional_poisson(d, ["fm", "x2"])
        X = pd.concat([d[["fm", "x2"]].astype(float), pd.get_dummies(d.stratum, dtype=float)], axis=1)
        glm = sm.GLM(d["count"].astype(float), X, family=sm.families.Poisson()).fit()
        np.testing.assert_allclose(fit["b"], glm.params[["fm", "x2"]].to_numpy(), rtol=1e-7)
        np.testing.assert_allclose(np.sqrt(np.diag(fit["V_model"])), glm.bse[["fm", "x2"]].to_numpy(), rtol=1e-6)
        self.assertAlmostEqual(fit["phi"], glm.pearson_chi2 / glm.df_resid, places=8)

    def test_informative_keeps_equal_count_strata_and_drops_empty_ones(self):
        d = stats.informative(simulated())
        self.assertIn(0, set(d.stratum))
        self.assertNotIn(1, set(d.stratum))

    def test_cluster_robust_covariance_matches_poisson_with_one_indicator_per_stratum(self):
        d = stats.informative(simulated())
        d["cl"] = np.arange(len(d)) % 7  # clusters that cut across strata, as lunar cycles do
        fit = stats.conditional_poisson(d, ["fm", "x2"], cluster="cl")
        X = pd.concat([d[["fm", "x2"]].astype(float), pd.get_dummies(d.stratum, dtype=float)], axis=1)
        glm = sm.GLM(d["count"].astype(float), X, family=sm.families.Poisson()).fit(
            cov_type="cluster", cov_kwds={"groups": d["cl"].to_numpy(), "use_correction": False})
        G = 7
        np.testing.assert_allclose(fit["V"] * (G - 1) / G, glm.cov_params().loc[["fm", "x2"], ["fm", "x2"]].to_numpy(),
                                   rtol=1e-6)
        self.assertEqual(fit["df_t"], G - 1)
        c = stats.contrast(fit, {"fm": 1})
        self.assertGreater(c["hi"] / c["rr"], np.exp(1.96 * c["se"]))  # t on G-1 df is wider than the normal

    def test_contrast_of_two_terms_uses_their_covariance(self):
        d = stats.informative(simulated())
        fit = stats.conditional_poisson(d, ["fm", "x2"])
        c = stats.contrast(fit, {"fm": 1, "x2": 1})
        V = fit["V"]
        self.assertAlmostEqual(c["se"], np.sqrt(V[0, 0] + V[1, 1] + 2 * V[0, 1]), places=12)
        self.assertAlmostEqual(c["rr"], np.exp(fit["b"].sum()), places=12)


class TestPoliceWeather(unittest.TestCase):
    def test_counts_split_into_clear_and_other_add_up_per_night(self):
        import run
        nights = pd.DataFrame({"night": pd.to_datetime(["2020-01-01", "2020-01-02"]), "full_moon": [1, 0],
                               "stratum": [1, 1], "holiday": [0, 0], "pre_holiday": [0, 0], "lunation": ["a", "a"]})
        acc = pd.DataFrame({"night": pd.to_datetime(["2020-01-01"] * 3 + ["2020-01-02"]), "weather": ["1", "2", "3", "1"]})
        t = run.police_weather_counts(nights, acc)
        self.assertEqual(t.groupby("night")["count"].sum().tolist(), [3, 1])
        self.assertEqual(t.loc[(t.other == 0), "count"].tolist(), [1, 1])
        self.assertEqual(t.loc[t.other == 1, "full_moon_x_other"].tolist(), [1, 0])


class TestNegativeBinomial(unittest.TestCase):
    def test_alpha_of_simulated_overdispersed_counts_is_recovered(self):
        rng = np.random.default_rng(7)
        alpha, rows = 0.1, []
        for s in range(40):  # 20 rows per stratum: the per-stratum means bias alpha down by about 1/20 only
            mu0 = rng.uniform(80, 200)
            for _ in range(20):
                fm = int(rng.random() < 0.25)
                mu = mu0 * np.exp(-0.05 * fm)
                rows.append((s, fm, 0, 0, rng.negative_binomial(1 / alpha, 1 / (1 + alpha * mu))))
        d = pd.DataFrame(rows, columns=["stratum", "full_moon", "holiday", "pre_holiday", "count"])
        got = stats.negative_binomial(d, ["full_moon"])
        self.assertTrue(0.07 < got["alpha"] < 0.14, got["alpha"])
        self.assertTrue(got["lo"] < np.exp(-0.05) < got["hi"], got)


if __name__ == "__main__":
    unittest.main()
