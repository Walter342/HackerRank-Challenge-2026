# check_images.py - Check if all images exist
import pandas as pd
from pathlib import Path

print("=" * 60)
print("CHECKING IMAGE FILES")
print("=" * 60)

# Load claims data
claims_df = pd.read_csv('claims.csv')

print(f"\nTotal claims: {len(claims_df)}")

# Check each claim's images
total_images = 0
missing_images = 0
all_paths = []

for idx, row in claims_df.iterrows():
    paths = row['image_paths'].split(';')
    for path in paths:
        path = path.strip()
        all_paths.append(path)
        total_images += 1
        
        # Check if file exists
        if Path(path).exists():
            print(f"✓ {path}")
        else:
            print(f"✗ MISSING: {path}")
            missing_images += 1

print("\n" + "=" * 60)
print(f"Total images referenced: {total_images}")
print(f"Images found: {total_images - missing_images}")
print(f"Images missing: {missing_images}")

if missing_images > 0:
    print("\n⚠️ Some images are missing!")
    print("Make sure the images are in the correct location:")
    print("  evidence_review_system/")
    print("  └── images/")
    print("      └── test/")
    print("          ├── case_001/")
    print("          ├── case_003/")
    print("          └── ...")
else:
    print("\n✓ All images found!")
