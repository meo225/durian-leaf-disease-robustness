import dataclasses

import numpy as np
import pandas as pd
import pytest
import yaml

from src.evaluation import final_eval as F
from src.evaluation import robustness_v2 as R
from src.selector.rules import Clause, Rule, RuleSelector
from tests.selector_helpers import synthetic_table

CLASSES = ["a", "b", "c"]
NAMES = ["x_s1", "x_s2", "x_s3", "y_s1", "y_s2", "y_s3"]


def _labels(images=150):
    return np.arange(images) % 3


def _matrix(labels, accuracy_by_row, seed=0):
    rng = np.random.default_rng(seed)
    return np.stack([np.where(rng.random(len(labels)) < accuracy, labels, (labels + 1) % 3) for accuracy in accuracy_by_row]).astype(np.int64)


def _probabilities(matrix, classes=3, confidence=0.8):
    """Xác suất có argmax đúng bằng dự đoán: lớp dự đoán nhận `confidence`, phần còn lại chia đều."""
    probs = np.full((*matrix.shape, classes), (1.0 - confidence) / (classes - 1), dtype=np.float32)
    np.put_along_axis(probs, matrix[..., None], confidence, axis=-1)
    return probs


# --- cấu hình và cổng ----------------------------------------------------------------------------------------------------------------


def _write_settings(tmp_path, **override):
    settings = yaml.safe_load(open(F.SETTINGS_PATH, encoding="utf-8"))
    settings.update(override)
    path = tmp_path / "final.yaml"
    path.write_text(yaml.safe_dump(settings, allow_unicode=True), encoding="utf-8")
    return path


def _protocol(tmp_path, rows):
    path = tmp_path / f"protocol_{len(list(tmp_path.glob('protocol_*.md')))}.md"
    path.write_text("| Task | Reference |\n|---|---|\n" + "".join(f"| {row} | Swin-Tiny |\n" for row in rows), encoding="utf-8")
    return path


def test_default_settings_load_without_opening_and_cover_both_scopes():
    settings = F.load_settings(require_open=False)
    assert settings["split"] == "test" and settings["task"] == "6.1"
    assert set(settings["unseen_v2"]["primary_roles"]) == {"test"}


def test_protocol_logged_matches_task_rows_only(tmp_path):
    path = _protocol(tmp_path, ["4.2 độ nhạy", "4.5 bản đồ"])
    assert F.protocol_logged("4.2", path) and not F.protocol_logged("6.1", path)
    assert F.protocol_logged("6.1", _protocol(tmp_path, ["6.1 đánh giá cuối"]))
    # "6.10" không được tính là "6.1".
    assert not F.protocol_logged("6.1", _protocol(tmp_path, ["6.10 khác"]))


def test_opening_needs_both_flags_and_a_protocol_row(tmp_path, monkeypatch):
    logged = _protocol(tmp_path, ["6.1 đánh giá cuối"])
    monkeypatch.delenv("FINAL_EVAL", raising=False)
    monkeypatch.delenv("FINAL_FAMILY_EVAL", raising=False)
    with pytest.raises(PermissionError, match="FINAL_EVAL"):
        F.load_settings(protocol_path=logged)
    monkeypatch.setenv("FINAL_EVAL", "1")
    with pytest.raises(PermissionError, match="FINAL_FAMILY_EVAL"):
        F.load_settings(protocol_path=logged)
    monkeypatch.setenv("FINAL_FAMILY_EVAL", "1")
    with pytest.raises(PermissionError, match="nhật ký"):
        F.load_settings(protocol_path=_protocol(tmp_path, ["4.2 độ nhạy"]))
    assert F.load_settings(protocol_path=logged)["task"] == "6.1"


@pytest.mark.parametrize("override", [{"split": "val"}, {"task": "5.11"}])
def test_settings_refuse_wrong_task_or_split(tmp_path, override):
    with pytest.raises(ValueError):
        F.load_settings(_write_settings(tmp_path, **override), require_open=False)


