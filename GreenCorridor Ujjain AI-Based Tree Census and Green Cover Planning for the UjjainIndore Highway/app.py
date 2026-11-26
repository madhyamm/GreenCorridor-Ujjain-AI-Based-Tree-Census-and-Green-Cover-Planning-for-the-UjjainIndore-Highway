"""
app.py
------
GreenCorridor Ujjain: AI-Based Tree Census & Green Cover Planning Dashboard
Built for the Simhastha 2028 Plantation Mission along the Ujjain-Indore Highway (~55 km).

Run with:
    streamlit run app.py
"""

import streamlit as st
import pandas as pd
from streamlit_folium import st_folium

# Internal modular imports
from i18n import get_text, get_class_label
from data_loader import load_segments_data, load_trees_data, load_model_metrics, get_survey_dates
from analytics import (
    filter_data,
    compute_kpis,
    compute_diversity_metrics,
    evaluate_priority_ranking,
    compute_plantation_monitor_deltas,
    SIMHASTHA_REGIONAL_TARGET,
    CORRIDOR_TOTAL_KM
)
from report_export import generate_html_report, prepare_gap_csv, prepare_priority_csv
from ui_components import (
    inject_custom_css,
    render_header,
    render_disclaimer_banner,
    render_model_quality_drawer,
    render_kpi_cards,
    create_corridor_folium_map,
    create_canopy_profile_chart,
    create_species_donut_chart,
    create_species_bar_chart,
    create_monitor_progress_charts,
    CLASS_COLORS
)

