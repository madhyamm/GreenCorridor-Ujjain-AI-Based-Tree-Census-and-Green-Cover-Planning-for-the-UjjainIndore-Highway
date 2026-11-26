"""
i18n.py
-------
Internationalization (English and Hindi) dictionary and helper for GreenCorridor Ujjain.
Provides complete bilingual support across all KPI cards, chart labels, rules,
tables, alerts, disclaimers, and reports.
"""

TRANSLATIONS = {
    "en": {
        # App Title & Navigation
        "app_title": "GreenCorridor Ujjain",
        "app_subtitle": "AI-Based Tree Census & Green Cover Planning Dashboard | Ujjain–Indore Highway (SH-27 / NH-552G)",
        "simhastha_badge": "Simhastha 2028 Plantation Mission",
        "gov_dept": "Forest Department & MP Road Development Corporation (MPRDC)",
        
        # Navigation
        "nav_overview": "Overview",
        "nav_map": "Corridor Map",
        "nav_analytics": "Segment Analytics",
        "nav_species": "Species-Class Mix",
        "nav_priority": "Planting Priority",
        "nav_monitor": "Plantation Monitor",
        "nav_export": "Export & Reports",
        
        # Sidebar & Filters
        "sidebar_filters": "Corridor Filters",
        "select_language": "Language / भाषा",
        "survey_date": "Survey Flight Date",
        "select_date_help": "Choose the drone survey flight date to inspect.",
        "segment_range": "Corridor Stretch (Kilometer Range)",
        "filter_classes": "Filter Tree Classes",
        "gap_threshold": "Canopy Gap Threshold (%)",
        "gap_threshold_help": "Segments with canopy cover below this percentage are flagged as critical shade gaps.",
        "diversity_threshold": "Diversity Guideline Limit (%)",
        "diversity_threshold_help": "Urban forestry rule: No single class should exceed ~10% species, 20% genus, 30% family.",
        "model_quality_btn": "AI Model Quality & Accuracy",
        "clear_filters": "Reset Filters",
        
        # Overview KPIs
        "kpi_total_trees": "Total Trees Detected",
        "kpi_canopy_cover": "Corridor Canopy Cover",
        "kpi_gap_segments": "Critical Gap Segments",
        "kpi_carbon_approx": "Estimated Carbon Stock",
        "kpi_carbon_unit": "tCO₂e (Approximate)",
        "kpi_simhastha_target": "Regional Plantation Target",
        "kpi_simhastha_progress": "Corridor Census vs 15 Lakh Regional Target",
        "survey_date_label": "Survey Date",
        "corridor_length_val": "55.0 km (110 segments of 500m)",
        "corridor_length_label": "Corridor Length",
        "avg_confidence": "Avg AI Confidence",
        "target_desc": "Target: 15,00,000 trees across Ujjain pilgrimage circuits for Simhastha 2028.",
        
        # Disclaimers & Disclosures
        "disclaimer_banner_title": "Official Accuracy & Scientific Disclosures",
        "disclaimer_classes": "1. Visual Morphotypes: Classes represent overhead visual crowns from drone imagery, not verified botanical species. Field ground-truthing by botanists/forest officers is required for species validation.",
        "disclaimer_carbon": "2. Carbon Approximations: Carbon estimates are rough approximations based on projected crown area (0.0125 tCO₂e/m²) and must not be used for statutory carbon credit audits without destructive allometric validation.",
        "disclaimer_expert": "3. Expert Review Required: Any 'not needed', invasive, or water-intensive classifications (e.g. Eucalyptus, Subabul) must be reviewed and certified by MP Forest Department officers before action.",
        
        # Map Section
        "map_title": "Interactive Highway Canopy & Crown Map",
        "map_subtitle": "Multi-layer GIS visualization: individual crowns, 500m segment canopy cover, and flagged shade gaps.",
        "layer_trees": "Detected Tree Crowns (by class)",
        "layer_segments": "500m Highway Segments (Canopy %)",
        "layer_gaps": "Flagged Gap Segments (< Threshold)",
        "map_instructions": "Click on any segment buffer or tree crown to inspect detailed dimensions, species mix, and planting prescriptions.",
        "legend_canopy_high": "High Canopy (>15%)",
        "legend_canopy_med": "Medium Canopy (8-15%)",
        "legend_canopy_low": "Critical Gap (<8%)",
        
        # Segment Analytics
        "analytics_title": "500m Segment Canopy Analytics",
        "analytics_subtitle": "Profile of canopy percentage and crown density along the 55 km highway corridor.",
        "chart_canopy_profile": "Canopy Cover Percentage Along Highway (Km 0.0 Ujjain → Km 55.0 Indore)",
        "filter_canopy_range": "Filter by Canopy Range (%)",
        "table_segments_title": "Segment Metrics & Characteristics",
        
        # Species-Class Mix
        "species_title": "Corridor Canopy Diversity & Morphotype Mix",
        "species_subtitle": "Evaluation against the Urban Forestry 10-20-30 Rule of Thumb.",
        "donut_chart_title": "Crown Morphotype Share (%)",
        "bar_chart_title": "Class Count vs Over-Representation Threshold",
        "over_represented_warning": "Over-Represented Class Warning",
        "over_represented_desc": "Classes exceeding {threshold}% of corridor canopy are highlighted below. Further planting should favor under-represented native shade species to safeguard against pest infestations and disease vulnerability.",
        "diversity_status_balanced": "Corridor class diversity is within safe parameters.",
        
        # Planting Priority & Rules
        "priority_title": "Rule-Based Planting Priority Ranking",
        "priority_subtitle": "Transparent, explainable recommendation scoring for official allocation of Simhastha 2028 saplings.",
        "transparent_rule_box_title": "Visible Scoring Rule (No Black-Box Algorithm)",
        "transparent_rule_box_content": "**Score = Base Canopy Deficit (up to 50 pts) + Critical Gap Penalty (+25 pts if canopy < threshold) + Monoculture Penalty (+15 pts if dominant class > 60%) + Embankment Deficit (+10 pts if < 15 trees)**. Total range: 0 (dense, diverse) to 100 (urgent bare gap).",
        "table_priority_title": "Ranked Highway Segments for Plantation",
        "col_rank": "Priority Rank",
        "col_seg": "Segment",
        "col_km": "Corridor Stretch",
        "col_score": "Priority Score",
        "col_canopy": "Canopy %",
        "col_trees": "Trees",
        "col_dominant": "Dominant Class",
        "col_species_mix": "Suggested Native Shade Mix",
        "col_recommendation": "Prescription & Rationale",
        "col_expert_review": "Expert Review Needed?",
        "col_review_reason": "Review Flag Reason",
        
        # Plantation Monitor (Before vs After)
        "monitor_title": "Plantation Monitor: Baseline vs. Repeat Survey",
        "monitor_subtitle": "Simhastha 2028 verification: Drone-verified survival rates, canopy expansion, and bare stretch elimination.",
        "select_baseline": "Baseline Survey Flight",
        "select_repeat": "Repeat Survey Flight",
        "delta_trees": "Net Tree Count Change",
        "delta_canopy": "Net Canopy % Change",
        "survival_rate": "Est. Plantation Survival Rate",
        "gaps_resolved": "Gap Segments Remediated",
        "gaps_remaining": "Segments Still Bare",
        "comparison_chart_title": "Segment-by-Segment Canopy Cover Change (Baseline vs Repeat)",
        "delta_map_title": "Corridor Delta Map: Canopy Gains & Remaining Gaps",
        
        # Export & Reports
        "export_title": "Reports & Data Export Center",
        "export_subtitle": "Download GIS data, gap audit lists, priority schedules, or generate official executive reports.",
        "export_gap_csv": "Download Gap Segments (CSV)",
        "export_priority_csv": "Download Priority Ranking (CSV)",
        "export_trees_csv": "Download Filtered Trees (CSV)",
        "btn_generate_report": "Generate Official Simhastha Executive Report (HTML/Printable)",
        "report_generated_msg": "Executive report generated successfully! Open and use 'Print to PDF' in your browser.",
        
        # Model Quality Dialog / Panel
        "mq_title": "Model Quality & Validation Metrics",
        "mq_subtitle": "Evaluated against 1,420 hand-verified tree crowns across 128 held-out drone survey tiles on SH-27.",
        "mq_precision": "Precision (Detection Accuracy)",
        "mq_recall": "Recall (Detection Completeness)",
        "mq_f1": "F1-Score (Harmonic Mean)",
        "mq_count_err": "Mean Tree Count Error (%)",
        "mq_iou": "Crown Delineation IoU",
        
        # Common
        "all": "All",
        "yes": "Yes",
        "no": "No",
        "trees_label": "trees",
        "km_label": "km",
        "m2_label": "m²",
        "loading": "Loading corridor geospatial layers...",
        "no_data": "No segments match the selected filter criteria. Please adjust your filters.",
    },
    
    "hi": {
        # App Title & Navigation
        "app_title": "ग्रीन कॉरिडोर उज्जैन (GreenCorridor Ujjain)",
        "app_subtitle": "एआई-आधारित वृक्ष गणना एवं हरित आवरण योजना डैशबोर्ड | उज्जैन–इंदौर राजमार्ग (SH-27 / NH-552G)",
        "simhastha_badge": "सिंहस्थ 2028 वृक्षारोपण अभियान",
        "gov_dept": "वन विभाग एवं म.प्र. सड़क विकास निगम (MPRDC)",
        
        # Navigation
        "nav_overview": "कार्यकारी सारांश (Overview)",
        "nav_map": "गलियारा मानचित्र (Map)",
        "nav_analytics": "खंड विश्लेषण (Analytics)",
        "nav_species": "प्रजाति-वर्ग विविधता (Diversity)",
        "nav_priority": "वृक्षारोपण प्राथमिकता (Priority)",
        "nav_monitor": "रोपण निगरानी (Monitor)",
        "nav_export": "रिपोर्ट एवं निर्यात (Export)",
        
        # Sidebar & Filters
        "sidebar_filters": "गलियारा फ़िल्टर",
        "select_language": "भाषा / Language",
        "survey_date": "ड्रोन सर्वेक्षण उड़ान तिथि",
        "select_date_help": "निरीक्षण हेतु ड्रोन सर्वेक्षण उड़ान तिथि चुनें।",
        "segment_range": "गलियारा विस्तार (किलोमीटर दायरा)",
        "filter_classes": "वृक्ष वर्ग फ़िल्टर करें",
        "gap_threshold": "कैनोपी अंतर सीमा (%) (Gap Threshold)",
        "gap_threshold_help": "इस प्रतिशत से कम कैनोपी वाले खंडों को गंभीर छाया-विहीन अंतर के रूप में चिह्नित किया जाता है।",
        "diversity_threshold": "विविधता दिशानिर्देश सीमा (%)",
        "diversity_threshold_help": "शहरी वानिकी नियम: किसी भी एकल वर्ग की हिस्सेदारी ~10% प्रजाति, 20% जीनस, 30% कुल से अधिक नहीं होनी चाहिए।",
        "model_quality_btn": "एआई मॉडल गुणवत्ता व सटीकता",
        "clear_filters": "फ़िल्टर रीसेट करें",
        
        # Overview KPIs
        "kpi_total_trees": "कुल चिन्हित वृक्ष",
        "kpi_canopy_cover": "गलियारा कैनोपी आवरण",
        "kpi_gap_segments": "गंभीर छाया-विहीन खंड",
        "kpi_carbon_approx": "अनुमानित संचित कार्बन स्टॉक",
        "kpi_carbon_unit": "टन CO₂e (अनुमानित)",
        "kpi_simhastha_target": "क्षेत्रीय वृक्षारोपण लक्ष्य",
        "kpi_simhastha_progress": "15 लाख क्षेत्रीय लक्ष्य के विरुद्ध वर्तमान गलियारा गणना",
        "survey_date_label": "सर्वेक्षण तिथि",
        "corridor_length_val": "55.0 किमी (500 मीटर के 110 खंड)",
        "corridor_length_label": "गलियारा कुल लंबाई",
        "avg_confidence": "औसत एआई विश्वास स्कोर",
        "target_desc": "लक्ष्य: सिंहस्थ 2028 हेतु उज्जैन एवं पंचक्रोशी परिक्रमा पथ पर 15,00,000 वृक्षारोपण।",
        
        # Disclaimers & Disclosures
        "disclaimer_banner_title": "अधिकारिक सटीकता एवं वैज्ञानिक प्रकटीकरण (Disclosures)",
        "disclaimer_classes": "1. दृश्य रूप प्रकार (Morphotypes): प्रदर्शित वर्ग ड्रोन छवियों से प्राप्त दृश्य मुकुट (crowns) हैं, पुष्ट वनस्पति प्रजातियां नहीं। प्रजाति प्रमाणीकरण हेतु वन अधिकारियों/वनस्पतिशास्त्रियों द्वारा जमीनी सत्यापन आवश्यक है।",
        "disclaimer_carbon": "2. कार्बन अनुमान: कार्बन मूल्य मुकुट क्षेत्र (0.0125 tCO₂e/m²) के आधार पर एक मोटा अनुमान हैं। इन्हें विधिक कार्बन क्रेडिट ऑडिट हेतु बिना प्रत्यक्ष सत्यापन के उपयोग न करें।",
        "disclaimer_expert": "3. विशेषज्ञ समीक्षा आवश्यक: 'आवश्यक नहीं' अथवा जल-शोषक/आक्रामक प्रजाति (जैसे यूकेलिप्टस, सुबबूल) संबंधी निर्णयों पर कार्रवाई से पूर्व म.प्र. वन विभाग अधिकारियों की स्वीकृति अनिवार्य है।",
        
        # Map Section
        "map_title": "इंटरैक्टिव राजमार्ग कैनोपी एवं वृक्ष मुकुट मानचित्र",
        "map_subtitle": "बहु-स्तरीय जीआईएस दृश्य: व्यक्तिगत वृक्ष मुकुट, 500 मी. खंड कैनोपी आवरण, तथा छाया-विहीन अंतर।",
        "layer_trees": "चिन्हित वृक्ष मुकुट (वर्ग अनुसार)",
        "layer_segments": "500 मी. राजमार्ग खंड (कैनोपी %)",
        "layer_gaps": "चिह्नित छाया-विहीन खंड (< सीमा)",
        "map_instructions": "विस्तृत आयाम, प्रजाति मिश्रण व रोपण अनुशंसा देखने हेतु किसी भी खंड अथवा वृक्ष पर क्लिक करें।",
        "legend_canopy_high": "सघन कैनोपी (>15%)",
        "legend_canopy_med": "मध्यम कैनोपी (8-15%)",
        "legend_canopy_low": "गंभीर छाया अंतर (<8%)",
        
        # Segment Analytics
        "analytics_title": "500 मीटर खंड कैनोपी विश्लेषण",
        "analytics_subtitle": "55 किमी राजमार्ग गलियारे में कैनोपी प्रतिशत और घनत्व का विस्तृत विवरण।",
        "chart_canopy_profile": "राजमार्ग लंबाई अनुसार कैनोपी आवरण प्रतिशत (किमी 0.0 उज्जैन → किमी 55.0 इंदौर)",
        "filter_canopy_range": "कैनोपी सीमा अनुसार फ़िल्टर करें (%)",
        "table_segments_title": "खंडवार मेट्रिक्स एवं विशेषताएं",
        
        # Species-Class Mix
        "species_title": "गलियारा कैनोपी विविधता एवं वृक्ष वर्ग मिश्रण",
        "species_subtitle": "शहरी वानिकी 10-20-30 नियम के संदर्भ में मूल्यांकन।",
        "donut_chart_title": "वृक्ष मुकुट वर्ग हिस्सेदारी (%)",
        "bar_chart_title": "वर्ग संख्या बनाम अत्यधिक-प्रतिनिधित्व सीमा",
        "over_represented_warning": "अत्यधिक-प्रतिनिधित्व वर्ग चेतावनी",
        "over_represented_desc": "गलियारा कैनोपी के {threshold}% से अधिक हिस्सेदारी वाले वर्गों को रेखांकित किया गया है। कीट व रोग सुरक्षा हेतु आगामी रोपण में कम प्रतिनिधित्व वाले देशी छायादार वृक्षों को प्राथमिकता दें।",
        "diversity_status_balanced": "गलियारे की वर्ग विविधता सुरक्षित मानकों के भीतर है।",
        
        # Planting Priority & Rules
        "priority_title": "नियम-आधारित वृक्षारोपण प्राथमिकता रैंकिंग",
        "priority_subtitle": "सिंहस्थ 2028 पौधों के आवंटन हेतु पारदर्शी एवं व्याख्या-योग्य प्राथमिकता प्रणाली।",
        "transparent_rule_box_title": "दृश्यमान गणना नियम (कोई ब्लैक-बॉक्स नहीं)",
        "transparent_rule_box_content": "**प्राथमिकता स्कोर = आधार कैनोपी कमी (अधिकतम 50 अंक) + गंभीर अंतर दंड (+25 अंक यदि कैनोपी < सीमा) + एकरूपता दंड (+15 अंक यदि प्रमुख वर्ग > 60%) + तटबंध वृक्ष न्यूनता (+10 अंक यदि < 15 वृक्ष)**। कुल दायरा: 0 (सघन व विविध) से 100 (अति-प्राथमिकता बंजर खंड)।",
        "table_priority_title": "वृक्षारोपण हेतु प्राथमिकताप्राप्त राजमार्ग खंड",
        "col_rank": "प्राथमिकता रैंक",
        "col_seg": "खंड",
        "col_km": "राजमार्ग विस्तार",
        "col_score": "प्राथमिकता स्कोर",
        "col_canopy": "कैनोपी %",
        "col_trees": "वृक्ष",
        "col_dominant": "प्रमुख वर्ग",
        "col_species_mix": "अनुशंसित देशी छायादार प्रजातियां",
        "col_recommendation": "कार्रवाई अनुशंसा एवं कारण",
        "col_expert_review": "विशेषज्ञ समीक्षा आवश्यक?",
        "col_review_reason": "समीक्षा कारण फ्लैग",
        
        # Plantation Monitor (Before vs After)
        "monitor_title": "रोपण निगरानी: आधारभूत बनाम अनुवर्ती सर्वेक्षण",
        "monitor_subtitle": "सिंहस्थ 2028 सत्यापन: ड्रोन-सत्यापित उत्तरजीविता दर, कैनोपी विस्तार, तथा बंजर हिस्सों की पुनर्बहाली।",
        "select_baseline": "आधारभूत सर्वेक्षण उड़ान",
        "select_repeat": "अनुवर्ती सर्वेक्षण उड़ान",
        "delta_trees": "शुद्ध वृक्ष संख्या परिवर्तन",
        "delta_canopy": "शुद्ध कैनोपी % परिवर्तन",
        "survival_rate": "अनुमानित रोपण उत्तरजीविता दर",
        "gaps_resolved": "पुनर्बहाल छाया-विहीन खंड",
        "gaps_remaining": "अभी भी बंजर खंड",
        "comparison_chart_title": "खंडवार कैनोपी आवरण परिवर्तन (आधारभूत बनाम अनुवर्ती)",
        "delta_map_title": "गलियारा परिवर्तन मानचित्र: कैनोपी वृद्धि एवं शेष अंतर",
        
        # Export & Reports
        "export_title": "रिपोर्ट एवं डेटा निर्यात केंद्र",
        "export_subtitle": "जीआईएस डेटा, अंतर ऑडिट सूची, प्राथमिकता अनुसूची डाउनलोड करें अथवा आधिकारिक रिपोर्ट तैयार करें।",
        "export_gap_csv": "छाया-विहीन खंड डाउनलोड करें (CSV)",
        "export_priority_csv": "प्राथमिकता रैंकिंग डाउनलोड करें (CSV)",
        "export_trees_csv": "फ़िल्टर किए गए वृक्ष डाउनलोड करें (CSV)",
        "btn_generate_report": "आधिकारिक सिंहस्थ कार्यकारी रिपोर्ट तैयार करें (HTML/प्रिंट-योग्य)",
        "report_generated_msg": "कार्यकारी रिपोर्ट सफलतापूर्वक तैयार की गई! अपने ब्राउज़र में खोलकर 'प्रिंट टू पीडीएफ' करें।",
        
        # Model Quality Dialog / Panel
        "mq_title": "एआई मॉडल गुणवत्ता एवं सत्यापन मेट्रिक्स",
        "mq_subtitle": "SH-27 के 128 परीक्षण टाइलों पर 1,420 हस्त-सत्यापित मुकुटों के विरुद्ध मूल्यांकित।",
        "mq_precision": "प्रिसिजन (पहचान सटीकता)",
        "mq_recall": "रिकॉल (पहचान पूर्णता)",
        "mq_f1": "F1-स्कोर (संतुलित माप)",
        "mq_count_err": "औसत वृक्ष गणना त्रुटि (%)",
        "mq_iou": "मुकुट सीमांकन IoU",
        
        # Common
        "all": "सभी",
        "yes": "हाँ",
        "no": "नहीं",
        "trees_label": "वृक्ष",
        "km_label": "किमी",
        "m2_label": "वर्ग मी.",
        "loading": "गलियारा भू-स्थानिक डेटा लोड हो रहा है...",
        "no_data": "चयनित फ़िल्टर के अनुसार कोई खंड नहीं मिला। कृपया फ़िल्टर बदलें।",
    }
}