def test_settings_refuse_bad_roles_and_statistics(tmp_path):
    settings = yaml.safe_load(open(F.SETTINGS_PATH, encoding="utf-8"))
    bad_roles = {**settings["unseen_v2"], "primary_roles": ["test"], "roles": ["train", "val"]}
    with pytest.raises(ValueError):
        F.load_settings(_write_settings(tmp_path, unseen_v2=bad_roles), require_open=False)
    bad_stats = {**settings["statistics"], "coverages": [0.0]}
    with pytest.raises(ValueError):
        F.load_settings(_write_settings(tmp_path, statistics=bad_stats), require_open=False)


def test_family_info_reports_roles_and_seen_default():
    conditions = {
        "a_s1": {"family": "a", "group": "plan"},
        "b_s1": {"family": "b", "role": "test", "group": "far"},
        "b_s2": {"family": "b", "role": "test", "group": "far"},
    }
    info = F.family_info(conditions).set_index("family")
    assert info.loc["a", "role"] == F.SEEN_ROLE and info.loc["b", "role"] == "test" and len(info) == 2


# --- chỉ số từ xác suất --------------------------------------------------------------------------------------------------------------


def test_ece_is_zero_when_confidence_matches_accuracy_and_positive_when_overconfident():
    labels = np.array([0, 0, 1, 1])
    # Độ tin cậy 0,5 và đúng một nửa: hiệu chỉnh hoàn hảo.
    calibrated = np.array([[0.5, 0.5], [0.5, 0.5], [0.5, 0.5], [0.5, 0.5]])
    assert F.expected_calibration_error(calibrated, labels, bins=10) == pytest.approx(0.0, abs=1e-9)
    # Độ tin cậy 0,99, đúng một nửa: ECE ≈ 0,49.
    overconfident = np.array([[0.99, 0.01]] * 4)
    assert F.expected_calibration_error(overconfident, labels, bins=10) == pytest.approx(0.49)


def test_risk_coverage_and_aurc_rank_by_confidence():
    labels = np.array([0, 0, 0, 0])
    # Hai ảnh đúng với độ tin cậy cao, hai ảnh sai với độ tin cậy thấp.
    probs = np.array([[0.9, 0.1], [0.8, 0.2], [0.4, 0.6], [0.45, 0.55]])
    curve = F.risk_coverage(probs, labels)
    assert curve["coverage"].tolist() == [0.25, 0.5, 0.75, 1.0]
    assert curve["risk"].tolist() == pytest.approx([0.0, 0.0, 1 / 3, 0.5])
    assert F.aurc(probs, labels) == pytest.approx(np.mean([0.0, 0.0, 1 / 3, 0.5]))
    rows = F.selective_rows(probs, labels, [1.0, 0.5])
    assert rows[1]["kept_accuracy"] == 1.0 and rows[1]["rejected"] == 0.5 and rows[0]["kept_accuracy"] == 0.5


def test_risk_coverage_groups_ties():
    probs = np.array([[0.7, 0.3], [0.7, 0.3], [0.6, 0.4]])
    curve = F.risk_coverage(probs, np.array([0, 1, 0]))
    assert curve["coverage"].tolist() == pytest.approx([2 / 3, 1.0])


def test_pr_auc_is_one_for_perfect_ranking_and_skips_absent_classes():
    labels = np.array([0, 0, 1, 1])
    probs = np.array([[0.9, 0.1, 0.0], [0.8, 0.2, 0.0], [0.2, 0.8, 0.0], [0.1, 0.9, 0.0]])
    assert F.pr_auc_macro(probs, labels, 3) == pytest.approx(1.0)


def test_classification_summary_matches_hand_counts():
    labels = np.array([0, 1, 2, 0, 1, 2])
    preds = np.array([0, 1, 2, 0, 2, 2])
    summary = F.classification_summary(labels, _probabilities(preds), 3)
    assert summary["accuracy"] == pytest.approx(5 / 6)
    assert summary["recall_macro"] == pytest.approx((1 + 0.5 + 1) / 3)
    assert 0 <= summary["ece"] <= 1 and 0 <= summary["aurc"] <= 1


