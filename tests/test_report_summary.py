"""Test bảng tổng hợp cho báo cáo: số phải khớp với README của P6.1 và 6.2b, và file đã commit phải là bản mới nhất."""

import pandas as pd
import pytest

from src.evaluation import report_summary as rs


@pytest.fixture(scope="module")
def systems():
    return rs.system_table().set_index(["group", "system"])


@pytest.mark.parametrize("key, clean, seen, unseen", [
    (("reference", "none"), 0.9622, 0.8690, 0.8505),
    (("reference", "selector"), 0.9622, 0.8858, 0.8614),
    (("reference", "oracle_family"), 0.9622, 0.8886, 0.8698),
    (("retrained", "baseline"), 0.9835, 0.8981, 0.8969),
    (("retrained", "degradation"), 0.9876, 0.9678, 0.9210),
    (("retrained", "trivialaugment"), 0.9844, 0.9427, 0.9268),
])
def test_systems_match_final_eval_readme(systems, key, clean, seen, unseen):
    row = systems.loc[key]
    assert [row["clean_f1"], row["seen_f1"], row["unseen_f1"]] == pytest.approx([clean, seen, unseen], abs=6e-5)


def test_comparisons_match_registered_rule():
    table = rs.comparison_table().set_index(["so sánh", "bộ dữ liệu"])
    assert table.loc[("TrivialAugment − baseline, 4 họ chưa thấy", "DurianLDD"), "số lần SD"] == pytest.approx(3.40, abs=0.01)
    unseen = table.loc[("Suy giảm − baseline, 4 họ chưa thấy", "DurianLDD")]
    assert unseen["số lần SD"] == pytest.approx(2.33, abs=0.01)
    assert unseen["kết luận"] == "chưa kết luận"
    assert table.loc[("Bộ chọn − không xử lý, 42 điều kiện", "Mendeley"), "delta"] == pytest.approx(0.0196, abs=6e-5)


def test_replication_frame_has_both_datasets():
    frame = rs.replication_frame()
    assert frame.groupby("name")["dataset"].nunique().eq(2).all()
    assert ((frame["low"] < frame["delta"]) & (frame["delta"] < frame["high"])).all()


@pytest.fixture(scope="module")
def difficulty():
    return rs.difficulty_table()


def test_committed_tables_are_current(difficulty):
    text = rs.build_markdown(rs.system_table(), rs.comparison_table(), difficulty)
    assert (rs.OUTPUT / "tables.md").read_text(encoding="utf-8").replace("\r\n", "\n") == text
    committed = pd.read_csv(rs.OUTPUT / "systems.csv")
    assert committed["seen_f1"].tolist() == pytest.approx(rs.system_table()["seen_f1"].tolist())


def test_difficulty_table_matches_reports(difficulty):
    table = difficulty.set_index(["bộ", "nền", "mức"])
    old = table.loc[("cũ", "tham chiếu", "3")]
    assert [old["14 họ gốc"], old["họ bổ sung"]] == pytest.approx([0.774, 0.809], abs=6e-4)
    reference, baseline = table.loc[("v2", "tham chiếu", "all")], table.loc[("v2", "baseline huấn luyện lại", "all")]
    assert [reference["14 họ gốc"], reference["họ bổ sung"]] == pytest.approx([0.8690, 0.8505], abs=6e-5)
    assert [baseline["14 họ gốc"], baseline["họ bổ sung"]] == pytest.approx([0.8981, 0.8969], abs=6e-5)
    assert reference["high"] < 0
    assert baseline["low"] < 0 < baseline["high"]


def test_number_uses_vietnamese_format():
    assert rs.number(-0.0019, 4) == "−0,0019"