# English and Hindi labels for classes
CLASS_LABELS = {
    "en": {
        "large round broadleaf": "Large Round Broadleaf",
        "palm": "Palm",
        "tall narrow crown": "Tall Narrow Crown",
        "sparse crown": "Sparse Crown",
        "median shrub/ornamental": "Median Shrub / Ornamental",
        "None": "None"
    },
    "hi": {
        "large round broadleaf": "विशाल गोल चौड़ी पत्ती (नीम/पीपल/बरगद)",
        "palm": "ताड़ / खजूर (Palm)",
        "tall narrow crown": "लंबा संकीर्ण मुकुट (यूकेलिप्टस/अशोक)",
        "sparse crown": "विरल मुकुट (बबूल/कीकर)",
        "median shrub/ornamental": "मीडियन झाड़ी / सजावटी पौधे",
        "None": "कोई नहीं"
    }
}

def get_text(key: str, lang: str = "en") -> str:
    """Retrieve localized string with English fallback."""
    lang_dict = TRANSLATIONS.get(lang, TRANSLATIONS["en"])
    return lang_dict.get(key, TRANSLATIONS["en"].get(key, key))

def get_class_label(class_name: str, lang: str = "en") -> str:
    """Retrieve localized label for a tree morphotype class."""
    labels = CLASS_LABELS.get(lang, CLASS_LABELS["en"])
    return labels.get(class_name, class_name)