def test_metric_table_has_clean_corrupted_and_role_subsets():
    labels = _labels(60)
    matrix = _matrix(labels, [0.95, 0.6, 0.6, 0.6, 0.8, 0.8, 0.8])
    table = F.metric_table(labels, NAMES, {F.key("reference", "none", 42): _probabilities(matrix)}, 3, 10, {"x": "test", "y": "train"})
    assert set(table["subset"]) == {"clean", "corrupted", "role:test", "role:train"}
    images = table.set_index("subset")["images"]
    assert images["clean"] == 60 and images["corrupted"] == 360 and images["role:test"] == 180


# --- CE và rCE ---------------------------------------------------------------------------------------------------------------------------


def _scores(system, clean, values):
    rows = [{"system": system, "condition": "clean", "family": "clean", "severity": 0, "macro_f1": clean}]
    rows += [{"system": system, "condition": f"{family}_s{level}", "family": family, "severity": level, "macro_f1": value}
             for family, levels in values.items() for level, value in enumerate(levels, start=1)]
    return pd.DataFrame(rows)


def test_corruption_errors_against_the_base_system():
    scores = pd.concat([
        _scores("base", 0.9, {"x": [0.8, 0.7, 0.6], "y": [0.9, 0.9, 0.9]}),
        _scores("better", 0.9, {"x": [0.85, 0.8, 0.75], "y": [0.9, 0.9, 0.9]}),
    ])
    errors = F.corruption_errors(scores, "base").set_index(["system", "family"])
    assert errors.loc[("base", "x"), "ce"] == pytest.approx(1.0)
    assert errors.loc[("better", "x"), "ce"] == pytest.approx((0.15 + 0.2 + 0.25) / (0.2 + 0.3 + 0.4))
    assert errors.loc[("better", "x"), "rce"] == pytest.approx((0.05 + 0.1 + 0.15) / (0.1 + 0.2 + 0.3))
    # Nền không sụt ở họ y nên rCE không xác định.
    assert np.isnan(errors.loc[("better", "y"), "rce"])
    assert errors.loc[("better", "mean"), "ce"] == pytest.approx(errors.loc[[("better", "x"), ("better", "y")], "ce"].mean())
    with pytest.raises(ValueError):
        F.corruption_errors(scores, "missing")


# --- bảng của bộ chọn và lưu phiên ---------------------------------------------------------------------------------------------------------


def _selector_for_blur():
    return RuleSelector([Rule("blur", (Clause("sharpness", "<=", 0.3),), "unsharp_strong")], default="keep")


def _table_with_probabilities():
    table = synthetic_table()
    return dataclasses.replace(table, probabilities=_probabilities(table.predictions.astype(np.int64), classes=5))


def test_selector_probabilities_follow_the_chosen_action():
    table = _table_with_probabilities()
    probs = F.selector_probabilities(table, _selector_for_blur())
    predictions = R.system_predictions(table, _selector_for_blur())["selector"]
    assert np.array_equal(probs.argmax(axis=2), predictions)


def test_reference_outputs_have_predictions_for_oracles_and_probabilities_only_for_deployable_systems():
    table = _table_with_probabilities()
    predictions, probabilities = F.reference_outputs(table, _selector_for_blur())
    systems = {F.parse_key(name)[1] for name in predictions}
    assert set(R.SYSTEMS) <= systems and {f"action:{a}" for a in table.actions if a != "keep"} <= systems
    assert not any(F.parse_key(name)[1].startswith("oracle") for name in probabilities)
    with pytest.raises(ValueError):
        F.selector_probabilities(synthetic_table(), _selector_for_blur())


