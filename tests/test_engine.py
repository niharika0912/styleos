"""
Lightweight engine tests. Run with:  python -m pytest -q
No external fixtures required — exercises the full pipeline on the sample catalog.
"""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from styleos.engine.catalog import CatalogError, load_catalog
from styleos.engine.classify import classify_aesthetic, classify_occasion
from styleos.engine.outfit import generate_all, outfits_to_dataframe
from styleos.engine.recommend import recommend_for_product
from styleos.engine.scoring import WEIGHTS
from styleos.engine.trends import build_trend_report

SAMPLE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "sample_catalog.csv")


@pytest.fixture(scope="module")
def catalog():
    return load_catalog(SAMPLE, source_name="test")


def test_weights_sum_to_one():
    assert abs(sum(WEIGHTS.values()) - 1.0) < 1e-9


def test_catalog_loads(catalog):
    assert len(catalog) == 60
    assert len(catalog.brands) >= 3
    assert set(catalog.df.columns) >= {"product_id", "category", "keyword_set"}


def test_bad_catalog_raises(tmp_path):
    bad = tmp_path / "bad.csv"
    bad.write_text("foo,bar\n1,2\n")
    with pytest.raises(CatalogError):
        load_catalog(str(bad), source_name="bad")


def test_outfits_generate_and_score(catalog):
    outfits = generate_all(catalog)
    assert len(outfits) >= 9  # all three layers represented
    layers = {o.layer for o in outfits}
    assert layers == {"Within-Brand", "Cross-Brand", "Hero-Piece"}
    for o in outfits:
        assert 0 <= o.score.total <= 100
        assert o.aesthetic
        assert o.occasion
        assert o.notes.summary
        assert len(o.products) >= 2


def test_outfit_dataframe_schema(catalog):
    df = outfits_to_dataframe(generate_all(catalog))
    assert {"outfit_id", "aesthetic", "occasion", "quality_score", "styling_notes"} <= set(df.columns)


def test_classification_is_deterministic(catalog):
    silk_dress = [catalog.get("P017")]
    aes, conf = classify_aesthetic(silk_dress)
    occ, _ = classify_occasion(silk_dress)
    assert aes in {"Sexy Elegant", "Glam"}
    assert 0.0 <= conf <= 1.0
    assert occ


def test_recommendations_have_reasons(catalog):
    bundle = recommend_for_product(catalog, "P017")
    assert bundle["footwear"]
    for r in bundle["footwear"]:
        assert r.reason
        assert 0 <= r.score <= 1


def test_trend_report(catalog):
    report = build_trend_report(generate_all(catalog))
    assert report.total_outfits > 0
    assert 0 <= report.average_score <= 100
    assert report.aesthetics
    assert report.insights


def test_external_catalog_generates(tmp_path):
    """Regression: an external (non-sample) catalog must generate outfits too."""
    ext = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "styleos_external_catalog_200_products.csv",
    )
    if not os.path.exists(ext):
        pytest.skip("external catalog not present")
    cat = load_catalog(ext, source_name="external")
    outfits = generate_all(cat)
    assert len(outfits) >= 9
    assert {o.layer for o in outfits} == {"Within-Brand", "Cross-Brand", "Hero-Piece"}


def test_empty_outfits_dataframe_has_schema():
    """Regression: review table must not crash on an empty outfit list."""
    df = outfits_to_dataframe([])
    assert len(df) == 0
    assert {"outfit_id", "aesthetic", "quality_score"} <= set(df.columns)
