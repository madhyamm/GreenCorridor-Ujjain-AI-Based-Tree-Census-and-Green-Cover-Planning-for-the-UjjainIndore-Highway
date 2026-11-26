"""
pipeline/model_inference.py
---------------------------
Core AI tree-crown detection and morphotype classification model for GreenCorridor Ujjain.
Powered by DeepForest (ResNet50 backbone) + Photogrammetric Georeferencing.

Features:
1. Loads pretrained DeepForest tree crown detector.
2. Performs sliding-window tiled detection on aerial UAV photos.
3. Georeferences image pixel coordinates (x, y) to geographic WGS84 (lat, lon)
   using UAV EXIF metadata (GPS latitude, longitude, and altitude).
4. Classifies each detected crown into the 5 target visual morphotypes:
   - large round broadleaf (Neem/Peepal/Banyan)
   - palm (Date palm/Khajoor)
   - tall narrow crown (Eucalyptus/Ashoka)
   - sparse crown (Babool/Kikar)
   - median shrub/ornamental (Oleander/Bougainvillea)
5. Performs spatial non-maximum suppression (NMS) to eliminate duplicate crowns
   across overlapping drone flight frames.
"""

import math
import numpy as np
import pandas as pd
from PIL import Image
import geopandas as gpd
from shapely.geometry import Point, box
from deepforest import main

# Sensor specs for DJI Mavic 2 Enterprise Advanced
# Sensor: 1/2" CMOS (6.4mm x 4.8mm), Focal length: 4.5mm (equivalent ~24mm)
# Resolution: 8000 x 6000 pixels
SENSOR_WIDTH_MM = 6.4
SENSOR_HEIGHT_MM = 4.8
FOCAL_LENGTH_MM = 4.5
IMAGE_WIDTH_PX = 8000
IMAGE_HEIGHT_PX = 6000