def test_save_and_load_stage_round_trip(tmp_path):
    labels = _labels(30)
    matrix = _matrix(labels, [0.9] * 7)
    path = tmp_path / "final_eval_seen.npz"
    F.save_stage(path, "seen", labels, NAMES, {F.key("reference", "none", 42): matrix}, {F.key("reference", "none", 42): _probabilities(matrix)}, {"commit": "abc"})
    stage = F.load_stage(path)
    assert stage["scope"] == "seen" and stage["names"] == NAMES and stage["meta"]["commit"] == "abc"
    assert np.array_equal(stage["predictions"][F.key("reference", "none", 42)], matrix)
    assert F.find_stage("seen", [tmp_path / "missing", tmp_path]) == path
    assert F.find_stage("unseen_v2", [tmp_path]) is None
    with pytest.raises(ValueError):
        F.save_stage(path, "seen", labels, NAMES[:3], {F.key("reference", "none", 42): matrix}, {})


def _stage():
    labels = _labels()
    none = _matrix(labels, [0.97, 0.5, 0.5, 0.5, 0.7, 0.7, 0.7], 1)
    better = none.copy()
    better[1:4] = _matrix(labels, [0.9, 0.9, 0.9], 11)
    predictions = {F.key("reference", system, 42): better if system != "none" else none for system in R.SYSTEMS}
    predictions[F.key("reference", "action:unsharp_strong", 42)] = none
    accuracies = {"baseline": [0.97, 0.5, 0.5, 0.5, 0.7, 0.7, 0.7], "degradation": [0.97, 0.9, 0.9, 0.9, 0.9, 0.9, 0.9],
                  "trivialaugment": [0.97, 0.7, 0.7, 0.7, 0.8, 0.8, 0.8]}
    for arm, accuracy in accuracies.items():
        for seed in (42, 43, 44):
            predictions[F.key("retrained", arm, seed)] = _matrix(labels, accuracy, seed + len(arm))
    for arm in R.SINGLE_SEED_ARMS:
        predictions[F.key("retrained", arm, 42)] = _matrix(labels, accuracies["baseline"], 70 + len(arm))
    for seed in (42, 43, 44):
        predictions[F.key("retrained_selector", "degradation:none", seed)] = predictions[F.key("retrained", "degradation", seed)]
        predictions[F.key("retrained_selector", "degradation:selector", seed)] = predictions[F.key("retrained", "degradation", seed)]
    probabilities = {name: _probabilities(matrix) for name, matrix in predictions.items() if "oracle" not in name}
    return {"labels": labels, "names": NAMES, "predictions": predictions, "probabilities": probabilities}


SETTINGS = {"statistics": {"bootstrap_resamples": 100, "bootstrap_seed": 1, "k": 2.5, "min_reference_drop": 0.05, "small_class": "c",
                           "ece_bins": 10, "coverages": [1.0, 0.8]}}


def test_build_scope_tables_adds_final_eval_tables_to_the_5_11_tables():
    tables = F.build_scope_tables(_stage(), CLASSES, SETTINGS, {"x": "test", "y": "train"})
    for name in ("condition_scores", "systems_vs_none", "retrained_comparison", "fixed_actions_vs_none", "retrained_selector_vs_retrained",
                 "corruption_errors", "metrics", "risk_coverage", "role_summary"):
        assert name in tables, name
    gain = tables["systems_vs_none"].query("system == 'selector'").set_index("family")
    assert gain.loc["x", "kết luận"] != gain.loc["y", "kết luận"]
    assert set(tables["systems_vs_none"]["role"]) >= {"test", "train"}
    same = tables["retrained_selector_vs_retrained"]
    assert same["delta"].abs().max() == pytest.approx(0.0) and set(same["seeds"]) == {3}
    errors = tables["corruption_errors"].query("family == 'mean'").set_index("system")
    assert errors.loc["reference:none", "ce"] == pytest.approx(1.0)
    assert errors.loc["retrained:degradation", "ce"] < 1.0
    assert set(tables["role_summary"]["role"]) == {"test", "train"}


def test_time_call_and_selector_size():
    calls = []
    timing = F.time_call(lambda: calls.append(1), repeats=5, warmup=2)
    assert len(calls) == 7 and timing["repeats"] == 5 and timing["median_ms"] >= 0
    with pytest.raises(ValueError):
        F.time_call(lambda: None, repeats=0)
    assert F.selector_size(_selector_for_blur()) == {"rules": 1, "thresholds": 1, "features": 1}
