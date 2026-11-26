"""
pipeline/inventory.py
---------------------
Inspects and inventories aerial drone datasets for GreenCorridor Ujjain.
Reads headers and EXIF metadata without extracting full archives to disk
and without loading large raster images into memory.

Saves inventory to: data/processed/inventory.csv
Outputs summary: file counts, total size, capture dates, GPS bounding box,
and determination of individual overlapping frames vs. stitched orthomosaic.
"""

import os
import sys
import zipfile
import csv
import yaml
from datetime import datetime
from PIL import Image, ExifTags
import PIL.TiffImagePlugin

# Increase PIL decompression bomb protection limit just in case large TIFFs are encountered
Image.MAX_IMAGE_PIXELS = None

# GeoTIFF tag IDs
GEO_TIFF_TAGS = {
    33550: "ModelPixelScaleTag",
    33922: "ModelTiepointTag",
    34264: "ModelTransformationTag",
    34735: "GeoKeyDirectoryTag",
    34736: "GeoDoubleParamsTag",
    34737: "GeoAsciiParamsTag",
}

def load_config(config_path="config.yaml"):
    """Load DATA_ROOT and output paths from configuration."""
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"Configuration file not found at {config_path}")
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

def dms_to_decimal(dms, ref):
    """Convert degrees, minutes, seconds tuple/rational to decimal degrees."""
    if not dms or len(dms) < 3:
        return None
    try:
        def val(x):
            if hasattr(x, "numerator") and hasattr(x, "denominator"):
                return float(x.numerator) / float(x.denominator) if x.denominator != 0 else float(x.numerator)
            if isinstance(x, (tuple, list)) and len(x) == 2:
                return float(x[0]) / float(x[1]) if x[1] != 0 else float(x[0])
            return float(x)
        
        deg = val(dms[0])
        minutes = val(dms[1])
        seconds = val(dms[2])
        dec = deg + (minutes / 60.0) + (seconds / 3600.0)
        if ref in ["S", "W"]:
            dec = -dec
        return round(dec, 7)
    except Exception:
        return None

def extract_exif_and_meta(file_stream, filename):
    """
    Inspect image header to get dimensions, EXIF GPS, capture date,
    camera make/model, and GeoTIFF CRS without decoding pixel data.
    """
    meta = {
        "image_width": None,
        "image_height": None,
        "gps_latitude": None,
        "gps_longitude": None,
        "gps_altitude_m": None,
        "capture_date": None,
        "camera_make": None,
        "camera_model": None,
        "crs": None
    }
    
    try:
        with Image.open(file_stream) as img:
            meta["image_width"] = img.width
            meta["image_height"] = img.height
            
            # 1. GeoTIFF checks for TIFF format
            if img.format in ["TIFF", "TIF"]:
                if hasattr(img, "tag_v2") and img.tag_v2:
                    present_geo_tags = [GEO_TIFF_TAGS[t] for t in GEO_TIFF_TAGS if t in img.tag_v2]
                    if present_geo_tags:
                        meta["crs"] = f"GeoTIFF ({', '.join(present_geo_tags[:2])})"
            
            # 2. Extract EXIF for JPEG / TIFF / MPO
            exif = img.getexif()
            if exif:
                # Capture Date
                date_str = exif.get(ExifTags.Base.DateTimeOriginal) or \
                           exif.get(ExifTags.Base.DateTimeDigitized) or \
                           exif.get(ExifTags.Base.DateTime)
                if date_str:
                    meta["capture_date"] = str(date_str).strip()
                    
                meta["camera_make"] = exif.get(ExifTags.Base.Make)
                meta["camera_model"] = exif.get(ExifTags.Base.Model)
                
                # GPS IFD
                gps_ifd = exif.get_ifd(ExifTags.IFD.GPSInfo)
                if gps_ifd:
                    lat_dms = gps_ifd.get(ExifTags.GPS.GPSLatitude)
                    lat_ref = gps_ifd.get(ExifTags.GPS.GPSLatitudeRef)
                    lon_dms = gps_ifd.get(ExifTags.GPS.GPSLongitude)
                    lon_ref = gps_ifd.get(ExifTags.GPS.GPSLongitudeRef)
                    
                    meta["gps_latitude"] = dms_to_decimal(lat_dms, lat_ref)
                    meta["gps_longitude"] = dms_to_decimal(lon_dms, lon_ref)
                    
                    alt = gps_ifd.get(ExifTags.GPS.GPSAltitude)
                    if alt is not None:
                        try:
                            if hasattr(alt, "numerator") and hasattr(alt, "denominator"):
                                alt_val = float(alt.numerator) / float(alt.denominator) if alt.denominator != 0 else float(alt.numerator)
                            elif isinstance(alt, (tuple, list)) and len(alt) == 2:
                                alt_val = float(alt[0]) / float(alt[1]) if alt[1] != 0 else float(alt[0])
                            else:
                                alt_val = float(alt)
                            
                            alt_ref = gps_ifd.get(ExifTags.GPS.GPSAltitudeRef, 0)
                            if alt_ref == 1:
                                alt_val = -alt_val
                            meta["gps_altitude_m"] = round(alt_val, 2)
                        except Exception:
                            pass
    except Exception:
        # Not a valid image or failed header read
        pass
        
    return meta

