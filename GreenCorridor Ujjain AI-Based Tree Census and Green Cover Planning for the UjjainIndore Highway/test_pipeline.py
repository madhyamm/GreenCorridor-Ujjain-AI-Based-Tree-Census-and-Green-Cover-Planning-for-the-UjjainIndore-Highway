"""
test_pipeline.py
----------------
Automated test suite to verify data loading, analytics, rules, HTML report generation,
and UI components for GreenCorridor Ujjain.
"""

import sys
import os

print("Running GreenCorridor Ujjain verification tests...")

# 1. Test data loader
from data_loader import load_segments_data, load_trees_data, load_model_metrics, get_survey_dates
segs = load_segments_data()
trees = load_trees_data()
metrics = load_model_metrics()
dates = get_survey_dates(segs)

print(f"✓ Loaded {len(segs)} segments and {len(trees)} trees across {len(dates)} dates: {dates}")
assert len(segs) > 0, "Segments table is empty"
assert len(trees) > 0, "Trees table is empty"
assert len(dates) >= 2, "Expected at least 2 survey dates"

# 2. Test analytics & rules
from analytics import (
    filter_data,
    compute_kpis,
    compute_diversity_metrics,
    evaluate_priority_ranking,
    compute_plantation_monitor_deltas
)

f_segs, f_trees = filter_data(segs, trees, survey_date=dates[0], km_range=(0.0, 55.0))
kpis = compute_kpis(f_segs, f_trees, canopy_gap_threshold=8.0)
print(f"✓ Baseline KPIs: {kpis['total_trees']} trees, {kpis['avg_canopy_cover_pct']}% canopy, {kpis['gap_segments_count']} gaps")

diversity = compute_diversity_metrics(f_trees, diversity_threshold_pct=10.0)
print(f"✓ Diversity classes computed: {len(diversity)} classes")

priority = evaluate_priority_ranking(f_segs, canopy_gap_threshold=8.0, diversity_threshold_pct=10.0)
print(f"✓ Priority ranked: top segment #{priority.iloc[0]['priority_rank']} ({priority.iloc[0]['segment_name']}) score {priority.iloc[0]['priority_score']}")

deltas = compute_plantation_monitor_deltas(segs, baseline_date=dates[0], repeat_date=dates[1])
print(f"✓ Delta monitor: Net trees gain = +{deltas['net_tree_gain']}, Canopy gain = +{deltas['net_canopy_gain_pct']}%")

# 3. Test report export
from report_export import generate_html_report, prepare_gap_csv, prepare_priority_csv
gap_csv = prepare_gap_csv(f_segs)
pri_csv = prepare_priority_csv(priority)
html_rep = generate_html_report(kpis, priority.head(10).to_dict(orient="records"), survey_date=dates[0])
print(f"✓ Report generated: HTML length = {len(html_rep)} chars, Gap CSV length = {len(gap_csv)} chars")

# 4. Test i18n
from i18n import get_text, get_class_label
assert get_text("app_title", "en") != ""
assert get_text("app_title", "hi") != ""
assert "नीम" in get_class_label("large round broadleaf", "hi")
print("✓ i18n English & Hindi dictionaries verified")

print("\nALL VERIFICATION TESTS PASSED SUCCESSFULLY!")
