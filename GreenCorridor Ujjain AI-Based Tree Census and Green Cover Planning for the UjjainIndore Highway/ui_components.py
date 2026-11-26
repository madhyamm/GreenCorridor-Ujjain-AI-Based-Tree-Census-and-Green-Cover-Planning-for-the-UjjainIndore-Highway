"""
ui_components.py
----------------
Reusable UI presentation components, styling, charts, and Folium maps
for the GreenCorridor Ujjain dashboard.
"""

import streamlit as st
import folium
from folium import plugins
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from i18n import get_text, get_class_label

# Class Color Palette
CLASS_COLORS = {
    "large round broadleaf": "#2d6a4f",      # Forest Green
    "palm": "#d97706",                      # Warm Amber
    "tall narrow crown": "#0284c7",         # Sky Blue
    "sparse crown": "#b45309",              # Ochre / Brown
    "median shrub/ornamental": "#9333ea"    # Vivid Purple
}

CUSTOM_CSS = """
<style>
    /* Government Portal Aesthetic */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    .main-header-container {
        background: linear-gradient(135deg, #134e4a 0%, #1e3a5f 100%);
        color: white;
        padding: 20px 24px;
        border-radius: 12px;
        margin-bottom: 20px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }
    .gov-badge {
        display: inline-block;
        background-color: #fef08a;
        color: #713f12;
        font-size: 11px;
        font-weight: 700;
        padding: 3px 10px;
        border-radius: 9999px;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-bottom: 8px;
    }
    .simhastha-pill {
        display: inline-block;
        background-color: #dcfce7;
        color: #166534;
        font-size: 11px;
        font-weight: 600;
        padding: 3px 10px;
        border-radius: 9999px;
        margin-left: 8px;
    }
    .main-header-title {
        font-size: 26px;
        font-weight: 700;
        margin: 0;
        color: #ffffff;
    }
    .main-header-sub {
        font-size: 13px;
        color: #e2e8f0;
        margin-top: 4px;
    }
    
    /* KPI Card styling */
    .kpi-metric-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 10px;
        padding: 16px 18px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
        height: 100%;
        transition: transform 0.15s ease-in-out;
    }
    .kpi-metric-card:hover {
        border-color: #94a3b8;
    }
    .kpi-label {
        font-size: 11px;
        font-weight: 600;
        color: #64748b;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-bottom: 6px;
    }
    .kpi-val {
        font-size: 24px;
        font-weight: 700;
        color: #0f172a;
        line-height: 1.1;
    }
    .kpi-meta {
        font-size: 11px;
        color: #64748b;
        margin-top: 6px;
    }
    
    /* Transparent Rule Callout Box */
    .rule-callout {
        background-color: #f0fdf4;
        border: 1px solid #bbf7d0;
        border-left: 5px solid #22c55e;
        padding: 14px 16px;
        border-radius: 8px;
        margin-bottom: 18px;
        color: #14532d;
    }
    
    /* Transparency & Disclaimers */
    .disclaimer-card {
        background-color: #fffbeb;
        border: 1px solid #fde68a;
        border-left: 4px solid #f59e0b;
        padding: 14px 18px;
        border-radius: 8px;
        margin-bottom: 20px;
        font-size: 12px;
        color: #78350f;
    }
    
    /* Alert badges */
    .tag-gap {
        background-color: #fee2e2;
        color: #991b1b;
        font-weight: 600;
        padding: 2px 8px;
        border-radius: 4px;
        font-size: 11px;
    }
    .tag-review {
        background-color: #fef3c7;
        color: #92400e;
        font-weight: 600;
        padding: 2px 8px;
        border-radius: 4px;
        font-size: 11px;
    }
    .tag-healthy {
        background-color: #dcfce7;
        color: #166534;
        font-weight: 600;
        padding: 2px 8px;
        border-radius: 4px;
        font-size: 11px;
    }
</style>
"""

def inject_custom_css():
    """Inject custom responsive styles."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

def render_header(lang: str = "en"):
    """Render top government title banner with Simhastha 2028 badge."""
    title = get_text("app_title", lang)
    subtitle = get_text("app_subtitle", lang)
    gov_dept = get_text("gov_dept", lang)
    simhastha = get_text("simhastha_badge", lang)
    
    html = f"""
    <div class="main-header-container">
        <div>
            <span class="gov-badge">{gov_dept}</span>
            <span class="simhastha-pill">🌟 {simhastha}</span>
        </div>
        <h1 class="main-header-title">🌲 {title}</h1>
        <div class="main-header-sub">{subtitle}</div>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)