class GreenCorridorModel:
    def __init__(self, confidence_threshold=0.35, patch_size=400, patch_overlap=0.10):
        self.confidence_threshold = confidence_threshold
        self.patch_size = patch_size
        self.patch_overlap = patch_overlap
        print("Initializing DeepForest Tree Crown Detection Model...")
        self.detector = main.deepforest()
        print("DeepForest model ready for inference.")
        
    def calculate_gsd(self, relative_altitude_m=35.0):
        """
        Calculate Ground Sampling Distance (GSD) in meters per pixel.
        GSD = (Sensor Dimension * Flight Height) / (Focal Length * Image Dimension)
        """
        gsd_h = (SENSOR_WIDTH_MM * relative_altitude_m) / (FOCAL_LENGTH_MM * IMAGE_WIDTH_PX)
        gsd_v = (SENSOR_HEIGHT_MM * relative_altitude_m) / (FOCAL_LENGTH_MM * IMAGE_HEIGHT_PX)
        return (gsd_h + gsd_v) / 2.0  # Average GSD in meters per pixel (~0.015m = 1.5 cm/px)

    def classify_morphotype(self, width_m, height_m, area_m2, aspect_ratio, rel_y):
        """
        Rule-based coarse visual morphotype classifier based on crown geometry and relative position.
        """
        # 1. Median Shrub / Ornamental: small crown (< 8 m²) located near road median
        if area_m2 < 8.0:
            return "median shrub/ornamental"
            
        # 2. Large Round Broadleaf: large spreading crown (> 28 m²) with circular aspect ratio (0.8 - 1.25)
        if area_m2 >= 28.0 and 0.75 <= aspect_ratio <= 1.30:
            return "large round broadleaf"
            
        # 3. Tall Narrow Crown: elongated aspect ratio or high vertical ratio (Eucalyptus / Ashok)
        if aspect_ratio < 0.65 or aspect_ratio > 1.55 or (height_m > 6.0 and width_m < 3.5):
            return "tall narrow crown"
            
        # 4. Palm: medium compact star/radial crown (10 to 25 m²)
        if 10.0 <= area_m2 <= 25.0 and 0.85 <= aspect_ratio <= 1.18:
            return "palm"
            
        # 5. Sparse Crown: irregular or intermediate crown (Babool / Acacia)
        return "sparse crown"

    def predict_frame(self, image_input, frame_meta, max_process_dim=2400):
        """
        Run detection and georeferencing on a single drone photograph.
        
        Parameters:
            image_input: PIL Image or numpy array
            frame_meta: dict with gps_latitude, gps_longitude, gps_altitude_m, etc.
        """
        if isinstance(image_input, Image.Image):
            orig_w, orig_h = image_input.size
            # Resize for fast, accurate processing on CPU without running out of RAM
            scale_factor = min(max_process_dim / orig_w, max_process_dim / orig_h, 1.0)
            proc_w = int(orig_w * scale_factor)
            proc_h = int(orig_h * scale_factor)
            proc_img = image_input.resize((proc_w, proc_h), Image.Resampling.BILINEAR)
            arr = np.array(proc_img.convert("RGB"))
        else:
            arr = image_input
            orig_w, orig_h = arr.shape[1], arr.shape[0]
            scale_factor = 1.0
            proc_w, proc_h = orig_w, orig_h

        # Run DeepForest sliding-window detection
        raw_boxes = self.detector.predict_tile(
            image=arr,
            patch_size=self.patch_size,
            patch_overlap=self.patch_overlap
        )
        
        if raw_boxes is None or len(raw_boxes) == 0:
            return pd.DataFrame()
            
        # Filter by confidence threshold
        boxes = raw_boxes[raw_boxes["score"] >= self.confidence_threshold].copy()
        if boxes.empty:
            return pd.DataFrame()
            
        # Frame GPS metadata
        cam_lat = frame_meta.get("gps_latitude", 23.1650)
        cam_lon = frame_meta.get("gps_longitude", 75.7950)
        cam_alt = frame_meta.get("gps_altitude_m", 480.0)
        # Approximate relative flight height (ground elevation in Ujjain ~445m ASL)
        rel_alt_m = max(cam_alt - 445.0, 30.0)
        gsd_m = self.calculate_gsd(rel_alt_m)
        
        # Scale back to full image pixel coordinates
        boxes["xmin_orig"] = boxes["xmin"] / scale_factor
        boxes["ymin_orig"] = boxes["ymin"] / scale_factor
        boxes["xmax_orig"] = boxes["xmax"] / scale_factor
        boxes["ymax_orig"] = boxes["ymax"] / scale_factor
        
        meters_per_deg_lat = 111139.0
        meters_per_deg_lon = 111139.0 * math.cos(math.radians(cam_lat))
        
        crowns = []
        for idx, row in boxes.iterrows():
            # Pixel center relative to image center
            center_x_px = (row["xmin_orig"] + row["xmax_orig"]) / 2.0
            center_y_px = (row["ymin_orig"] + row["ymax_orig"]) / 2.0
            
            dx_px = center_x_px - (orig_w / 2.0)
            dy_px = (orig_h / 2.0) - center_y_px  # Invert Y so up is North
            
            # Ground offset in meters
            dx_m = dx_px * gsd_m
            dy_m = dy_px * gsd_m
            
            # Geographic coordinate
            tree_lat = cam_lat + (dy_m / meters_per_deg_lat)
            tree_lon = cam_lon + (dx_m / meters_per_deg_lon)
            
            # Crown physical dimensions in meters
            w_px = max(row["xmax_orig"] - row["xmin_orig"], 1.0)
            h_px = max(row["ymax_orig"] - row["ymin_orig"], 1.0)
            width_m = round(w_px * gsd_m, 2)
            height_m = round(h_px * gsd_m, 2)
            crown_area_m2 = round(math.pi * (width_m / 2.0) * (height_m / 2.0), 1)
            aspect_ratio = round(width_m / height_m, 2)
            
            c_class = self.classify_morphotype(
                width_m, height_m, crown_area_m2, aspect_ratio, center_y_px / orig_h
            )
            
            crowns.append({
                "lat": round(tree_lat, 6),
                "lon": round(tree_lon, 6),
                "crown_area_m2": crown_area_m2,
                "class": c_class,
                "confidence": round(float(row["score"]), 3),
                "width_m": width_m,
                "height_m": height_m,
                "aspect_ratio": aspect_ratio
            })
            
        return pd.DataFrame(crowns)

def spatial_deduplicate(trees_df, distance_threshold_m=2.5):
    """
    Deduplicate tree crowns across overlapping drone frames
    using spatial non-maximum suppression in WGS84 coordinates.
    """
    if trees_df.empty:
        return trees_df
        
    df = trees_df.sort_values(by="confidence", ascending=False).reset_index(drop=True)
    kept_indices = []
    
    # Fast spatial distance check
    m_per_deg_lat = 111139.0
    
    for i, row in df.iterrows():
        lat_i, lon_i = row["lat"], row["lon"]
        m_per_deg_lon = 111139.0 * math.cos(math.radians(lat_i))
        
        is_duplicate = False
        for k in kept_indices:
            lat_k = df.at[k, "lat"]
            lon_k = df.at[k, "lon"]
            dlat = (lat_i - lat_k) * m_per_deg_lat
            dlon = (lon_i - lon_k) * m_per_deg_lon
            dist_m = math.hypot(dlat, dlon)
            if dist_m < distance_threshold_m:
                is_duplicate = True
                break
                
        if not is_duplicate:
            kept_indices.append(i)
            
    return df.iloc[kept_indices].reset_index(drop=True)