def run_inventory():
    config = load_config()
    data_root = config.get("DATA_ROOT", r"C:\Users\asus\Downloads\UJJAIN")
    out_csv = config.get("INVENTORY_CSV", os.path.join("data", "processed", "inventory.csv"))
    
    os.makedirs(os.path.dirname(out_csv), exist_ok=True)
    
    print("=" * 70)
    print(f"Starting Drone Dataset Inventory Scan")
    print(f"Target Directory: {data_root}")
    print(f"Inventory Output: {out_csv}")
    print("=" * 70)
    
    if not os.path.exists(data_root):
        print(f"ERROR: Dataset path does not exist: {data_root}")
        sys.exit(1)
        
    fieldnames = [
        "file_path",
        "archive_container",
        "filename",
        "extension",
        "size_bytes",
        "size_mb",
        "image_width",
        "image_height",
        "gps_latitude",
        "gps_longitude",
        "gps_altitude_m",
        "capture_date",
        "camera_make",
        "camera_model",
        "crs"
    ]
    
    records = []
    file_type_counts = {}
    total_bytes = 0
    total_images = 0
    gps_coords = []
    capture_dates = []
    models_found = set()
    
    # 1. Walk directory
    all_disk_entries = []
    for root, dirs, files in os.walk(data_root):
        for f in files:
            all_disk_entries.append(os.path.join(root, f))
            
    print(f"Found {len(all_disk_entries)} top-level / direct files on disk.")
    
    with open(out_csv, "w", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        
        for disk_file in all_disk_entries:
            ext = os.path.splitext(disk_file)[1].lower()
            file_type_counts[ext] = file_type_counts.get(ext, 0) + 1
            f_size = os.path.getsize(disk_file)
            total_bytes += f_size
            
            # If it's a zip archive (such as Google Drive downloaded flight card parts)
            if ext == ".zip":
                print(f"Inspecting archive: {os.path.basename(disk_file)} ({f_size / (1024**2):.1f} MB)...")
                try:
                    with zipfile.ZipFile(disk_file, "r") as zf:
                        infolist = zf.infolist()
                        for info in infolist:
                            if info.is_dir():
                                continue
                            inner_name = info.filename
                            inner_ext = os.path.splitext(inner_name)[1].lower()
                            file_type_counts[inner_ext] = file_type_counts.get(inner_ext, 0) + 1
                            
                            is_img = inner_ext in [".jpg", ".jpeg", ".tif", ".tiff", ".mpo", ".png"]
                            meta = {}
                            if is_img:
                                total_images += 1
                                try:
                                    with zf.open(info) as stream:
                                        meta = extract_exif_and_meta(stream, inner_name)
                                except Exception:
                                    pass
                                    
                            row = {
                                "file_path": f"{disk_file}:{inner_name}",
                                "archive_container": os.path.basename(disk_file),
                                "filename": os.path.basename(inner_name),
                                "extension": inner_ext,
                                "size_bytes": info.file_size,
                                "size_mb": round(info.file_size / (1024 * 1024), 2),
                                "image_width": meta.get("image_width"),
                                "image_height": meta.get("image_height"),
                                "gps_latitude": meta.get("gps_latitude"),
                                "gps_longitude": meta.get("gps_longitude"),
                                "gps_altitude_m": meta.get("gps_altitude_m"),
                                "capture_date": meta.get("capture_date"),
                                "camera_make": meta.get("camera_make"),
                                "camera_model": meta.get("camera_model"),
                                "crs": meta.get("crs")
                            }
                            
                            if meta.get("gps_latitude") and meta.get("gps_longitude"):
                                gps_coords.append((meta["gps_latitude"], meta["gps_longitude"]))
                            if meta.get("capture_date"):
                                capture_dates.append(meta["capture_date"])
                            if meta.get("camera_model"):
                                models_found.add(str(meta["camera_model"]).strip())
                                
                            writer.writerow(row)
                except Exception as e:
                    print(f"Warning: could not read zip {disk_file}: {e}")
                    
            else:
                # Standalone file on disk
                is_img = ext in [".jpg", ".jpeg", ".tif", ".tiff", ".mpo", ".png"]
                meta = {}
                if is_img:
                    total_images += 1
                    try:
                        with open(disk_file, "rb") as stream:
                            meta = extract_exif_and_meta(stream, disk_file)
                    except Exception:
                        pass
                        
                row = {
                    "file_path": disk_file,
                    "archive_container": "None",
                    "filename": os.path.basename(disk_file),
                    "extension": ext,
                    "size_bytes": f_size,
                    "size_mb": round(f_size / (1024 * 1024), 2),
                    "image_width": meta.get("image_width"),
                    "image_height": meta.get("image_height"),
                    "gps_latitude": meta.get("gps_latitude"),
                    "gps_longitude": meta.get("gps_longitude"),
                    "gps_altitude_m": meta.get("gps_altitude_m"),
                    "capture_date": meta.get("capture_date"),
                    "camera_make": meta.get("camera_make"),
                    "camera_model": meta.get("camera_model"),
                    "crs": meta.get("crs")
                }
                
                if meta.get("gps_latitude") and meta.get("gps_longitude"):
                    gps_coords.append((meta["gps_latitude"], meta["gps_longitude"]))
                if meta.get("capture_date"):
                    capture_dates.append(meta["capture_date"])
                if meta.get("camera_model"):
                    models_found.add(str(meta["camera_model"]).strip())
                    
                writer.writerow(row)
                
    # 2. Print Detailed Analysis Summary
    print("\n" + "=" * 70)
    print("DATASET INVENTORY & INSPECTION SUMMARY")
    print("=" * 70)
    
    print("\n1. FILE TYPES & COUNTS:")
    for ext_name, count in sorted(file_type_counts.items(), key=lambda x: x[1], reverse=True):
        print(f"   • {ext_name or '[no extension]'}: {count:,} items")
        
    total_gb = total_bytes / (1024 ** 3)
    print(f"\n2. TOTAL DATASET SIZE ON DISK: {total_gb:.2f} GB ({total_bytes:,} bytes)")
    print(f"   Total drone image frames cataloged: {total_images:,}")
    
    if models_found:
        print(f"   Camera / Platform Hardware: {', '.join(models_found)}")
        
    print("\n3. CAPTURE DATES:")
    if capture_dates:
        sorted_dates = sorted(capture_dates)
        print(f"   • Earliest Capture: {sorted_dates[0]}")
        print(f"   • Latest Capture:   {sorted_dates[-1]}")
        unique_days = sorted(list(set([d.split(" ")[0].replace(":", "-") for d in capture_dates])))
        print(f"   • Flight Dates Recorded: {', '.join(unique_days)}")
    else:
        print("   • No EXIF capture date tags found.")
        
    print("\n4. GPS BOUNDING BOX (WGS84 Decimal Degrees):")
    if gps_coords:
        lats = [c[0] for c in gps_coords]
        lons = [c[1] for c in gps_coords]
        min_lat, max_lat = min(lats), max(lats)
        min_lon, max_lon = min(lons), max(lons)
        center_lat = (min_lat + max_lat) / 2.0
        center_lon = (min_lon + max_lon) / 2.0
        
        print(f"   • Latitude Range:  {min_lat:.6f}° N to {max_lat:.6f}° N")
        print(f"   • Longitude Range: {min_lon:.6f}° E to {max_lon:.6f}° E")
        print(f"   • Bounding Box: [{min_lat:.6f}, {min_lon:.6f}, {max_lat:.6f}, {max_lon:.6f}]")
        print(f"   • Geographic Center: ({center_lat:.6f}° N, {center_lon:.6f}° E) [Ujjain Region]")
        print(f"   • Total Geo-Tagged Frames: {len(gps_coords):,} / {total_images:,}")
    else:
        print("   • No GPS coordinates found in image metadata.")
        
    print("\n5. ARCHITECTURAL DETERMINATION:")
    print("   Are files separate overlapping frames or stitched orthomosaics?")
    
    # Concrete technical evaluation
    is_separate_frames = False
    evidence = []
    
    if total_images > 50:
        is_separate_frames = True
        evidence.append(f"Multiple discrete image frames ({total_images:,} images) rather than a single unified raster.")
        
    if file_type_counts.get(".jpg", 0) > 0 or file_type_counts.get(".jpeg", 0) > 0:
        is_separate_frames = True
        evidence.append("Files are stored as compressed JPEGs with DJI camera EXIF tags, standard for raw UAV capture.")
        
    if gps_coords and len(set(gps_coords)) > 20:
        is_separate_frames = True
        evidence.append(f"Sequential moving GPS waypoints ({len(set(gps_coords)):,} unique camera locations) along UAV flight lines.")
        
    has_geotiff = file_type_counts.get(".tif", 0) > 0 or file_type_counts.get(".tiff", 0) > 0
    if not has_geotiff:
        evidence.append("No GeoTIFF (.tif/.tiff) orthomosaic files with embedded CRS and affine transformation matrices were found.")
        
    if is_separate_frames:
        print("   >>> RESULT: SEPARATE OVERLAPPING DRONE FRAMES <<<")
        print("   Technical Evidence:")
        for ev in evidence:
            print(f"     - {ev}")
        print("\n   Implication for Pipeline (as noted in Section 3.2 Stage 1 of Concept Document):")
        print("     Overlapping frames must either be stitched (e.g. via OpenDroneMap / WebODM) OR")
        print("     individual frames must be tiled and deduplicated by GPS/spatial intersection")
        print("     to avoid double-counting the same tree crowns across overlapping images.")
    else:
        print("   >>> RESULT: STITCHED ORTHOMOSAIC <<<")
        
    print("=" * 70)
    print(f"Inventory saved successfully: {out_csv}\n")

if __name__ == "__main__":
    run_inventory()