def render_disclaimer_banner(lang: str = "en"):
    """Display scientific and official caveats required by the project mandate."""
    title = get_text("disclaimer_banner_title", lang)
    c1 = get_text("disclaimer_classes", lang)
    c2 = get_text("disclaimer_carbon", lang)
    c3 = get_text("disclaimer_expert", lang)
    
    html = f"""
    <div class="disclaimer-card">
        <strong>⚠️ {title}</strong>
        <div style="margin-top: 6px; line-height: 1.6;">
            <div>• {c1}</div>
            <div>• {c2}</div>
            <div>• {c3}</div>
        </div>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)

def render_model_quality_drawer(metrics: dict, lang: str = "en"):
    """Show honest model evaluation statistics against manual counts."""
    with st.expander(f"🔍 {get_text('model_quality_btn', lang)}", expanded=False):
        q = metrics.get("overall_quality", {})
        meta = metrics.get("metadata", {})
        
        st.markdown(f"**{get_text('mq_subtitle', lang)}**")
        st.caption(f"Platform: {meta.get('survey_platform', 'DJI Matrice 300 RTK')} | Model: {meta.get('model_name', 'DeepForest 1.3.2')}")
        
        c1, c2, c3, c4, c5 = st.columns(5)
        with c1:
            st.metric(get_text("mq_precision", lang), f"{q.get('precision', 0.88)*100:.1f}%")
        with c2:
            st.metric(get_text("mq_recall", lang), f"{q.get('recall', 0.85)*100:.1f}%")
        with c3:
            st.metric(get_text("mq_f1", lang), f"{q.get('f1_score', 0.86)*100:.1f}%")
        with c4:
            st.metric(get_text("mq_count_err", lang), f"±{q.get('mean_count_error_pct', 5.4):.1f}%")
        with c5:
            st.metric(get_text("mq_iou", lang), f"{q.get('crown_area_iou', 0.77):.2f}")
            
        st.info(f"**Transparency Note:** {metrics.get('transparency_note', '')}")

def render_kpi_cards(kpi_dict: dict, survey_date: str, canopy_gap_threshold: float, lang: str = "en"):
    """Render the primary KPI card metrics."""
    c1, c2, c3, c4 = st.columns(4)
    
    with c1:
        st.markdown(f"""
        <div class="kpi-metric-card" style="border-left: 4px solid #2d6a4f;">
            <div class="kpi-label">{get_text('kpi_total_trees', lang)}</div>
            <div class="kpi-val">{kpi_dict['total_trees']:,}</div>
            <div class="kpi-meta">{kpi_dict['total_segments']} segments ({kpi_dict['total_segments']*0.5:.1f} km)</div>
        </div>
        """, unsafe_allow_html=True)
        
    with c2:
        canopy_val = kpi_dict['avg_canopy_cover_pct']
        color = "#16a34a" if canopy_val >= 10.0 else ("#f59e0b" if canopy_val >= 6.0 else "#dc2626")
        st.markdown(f"""
        <div class="kpi-metric-card" style="border-left: 4px solid {color};">
            <div class="kpi-label">{get_text('kpi_canopy_cover', lang)}</div>
            <div class="kpi-val" style="color: {color};">{canopy_val:.1f}%</div>
            <div class="kpi-meta">Corridor avg canopy density</div>
        </div>
        """, unsafe_allow_html=True)
        
    with c3:
        g_count = kpi_dict['gap_segments_count']
        g_pct = kpi_dict['gap_pct']
        st.markdown(f"""
        <div class="kpi-metric-card" style="border-left: 4px solid #dc2626;">
            <div class="kpi-label">{get_text('kpi_gap_segments', lang)}</div>
            <div class="kpi-val" style="color: #dc2626;">{g_count} <span style="font-size: 14px; color: #64748b;">({g_pct}%)</span></div>
            <div class="kpi-meta">Canopy &lt; {canopy_gap_threshold}% threshold</div>
        </div>
        """, unsafe_allow_html=True)
        
    with c4:
        st.markdown(f"""
        <div class="kpi-metric-card" style="border-left: 4px solid #0284c7;">
            <div class="kpi-label">{get_text('kpi_carbon_approx', lang)}</div>
            <div class="kpi-val">{kpi_dict['est_carbon_tco2']:,} <span style="font-size: 13px; font-weight: 500;">tCO₂e</span></div>
            <div class="kpi-meta">Rough allometric estimate</div>
        </div>
        """, unsafe_allow_html=True)
        
    st.write("")
    # Regional Plantation Target Bar
    st.markdown(f"**🎯 {get_text('kpi_simhastha_progress', lang)}**")
    pct_prog = min(kpi_dict['progress_vs_target_pct'], 100.0)
    st.progress(pct_prog / 100.0)
    c_p1, c_p2 = st.columns([3, 1])
    with c_p1:
        st.caption(f"{get_text('target_desc', lang)} (Corridor Contribution: **{kpi_dict['total_trees']:,}** / 15,00,000 = **{pct_prog:.3f}%**)")
    with c_p2:
        st.caption(f"📅 {get_text('survey_date_label', lang)}: **{survey_date}**")

def create_corridor_folium_map(
    segments_gdf: pd.DataFrame,
    trees_gdf: pd.DataFrame,
    show_trees: bool = True,
    show_segments: bool = True,
    show_gaps: bool = True,
    canopy_gap_threshold: float = 8.0,
    lang: str = "en"
) -> folium.Map:
    """
    Create a dual-basemap Folium map centered on the Ujjain-Indore corridor.
    Includes toggleable layers for detected trees, 500m segment canopy cover, and highlighted gaps.
    """
    # Center between Ujjain (23.165 N) and Indore (22.734 N) - Sanwer midpoint
    center_lat = 22.945
    center_lon = 75.816
    
    m = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=10,
        tiles=None,
        control_scale=True
    )
    
    # 1. OpenStreetMap (Street Map) - shown by default
    folium.TileLayer(
        tiles="OpenStreetMap",
        name="Street Map (OSM)",
        overlay=False,
        control=True,
        show=True
    ).add_to(m)

    # 2. Esri World Imagery (Satellite) - unselected by default
    folium.TileLayer(
        tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
        attr="Esri World Imagery",
        name="Satellite Imagery (Esri)",
        overlay=False,
        control=True,
        show=False
    ).add_to(m)
    
    # 1. Segments Layer
    if show_segments and not segments_gdf.empty:
        seg_group = folium.FeatureGroup(name=get_text("layer_segments", lang), show=True)
        
        for _, row in segments_gdf.iterrows():
            c_pct = row["canopy_cover_pct"]
            if c_pct < canopy_gap_threshold:
                fill_color = "#ef4444"  # Red
                fill_op = 0.55
            elif c_pct < 15.0:
                fill_color = "#f59e0b"  # Amber
                fill_op = 0.45
            else:
                fill_color = "#10b981"  # Emerald Green
                fill_op = 0.50
                
            popup_html = f"""
            <div style="font-family: sans-serif; min-width: 220px; font-size: 12px; line-height: 1.4;">
                <h4 style="margin: 0 0 6px 0; color: #1e293b; border-bottom: 2px solid #2d6a4f; padding-bottom: 4px;">
                    {row['segment_name']}
                </h4>
                <div><b>Canopy Cover:</b> <span style="font-weight: 700; color: {fill_color};">{c_pct:.1f}%</span></div>
                <div><b>Trees Detected:</b> {row['tree_count']}</div>
                <div><b>Dominant Class:</b> {row['dominant_class']} ({row['dominant_class_share_pct']}%)</div>
                <div><b>Priority Score:</b> {row['priority_score']} / 100 (Rank #{row.get('priority_rank', '-')})</div>
                <div style="margin-top: 6px; padding: 4px 6px; background: #f8fafc; border-radius: 4px; font-size: 11px;">
                    <b>Prescription:</b> {row['recommendation']}
                </div>
                <div style="margin-top: 4px; font-size: 10px; color: #64748b;">
                    <b>Recommended Mix:</b> {row['suggested_species_mix']}
                </div>
            </div>
            """
            
            # Geometry can be polygon or center point
            geom = row.geometry
            if geom.geom_type == "Polygon":
                coords = [(lat, lon) for lon, lat in geom.exterior.coords]
                folium.Polygon(
                    locations=coords,
                    color="#334155",
                    weight=1.2,
                    fill=True,
                    fill_color=fill_color,
                    fill_opacity=fill_op,
                    popup=folium.Popup(popup_html, max_width=320),
                    tooltip=f"{row['segment_name']} - Canopy: {c_pct:.1f}%"
                ).add_to(seg_group)
            else:
                folium.CircleMarker(
                    location=[row["center_lat"], row["center_lon"]],
                    radius=7,
                    color="#334155",
                    fill=True,
                    fill_color=fill_color,
                    fill_opacity=0.8,
                    popup=folium.Popup(popup_html, max_width=320),
                    tooltip=f"{row['segment_name']} - Canopy: {c_pct:.1f}%"
                ).add_to(seg_group)
                
        seg_group.add_to(m)
        
    # 2. Highlighted Gap Segments Layer
    if show_gaps and not segments_gdf.empty:
        gaps_df = segments_gdf[segments_gdf["canopy_cover_pct"] < canopy_gap_threshold]
        if not gaps_df.empty:
            gap_group = folium.FeatureGroup(name=f"⚠️ {get_text('layer_gaps', lang)} ({len(gaps_df)})", show=True)
            for _, row in gaps_df.iterrows():
                folium.CircleMarker(
                    location=[row["center_lat"], row["center_lon"]],
                    radius=9,
                    color="#b91c1c",
                    weight=2.5,
                    fill=True,
                    fill_color="#fee2e2",
                    fill_opacity=0.9,
                    tooltip=f"CRITICAL SHADE GAP: {row['segment_name']} ({row['canopy_cover_pct']:.1f}% canopy)",
                    popup=f"<b>GAP ALERT:</b> {row['segment_name']}<br>Canopy: {row['canopy_cover_pct']:.1f}%<br>{row['recommendation']}"
                ).add_to(gap_group)
            gap_group.add_to(m)
            
    # 3. Detected Trees Layer (subset sample if very large to ensure smooth rendering)
    if show_trees and not trees_gdf.empty:
        tree_group = folium.FeatureGroup(name=get_text("layer_trees", lang), show=False)
        
        # Limit rendered points on map to 1200 for fast browser performance
        trees_to_plot = trees_gdf.sample(n=min(len(trees_gdf), 1200), random_state=42)
        
        for _, t in trees_to_plot.iterrows():
            c_name = t["class"]
            c_color = CLASS_COLORS.get(c_name, "#2d6a4f")
            
            radius = 3.5 if c_name == "median shrub/ornamental" else (5.5 if c_name == "large round broadleaf" else 4.5)
            
            tooltip_txt = f"{get_class_label(c_name, lang)} | Area: {t['crown_area_m2']} m² | Conf: {t['confidence']*100:.0f}%"
            folium.CircleMarker(
                location=[t["lat"], t["lon"]],
                radius=radius,
                color=c_color,
                weight=1,
                fill=True,
                fill_color=c_color,
                fill_opacity=0.85,
                tooltip=tooltip_txt
            ).add_to(tree_group)
            
        tree_group.add_to(m)
        
    folium.LayerControl(collapsed=False).add_to(m)
    return m

def create_canopy_profile_chart(segments_df: pd.DataFrame, canopy_gap_threshold: float, lang: str = "en") -> go.Figure:
    """Create interactive Plotly chart of canopy % along the highway corridor."""
    if segments_df.empty:
        return go.Figure()
        
    df_sorted = segments_df.sort_values(by="start_km").copy()
    
    # Assign color based on threshold
    colors = [
        "#ef4444" if c < canopy_gap_threshold else ("#f59e0b" if c < 15.0 else "#10b981")
        for c in df_sorted["canopy_cover_pct"]
    ]
    
    fig = go.Figure()
    
    # Bar trace for segment canopy
    fig.add_trace(go.Bar(
        x=df_sorted["start_km"],
        y=df_sorted["canopy_cover_pct"],
        marker_color=colors,
        name="Canopy Cover %",
        customdata=df_sorted[["segment_name", "dominant_class", "tree_count", "priority_score"]],
        hovertemplate=(
            "<b>%{customdata[0]}</b> (Km %{x:.1f})<br>" +
            "Canopy Cover: <b>%{y:.1f}%</b><br>" +
            "Trees: %{customdata[2]}<br>" +
            "Dominant Class: %{customdata[1]}<br>" +
            "Priority Score: %{customdata[3]}/100<extra></extra>"
        )
    ))
    
    # Gap Threshold Reference Line
    fig.add_hline(
        y=canopy_gap_threshold,
        line_dash="dash",
        line_color="#dc2626",
        annotation_text=f"Critical Gap Threshold ({canopy_gap_threshold}%)",
        annotation_position="top left",
        annotation_font_color="#dc2626"
    )
    
    fig.update_layout(
        title=f"<b>{get_text('chart_canopy_profile', lang)}</b>",
        xaxis_title="Corridor Distance (km from Ujjain)",
        yaxis_title="Canopy Cover (%)",
        template="plotly_white",
        height=380,
        margin=dict(l=40, r=40, t=50, b=40),
        xaxis=dict(showgrid=True, gridcolor="#f1f5f9"),
        yaxis=dict(showgrid=True, gridcolor="#f1f5f9")
    )
    return fig

def create_species_donut_chart(diversity_df: pd.DataFrame, lang: str = "en") -> go.Figure:
    """Create interactive donut chart for tree class shares."""
    if diversity_df.empty:
        return go.Figure()
        
    colors = [CLASS_COLORS.get(c, "#64748b") for c in diversity_df["class"]]
    labels = [get_class_label(c, lang) for c in diversity_df["class"]]
    
    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=diversity_df["count"],
        hole=0.45,
        marker=dict(colors=colors),
        textinfo="label+percent",
        hovertemplate="<b>%{label}</b><br>Detected Count: %{value}<br>Share: %{percent}<extra></extra>"
    )])
    
    fig.update_layout(
        title=f"<b>{get_text('donut_chart_title', lang)}</b>",
        template="plotly_white",
        height=350,
        margin=dict(l=20, r=20, t=40, b=20),
        legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5)
    )
    return fig

def create_species_bar_chart(diversity_df: pd.DataFrame, diversity_threshold: float, lang: str = "en") -> go.Figure:
    """Create bar chart highlighting classes exceeding the diversity guideline threshold."""
    if diversity_df.empty:
        return go.Figure()
        
    df = diversity_df.sort_values(by="share_pct", ascending=True).copy()
    labels = [get_class_label(c, lang) for c in df["class"]]
    
    bar_colors = ["#dc2626" if s > diversity_threshold else "#2d6a4f" for s in df["share_pct"]]
    
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=df["share_pct"],
        y=labels,
        orientation="h",
        marker_color=bar_colors,
        text=[f"{s:.1f}% ({c})" for s, c in zip(df["share_pct"], df["count"])],
        textposition="outside",
        hovertemplate="<b>%{y}</b><br>Canopy Share: %{x:.1f}%<extra></extra>"
    ))
    
    # Reference Line for diversity guideline
    fig.add_vline(
        x=diversity_threshold,
        line_dash="dash",
        line_color="#dc2626",
        annotation_text=f"Max Guideline ({diversity_threshold}%)",
        annotation_position="top right",
        annotation_font_color="#dc2626"
    )
    
    fig.update_layout(
        title=f"<b>{get_text('bar_chart_title', lang)}</b>",
        xaxis_title="Canopy Share Percentage (%)",
        yaxis_title="",
        template="plotly_white",
        height=350,
        margin=dict(l=20, r=40, t=40, b=20),
        xaxis=dict(range=[0, max(df["share_pct"].max() + 8.0, diversity_threshold + 5.0)])
    )
    return fig

def create_monitor_progress_charts(delta_dict: dict, lang: str = "en"):
    """Create delta comparison charts between baseline and repeat survey."""
    if not delta_dict or "comparison_df" not in delta_dict:
        return None, None
        
    comp_df = delta_dict["comparison_df"].sort_values(by="start_km_base")
    
    # 1. Delta Canopy Cover % Chart
    fig_canopy = go.Figure()
    fig_canopy.add_trace(go.Scatter(
        x=comp_df["start_km_base"],
        y=comp_df["canopy_cover_pct_base"],
        mode="lines",
        name=f"Baseline ({delta_dict['baseline_date']})",
        line=dict(color="#94a3b8", width=1.8, dash="dot")
    ))
    fig_canopy.add_trace(go.Scatter(
        x=comp_df["start_km_base"],
        y=comp_df["canopy_cover_pct_repeat"],
        mode="lines+markers",
        name=f"Repeat Flight ({delta_dict['repeat_date']})",
        line=dict(color="#16a34a", width=2.5),
        marker=dict(size=4)
    ))
    fig_canopy.update_layout(
        title="<b>Canopy Cover % Growth: Baseline vs. Repeat Flight</b>",
        xaxis_title="Highway Distance (km)",
        yaxis_title="Canopy Cover (%)",
        template="plotly_white",
        height=350,
        margin=dict(l=30, r=30, t=40, b=30)
    )
    
    # 2. Delta Tree Count Bar Chart
    colors = ["#16a34a" if d >= 0 else "#dc2626" for d in comp_df["delta_tree_count"]]
    fig_trees = go.Figure()
    fig_trees.add_trace(go.Bar(
        x=comp_df["start_km_base"],
        y=comp_df["delta_tree_count"],
        marker_color=colors,
        name="Net Tree Additions",
        hovertemplate="Stretch: Km %{x:.1f}<br>Net Added Trees: <b>%{y}</b><extra></extra>"
    ))
    fig_trees.update_layout(
        title="<b>Net New Trees Detected per 500m Segment</b>",
        xaxis_title="Highway Distance (km)",
        yaxis_title="Net Additional Trees",
        template="plotly_white",
        height=350,
        margin=dict(l=30, r=30, t=40, b=30)
    )
    
    return fig_canopy, fig_trees