# Page Configuration
st.set_page_config(
    page_title="GreenCorridor Ujjain | Simhastha 2028 Tree Census",
    page_icon="🌲",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Inject government palette styling
inject_custom_css()

# -------------------------------------------------------------
# SIDEBAR CONTROLS & FILTERS
# -------------------------------------------------------------
with st.sidebar:
    st.image("https://upload.wikimedia.org/wikipedia/commons/thumb/e/e4/Seal_of_Madhya_Pradesh.svg/200px-Seal_of_Madhya_Pradesh.svg.png", width=70)
    st.markdown("### **GreenCorridor Ujjain**")
    st.caption("MP Forest Dept & MPRDC • Simhastha 2028")
    
    # 1. Language Toggle
    lang_choice = st.radio(
        "🌐 Language / भाषा",
        options=["English", "हिन्दी"],
        index=0,
        horizontal=True,
        key="sidebar_language_toggle"
    )
    lang = "en" if lang_choice == "English" else "hi"
    
    st.divider()
    st.markdown(f"#### **{get_text('sidebar_filters', lang)}**")
    
    # Load raw data
    try:
        segments_gdf = load_segments_data()
        trees_gdf = load_trees_data()
        model_metrics = load_model_metrics()
        available_dates = get_survey_dates(segments_gdf)
    except Exception as e:
        st.error(f"Error loading datasets: {e}")
        st.stop()
        
    # 2. Survey Date Filter
    selected_date = st.selectbox(
        get_text("survey_date", lang),
        options=available_dates,
        index=0,
        help=get_text("select_date_help", lang),
        key="sidebar_survey_date_select"
    )
    
    # 3. Corridor Kilometer Stretch Filter
    km_range = st.slider(
        get_text("segment_range", lang),
        min_value=0.0,
        max_value=CORRIDOR_TOTAL_KM,
        value=(0.0, CORRIDOR_TOTAL_KM),
        step=5.0,
        format="%.1f km",
        key="sidebar_km_range_slider"
    )
    
    # 4. Tree Morphotype Class Filter
    available_classes = sorted(trees_gdf["class"].unique().tolist())
    class_labels_display = {c: get_class_label(c, lang) for c in available_classes}
    
    selected_classes = st.multiselect(
        get_text("filter_classes", lang),
        options=available_classes,
        default=available_classes,
        format_func=lambda x: class_labels_display.get(x, x),
        key="sidebar_tree_classes_multiselect"
    )
    
    st.divider()
    st.markdown(f"#### **⚙️ Policy & Threshold Rules**")
    
    # 5. Canopy Gap Threshold Slider
    canopy_gap_threshold = st.slider(
        get_text("gap_threshold", lang),
        min_value=3.0,
        max_value=15.0,
        value=8.0,
        step=0.5,
        help=get_text("gap_threshold_help", lang),
        key="sidebar_canopy_gap_threshold_slider"
    )
    
    # 6. Diversity Guideline Threshold Slider (Default 10% species/class rule)
    diversity_threshold = st.slider(
        get_text("diversity_threshold", lang),
        min_value=5.0,
        max_value=30.0,
        value=10.0,
        step=1.0,
        help=get_text("diversity_threshold_help", lang),
        key="sidebar_diversity_threshold_slider"
    )

# -------------------------------------------------------------
# DATA FILTERING & KPI PREPARATION
# -------------------------------------------------------------
filtered_segments, filtered_trees = filter_data(
    segments_gdf,
    trees_gdf,
    survey_date=selected_date,
    km_range=km_range,
    selected_classes=selected_classes,
    canopy_gap_threshold=canopy_gap_threshold
)

kpi_dict = compute_kpis(filtered_segments, filtered_trees, canopy_gap_threshold=canopy_gap_threshold)
diversity_df = compute_diversity_metrics(filtered_trees, diversity_threshold_pct=diversity_threshold)
priority_df = evaluate_priority_ranking(
    filtered_segments,
    canopy_gap_threshold=canopy_gap_threshold,
    diversity_threshold_pct=diversity_threshold
)

# -------------------------------------------------------------
# MAIN APP HEADER & DISCLOSURES
# -------------------------------------------------------------
render_header(lang)
render_disclaimer_banner(lang)
render_model_quality_drawer(model_metrics, lang)

# -------------------------------------------------------------
# NAVIGATION TABS
# -------------------------------------------------------------
tab_overview, tab_map, tab_analytics, tab_diversity, tab_priority, tab_monitor, tab_export = st.tabs([
    f"📊 {get_text('nav_overview', lang)}",
    f"🗺️ {get_text('nav_map', lang)}",
    f"📈 {get_text('nav_analytics', lang)}",
    f"🌿 {get_text('nav_species', lang)}",
    f"🎯 {get_text('nav_priority', lang)}",
    f"🔄 {get_text('nav_monitor', lang)}",
    f"📥 {get_text('nav_export', lang)}"
])

# =============================================================
# 1. OVERVIEW TAB
# =============================================================
with tab_overview:
    if filtered_segments.empty:
        st.warning(get_text("no_data", lang))
    else:
        render_kpi_cards(kpi_dict, selected_date, canopy_gap_threshold, lang)
        
        st.write("")
        c_left, c_right = st.columns([3, 2])
        
        with c_left:
            st.markdown(f"#### 🛣️ {get_text('chart_canopy_profile', lang)}")
            st.caption("Segments with red bars fall below the critical canopy threshold and require urgent plantation.")
            fig_profile = create_canopy_profile_chart(filtered_segments, canopy_gap_threshold, lang)
            st.plotly_chart(fig_profile, use_container_width=True, key="overview_canopy_profile_chart")
            
        with c_right:
            st.markdown(f"#### 🌳 {get_text('species_title', lang)}")
            st.caption("Breakdown of overhead visual morphotypes detected along this stretch.")
            fig_donut = create_species_donut_chart(diversity_df, lang)
            st.plotly_chart(fig_donut, use_container_width=True, key="overview_species_donut_chart")
            
        st.write("")
        st.markdown(f"#### 🚨 Critical Action Summary")
        col_s1, col_s2, col_s3 = st.columns(3)
        with col_s1:
            st.info(
                f"**Critical Shade Gaps:** **{kpi_dict['gap_segments_count']} segments** "
                f"({kpi_dict['gap_segments_count']*0.5:.1f} km) have less than {canopy_gap_threshold}% canopy cover. "
                f"These bare stretches pose extreme heat stress risk during peak summer Simhastha."
            )
        with col_s2:
            over_rep_list = diversity_df[diversity_df["is_over_represented"]]["class"].tolist()
            if over_rep_list:
                classes_str = ", ".join([get_class_label(c, lang) for c in over_rep_list])
                st.warning(
                    f"**Diversity Imbalance:** **{classes_str}** exceeds {diversity_threshold}% of total corridor canopy. "
                    f"Avoid planting additional specimens of this type."
                )
            else:
                st.success(f"**Diversity Balanced:** No single morphotype exceeds the {diversity_threshold}% threshold.")
        with col_s3:
            top_urgent = priority_df.iloc[0] if not priority_df.empty else None
            if top_urgent is not None:
                st.error(
                    f"**#1 Priority Stretch:** **{top_urgent['segment_name']}** "
                    f"(Score: {top_urgent['priority_score']}/100, Canopy: {top_urgent['canopy_cover_pct']:.1f}%). "
                    f"Recommended: {top_urgent['suggested_species_mix']}."
                )

# =============================================================
# 2. MAP TAB
# =============================================================
with tab_map:
    st.markdown(f"### 🗺️ {get_text('map_title', lang)}")
    st.caption(get_text("map_instructions", lang))
    
    # Layer toggle controls above map
    col_l1, col_l2, col_l3, col_l4 = st.columns([1, 1, 1, 2])
    with col_l1:
        show_segs = st.checkbox(get_text("layer_segments", lang), value=True, key="chk_layer_segments")
    with col_l2:
        show_gaps = st.checkbox(get_text("layer_gaps", lang), value=True, key="chk_layer_gaps")
    with col_l3:
        show_trees = st.checkbox(get_text("layer_trees", lang), value=True, key="chk_layer_trees")
    with col_l4:
        st.markdown(
            f"<div style='text-align: right; font-size: 12px; margin-top: 6px;'>"
            f"<span style='color: #ef4444;'>■ Bare/Gap (&lt;{canopy_gap_threshold}%)</span> | "
            f"<span style='color: #f59e0b;'>■ Medium (8-15%)</span> | "
            f"<span style='color: #10b981;'>■ Dense (&gt;15%)</span>"
            f"</div>",
            unsafe_allow_html=True
        )
        
    if filtered_segments.empty:
        st.warning(get_text("no_data", lang))
    else:
        corridor_map = create_corridor_folium_map(
            filtered_segments,
            filtered_trees,
            show_trees=show_trees,
            show_segments=show_segs,
            show_gaps=show_gaps,
            canopy_gap_threshold=canopy_gap_threshold,
            lang=lang
        )
        st_folium(corridor_map, width="100%", height=560, returned_objects=[], key="corridor_main_map")

# =============================================================
# 3. SEGMENT ANALYTICS TAB
# =============================================================
with tab_analytics:
    st.markdown(f"### 📈 {get_text('analytics_title', lang)}")
    st.caption(get_text("analytics_subtitle", lang))
    
    if filtered_segments.empty:
        st.warning(get_text("no_data", lang))
    else:
        # Full width canopy profile chart
        fig_profile_full = create_canopy_profile_chart(filtered_segments, canopy_gap_threshold, lang)
        st.plotly_chart(fig_profile_full, use_container_width=True, key="analytics_canopy_profile_full")
        
        st.write("")
        st.markdown(f"#### 📋 {get_text('table_segments_title', lang)}")
        
        # Format table for clean government inspection
        display_cols = [
            "segment_name", "start_km", "end_km", "canopy_cover_pct", "tree_count",
            "avg_crown_size_m2", "dominant_class", "dominant_class_share_pct",
            "gap_flag", "priority_score", "approx_carbon_tco2"
        ]
        
        seg_table = filtered_segments[display_cols].copy()
        seg_table.columns = [
            "Segment Stretch", "Start Km", "End Km", "Canopy Cover (%)", "Tree Count",
            "Avg Crown (m²)", "Dominant Class", "Dom. Share (%)",
            "Gap Flag", "Priority Score", "Est. Carbon (tCO₂e)"
        ]
        
        st.dataframe(
            seg_table.sort_values(by="Start Km"),
            use_container_width=True,
            hide_index=True,
            key="table_segment_analytics"
        )

# =============================================================
# 4. SPECIES-CLASS MIX TAB
# =============================================================
with tab_diversity:
    st.markdown(f"### 🌿 {get_text('species_title', lang)}")
    st.caption(get_text("species_subtitle", lang))
    
    # Explanatory card on 10-20-30 diversity rule
    st.markdown(f"""
    <div class="rule-callout">
        <strong>📖 Urban Forestry Diversity Guideline (Santamour's 10-20-30 Rule):</strong>
        <div style="font-size: 12px; margin-top: 4px;">
            A resilient highway corridor green cover should consist of no more than <strong>10%</strong> of any single species/morphotype,
            <strong>20%</strong> of any single genus, and <strong>30%</strong> of any single family. Classes exceeding the adjustable sidebar
            limit (currently set at <strong>{diversity_threshold}%</strong>) are flagged as over-represented.
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    c_d1, c_d2 = st.columns(2)
    with c_d1:
        fig_donut_div = create_species_donut_chart(diversity_df, lang)
        st.plotly_chart(fig_donut_div, use_container_width=True, key="diversity_species_donut")
        
    with c_d2:
        fig_bar_div = create_species_bar_chart(diversity_df, diversity_threshold, lang)
        st.plotly_chart(fig_bar_div, use_container_width=True, key="diversity_species_bar")
        
    st.write("")
    st.markdown("#### 🔍 Diversity Rule Evaluation Table")
    
    table_div = diversity_df.copy()
    table_div["Morphotype Class"] = [get_class_label(c, lang) for c in table_div["class"]]
    table_div["Detected Crowns"] = table_div["count"]
    table_div["Canopy Share (%)"] = table_div["share_pct"]
    table_div["Status"] = table_div["is_over_represented"].apply(
        lambda x: "⚠️ Over-represented (Restricted)" if x else "✅ Within Guideline"
    )
    
    st.dataframe(
        table_div[["Morphotype Class", "Detected Crowns", "Canopy Share (%)", "Status"]],
        use_container_width=True,
        hide_index=True,
        key="table_diversity_rules"
    )

# =============================================================
# 5. PLANTING PRIORITY TAB
# =============================================================
with tab_priority:
    st.markdown(f"### 🎯 {get_text('priority_title', lang)}")
    st.caption(get_text("priority_subtitle", lang))
    
    # Visible rule explanation box
    st.markdown(f"""
    <div class="rule-callout">
        <strong>📐 {get_text('transparent_rule_box_title', lang)}</strong>
        <div style="margin-top: 4px; font-size: 12px;">
            {get_text('transparent_rule_box_content', lang)}
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    if priority_df.empty:
        st.warning(get_text("no_data", lang))
    else:
        # Display prioritized table with full prescription details
        display_pri = priority_df[[
            "priority_rank", "segment_name", "priority_score", "canopy_cover_pct",
            "tree_count", "dominant_class", "recommendation", "suggested_species_mix",
            "expert_review_needed", "review_reason"
        ]].copy()
        
        display_pri.columns = [
            get_text("col_rank", lang),
            get_text("col_seg", lang),
            get_text("col_score", lang),
            get_text("col_canopy", lang),
            get_text("col_trees", lang),
            get_text("col_dominant", lang),
            get_text("col_recommendation", lang),
            get_text("col_species_mix", lang),
            get_text("col_expert_review", lang),
            get_text("col_review_reason", lang)
        ]
        
        st.dataframe(
            display_pri,
            use_container_width=True,
            hide_index=True,
            key="table_planting_priority"
        )

# =============================================================
# 6. PLANTATION MONITOR TAB (BEFORE VS AFTER)
# =============================================================
with tab_monitor:
    st.markdown(f"### 🔄 {get_text('monitor_title', lang)}")
    st.caption(get_text("monitor_subtitle", lang))
    
    # Check if multiple dates exist
    if len(available_dates) >= 2:
        c_m1, c_m2 = st.columns(2)
        with c_m1:
            base_date = st.selectbox(get_text("select_baseline", lang), options=available_dates, index=0, key="select_monitor_baseline_date")
        with c_m2:
            repeat_options = [d for d in available_dates if d != base_date] or available_dates
            repeat_date = st.selectbox(get_text("select_repeat", lang), options=repeat_options, index=0, key="select_monitor_repeat_date")
            
        delta_dict = compute_plantation_monitor_deltas(
            segments_gdf,
            baseline_date=base_date,
            repeat_date=repeat_date,
            canopy_gap_threshold=canopy_gap_threshold
        )
        
        if delta_dict:
            # Monitor KPIs
            m1, m2, m3, m4, m5 = st.columns(5)
            with m1:
                st.metric(
                    get_text("delta_trees", lang),
                    f"+{delta_dict['net_tree_gain']:,}",
                    f"{delta_dict['total_base_trees']:,} → {delta_dict['total_repeat_trees']:,}"
                )
            with m2:
                st.metric(
                    get_text("delta_canopy", lang),
                    f"+{delta_dict['net_canopy_gain_pct']:.2f}%",
                    f"{delta_dict['avg_base_canopy']:.1f}% → {delta_dict['avg_repeat_canopy']:.1f}%"
                )
            with m3:
                st.metric(
                    get_text("survival_rate", lang),
                    f"{delta_dict['estimated_survival_rate']:.1f}%",
                    "Simhastha saplings"
                )
            with m4:
                st.metric(
                    get_text("gaps_resolved", lang),
                    f"{delta_dict['remediated_gap_count']} segments",
                    f"{delta_dict['remediated_gap_count']*0.5:.1f} km greened"
                )
            with m5:
                st.metric(
                    get_text("gaps_remaining", lang),
                    f"{delta_dict['still_bare_count']} segments",
                    "Awaiting plantation",
                    delta_color="inverse"
                )
                
            st.write("")
            fig_c, fig_t = create_monitor_progress_charts(delta_dict, lang)
            if fig_c and fig_t:
                c_ch1, c_ch2 = st.columns(2)
                with c_ch1:
                    st.plotly_chart(fig_c, use_container_width=True, key="monitor_canopy_trend")
                with c_ch2:
                    st.plotly_chart(fig_t, use_container_width=True, key="monitor_tree_additions")
                    
            st.write("")
            st.markdown("#### 📋 Segment-by-Segment Audit Comparison")
            comp_table = delta_dict["comparison_df"][[
                "segment_name_base", "start_km_base", "tree_count_base", "tree_count_repeat",
                "delta_tree_count", "canopy_cover_pct_base", "canopy_cover_pct_repeat",
                "delta_canopy_pct"
            ]].copy()
            comp_table.columns = [
                "Segment Stretch", "Start Km", "Baseline Trees", "Repeat Trees",
                "Net Trees (Δ)", "Baseline Canopy %", "Repeat Canopy %", "Canopy Gain % (Δ)"
            ]
            st.dataframe(comp_table, use_container_width=True, hide_index=True, key="table_monitor_comparison")
    else:
        st.info("Plantation monitoring requires at least two drone survey flights in the database.")

# =============================================================
# 7. EXPORT & REPORTS TAB
# =============================================================
with tab_export:
    st.markdown(f"### 📥 {get_text('export_title', lang)}")
    st.caption(get_text("export_subtitle", lang))
    
    col_e1, col_e2, col_e3 = st.columns(3)
    
    with col_e1:
        st.markdown("#### ⚠️ Critical Gap Audit List")
        st.caption(f"All highway segments with canopy &lt; {canopy_gap_threshold}%.")
        gap_csv_data = prepare_gap_csv(filtered_segments, canopy_threshold=canopy_gap_threshold)
        st.download_button(
            label=f"📄 {get_text('export_gap_csv', lang)}",
            data=gap_csv_data,
            file_name=f"greencorridor_gaps_{selected_date}.csv",
            mime="text/csv",
            use_container_width=True,
            key="btn_download_gap_csv"
        )
        
    with col_e2:
        st.markdown("#### 🎯 Ranked Priority Schedule")
        st.caption("Ordered schedule for field planting crews & sapling supply.")
        priority_csv_data = prepare_priority_csv(priority_df)
        st.download_button(
            label=f"📊 {get_text('export_priority_csv', lang)}",
            data=priority_csv_data,
            file_name=f"greencorridor_priority_{selected_date}.csv",
            mime="text/csv",
            use_container_width=True,
            key="btn_download_priority_csv"
        )
        
    with col_e3:
        st.markdown("#### 🌲 Detected Tree Census")
        st.caption("Detailed coordinates, crown area, and confidence of detections.")
        trees_csv_data = filtered_trees.drop(columns=["geometry"], errors="ignore").to_csv(index=False)
        st.download_button(
            label=f"🌳 {get_text('export_trees_csv', lang)}",
            data=trees_csv_data,
            file_name=f"greencorridor_trees_{selected_date}.csv",
            mime="text/csv",
            use_container_width=True,
            key="btn_download_trees_csv"
        )
        
    st.divider()
    st.markdown("#### 📜 Official Simhastha 2028 Executive Summary Report")
    st.caption("Generate a pre-formatted, government-styled executive document ready for direct browser printing or saving as PDF.")
    
    top_10_list = priority_df.head(10).to_dict(orient="records")
    html_report_code = generate_html_report(
        kpis=kpi_dict,
        top_segments=top_10_list,
        survey_date=selected_date,
        canopy_threshold=canopy_gap_threshold
    )
    
    c_rep1, c_rep2 = st.columns([1, 1])
    with c_rep1:
        st.download_button(
            label=f"🖨️ {get_text('btn_generate_report', lang)}",
            data=html_report_code,
            file_name=f"GreenCorridor_Ujjain_Executive_Report_{selected_date}.html",
            mime="text/html",
            use_container_width=True,
            key="btn_download_html_executive_report"
        )
    with c_rep2:
        st.caption("Tip: Download and open the file in Chrome/Edge, then press `Ctrl+P` → 'Save as PDF' to generate the official hardcopy.")
        
    with st.expander("👁️ Preview Executive Report Document", expanded=False):
        st.components.v1.html(html_report_code, height=650, scrolling=True)

# -------------------------------------------------------------
# FOOTER
# -------------------------------------------------------------
st.markdown("---")
f1, f2, f3 = st.columns([2, 1, 1])
with f1:
    st.caption("🌿 **GreenCorridor Ujjain** • MP Forest Department & Madhya Pradesh Road Development Corporation (MPRDC)")
with f2:
    st.caption("Built for Simhastha 2028 Green Mission")
with f3:
    st.caption("AI-Powered by DeepForest & ResNet")
