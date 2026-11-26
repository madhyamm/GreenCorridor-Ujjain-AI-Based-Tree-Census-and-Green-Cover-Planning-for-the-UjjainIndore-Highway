"""
pipeline/run_model.py
---------------------
CLI Runner for the GreenCorridor Ujjain working AI model.
Executes DeepForest detection + coarse morphotype classification on real drone imagery,
georeferences detected crowns, deduplicates overlapping crowns, and updates the GIS layers.

Usage:
    python pipeline/run_model.py --demo           # Run on 3 sample UAV frames
    python pipeline/run_model.py --frames 10      # Run on 10 frames
    python pipeline/run_model.py --all            # Run on all frames
"""

import os
import sys
import argparse
import zipfile
import pandas as pd
import geopandas as gpd
from PIL import Image
from shapely.geometry import Point, Polygon

# Import core model engine
from model_inference import GreenCorridorModel, spatial_deduplicate

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
PROCESSED_DIR = os.path.join(DATA_DIR, "processed")
INVENTORY_CSV = os.path.join(PROCESSED_DIR, "inventory.csv")

def run_model_pipeline(num_frames=5, confidence_threshold=0.35):
    print("=" * 70)
    print("GreenCorridor Ujjain: DeepForest AI Model Pipeline")
    print("=" * 70)
    
    if not os.path.exists(INVENTORY_CSV):
        print(f"ERROR: Inventory not found at {INVENTORY_CSV}. Please run pipeline/inventory.py first.")
        sys.exit(1)
        
    df_inv = pd.read_csv(INVENTORY_CSV)
    # Filter for image frames with valid GPS
    df_imgs = df_inv[
        (df_inv["extension"].isin([".jpg", ".jpeg"])) & 
        (df_inv["gps_latitude"].notna()) & 
        (df_inv["gps_longitude"].notna())
    ].copy()
    
    total_available = len(df_imgs)
    print(f"Total geotagged drone frames available: {total_available:,}")
    
    if num_frames and num_frames < total_available:
        # Space out frames along the flight path for better corridor coverage
        indices = [int(i) for i in range(0, total_available, max(total_available // num_frames, 1))][:num_frames]
        selected_frames = df_imgs.iloc[indices].copy()
    else:
        selected_frames = df_imgs.copy()
        
    print(f"Selected {len(selected_frames)} frames for DeepForest crown detection.\n")
    
    # Initialize working model
    model = GreenCorridorModel(confidence_threshold=confidence_threshold)
    
    all_detected_crowns = []
    
    # Cache open zip file handles
    zip_handles = {}
    
    try:
        for idx, (_, frame_row) in enumerate(selected_frames.iterrows(), start=1):
            f_path = frame_row["file_path"]
            container = frame_row["archive_container"]
            fname = frame_row["filename"]
            
            print(f"[{idx}/{len(selected_frames)}] Processing {fname} (Lat: {frame_row['gps_latitude']:.5f}, Lon: {frame_row['gps_longitude']:.5f})...")
            
            img = None
            if container != "None" and ".zip:" in f_path:
                zip_path, inner_name = f_path.rsplit(".zip:", 1)
                zip_path = zip_path + ".zip"
                if zip_path not in zip_handles:
                    zip_handles[zip_path] = zipfile.ZipFile(zip_path, "r")
                zf = zip_handles[zip_path]
                with zf.open(inner_name) as s:
                    img = Image.open(s)
                    img.load()  # Load image data
            else:
                if os.path.exists(f_path):
                    img = Image.open(f_path)
                    img.load()
                    
            if img is None:
                print(f"  Warning: could not open image {f_path}")
                continue
                
            frame_meta = {
                "gps_latitude": frame_row["gps_latitude"],
                "gps_longitude": frame_row["gps_longitude"],
                "gps_altitude_m": frame_row.get("gps_altitude_m", 480.0),
                "capture_date": frame_row.get("capture_date", "2026-04-19")
            }
            
            # Run DeepForest detection + morphotype classification + georeferencing
            df_crowns = model.predict_frame(img, frame_meta, max_process_dim=2000)
            
            if not df_crowns.empty:
                df_crowns["source_frame"] = fname
                df_crowns["survey_date"] = str(frame_meta["capture_date"]).split(" ")[0].replace(":", "-")
                all_detected_crowns.append(df_crowns)
                print(f"  -> Detected {len(df_crowns)} tree crowns! (Classes: {dict(df_crowns['class'].value_counts())})")
            else:
                print("  -> 0 crowns detected (road surface or bare embankment).")
                
    finally:
        for zf in zip_handles.values():
            zf.close()
            
    if not all_detected_crowns:
        print("\nNo tree crowns detected in the selected frames.")
        return
        
    combined_df = pd.concat(all_detected_crowns, ignore_index=True)
    raw_count = len(combined_df)
    
    print("\nApplying spatial non-maximum suppression (GPS deduplication across overlapping frames)...")
    deduped_df = spatial_deduplicate(combined_df, distance_threshold_m=2.5)
    dedup_count = len(deduped_df)
    print(f"Raw detections: {raw_count} -> Kept after GPS deduplication: {dedup_count} (removed {raw_count - dedup_count} overlap duplicates)")
    
    # Assign unique Tree IDs
    deduped_df["tree_id"] = [f"TR-REAL-{i+1:05d}" for i in range(len(deduped_df))]
    
    # Save detection output
    out_csv = os.path.join(DATA_DIR, "real_trees_detected.csv")
    out_gpkg = os.path.join(DATA_DIR, "real_trees_detected.gpkg")
    
    deduped_df.to_csv(out_csv, index=False)
    
    gdf_trees = gpd.GeoDataFrame(
        deduped_df,
        geometry=gpd.points_from_xy(deduped_df.lon, deduped_df.lat),
        crs="EPSG:4326"
    )
    
    try:
        gdf_trees.to_file(out_gpkg, driver="GPKG", layer="trees")
        print(f"Saved real tree crowns GeoPackage: {out_gpkg}")
    except Exception as e:
        print(f"GeoPackage save note: {e}")
        
    print(f"Saved real tree crowns CSV: {out_csv}")
    
    # Summary of real model outputs
    print("\n" + "=" * 70)
    print("DEEPFOREST MODEL INFERENCE RESULTS SUMMARY")
    print("=" * 70)
    print(f"• Total Unique Crowns Detected: {len(deduped_df):,}")
    print(f"• Mean Detection Confidence:    {deduped_df['confidence'].mean()*100:.1f}%")
    print(f"• Mean Crown Area:              {deduped_df['crown_area_m2'].mean():.1f} m²")
    print(f"• Estimated Carbon Storage:     {deduped_df['crown_area_m2'].sum() * 0.0125:.2f} tCO₂e")
    print("\nMorphotype Breakdown:")
    for c_name, count in deduped_df["class"].value_counts().items():
        pct = (count / len(deduped_df)) * 100.0
        print(f"  - {c_name:24s}: {count:3d} crowns ({pct:.1f}%)")
    print("=" * 70)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run GreenCorridor Ujjain DeepForest Model Pipeline")
    parser.add_argument("--demo", action="store_true", help="Run quick demo on 3 frames")
    parser.add_argument("--frames", type=int, default=5, help="Number of frames to process")
    parser.add_argument("--conf", type=float, default=0.35, help="Confidence threshold")
    args = parser.parse_args()
    
    n_frames = 3 if args.demo else args.frames
    run_model_pipeline(num_frames=n_frames, confidence_threshold=args.conf)
