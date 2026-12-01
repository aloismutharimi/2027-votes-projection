import pdfplumber
import pandas as pd
import re

def extract_pdf(pdf_path, year):
    print(f"\n📄 Extracting {year} data from {pdf_path}...")
    all_rows = []
    
    with pdfplumber.open(pdf_path) as pdf:
        for page_num, page in enumerate(pdf.pages):
            tables = page.extract_tables()
            
            for table in tables:
                for row in table:
                    # Skip empty rows
                    if not row or len(row) < 4:
                        continue
                    
                    # Skip headers (we identify them by checking if the first cell is text)
                    first_cell = str(row[0]).strip().upper()
                    if "COUNTY" in first_cell or not first_cell.isdigit():
                        continue
                    
                    try:
                        # 1. Standardize the columns based on your screenshots
                        county_code = str(row[0]).strip().zfill(3)
                        county_name = str(row[1]).strip().upper()
                        const_code = str(row[2]).strip().zfill(3)
                        const_name = str(row[3]).strip().upper()
                        
                        # 2. Extract Voters (Column 4 for 2022, Column 4 for 2017)
                        voters_str = str(row[4]).replace(",", "").strip()
                        voters = int(voters_str) if voters_str.isdigit() else 0
                        
                        # 3. Extract Polling Stations (Only exists in 2017, Column 5)
                        stations = 0
                        if year == "2017" and len(row) >= 6:
                            stations_str = str(row[5]).replace(",", "").strip()
                            stations = int(stations_str) if stations_str.isdigit() else 0
                        
                        row_dict = {
                            "COUNTY_CODE": county_code,
                            "COUNTY_NAME": county_name,
                            "CONST_CODE": const_code,
                            "CONSTITUENCY_NAME": const_name,
                            f"VOTERS_{year}": voters
                        }
                        
                        if year == "2017":
                            row_dict["POLLING_STATIONS_2017"] = stations
                            
                        all_rows.append(row_dict)
                        
                    except Exception as e:
                        print(f"⚠️ Skipped row on page {page_num+1}: {row} | Error: {e}")
                        continue

    df = pd.DataFrame(all_rows)
    # Drop duplicates just in case of page overlaps
    df = df.drop_duplicates(subset=["COUNTY_CODE", "CONST_CODE"])
    print(f"✅ Extracted {len(df)} rows for {year}.")
    return df

def build_master_dataset():
    # 1. Extract both years
    df_2017 = extract_pdf("2017_voters.pdf", "2017")
    df_2022 = extract_pdf("2022_voters.pdf", "2022")

    # 2. Merge the datasets on the Constituency Code (safest way to match)
    print("\n🔗 Merging 2017 and 2022 data...")
    merged = pd.merge(
        df_2017, 
        df_2022[["CONST_CODE", "VOTERS_2022"]], 
        on="CONST_CODE", 
        how="outer" # Outer join ensures we don't lose any constituencies
    )

     # Filter out Diaspora and Prisons
    print("🧹 Removing Diaspora and Prisons...")
    merged = merged[~merged["CONSTITUENCY_NAME"].isin(["DIASPORA", "PRISONS"])]

    # 3. Handle missing values (in case a constituency exists in one year but not the other)
    merged["VOTERS_2017"] = merged["VOTERS_2017"].fillna(0).astype(int)
    merged["VOTERS_2022"] = merged["VOTERS_2022"].fillna(0).astype(int)

    # 4. Calculate Growth Rate (2017 to 2022)
    # We handle division by zero by adding a tiny amount to the denominator
    merged["GROWTH_RATE_5YR"] = (merged["VOTERS_2022"] - merged["VOTERS_2017"]) / (merged["VOTERS_2017"] + 1)
    
    # Cap extreme growth rates to avoid crazy projections (e.g., new constituencies)
    merged["GROWTH_RATE_5YR"] = merged["GROWTH_RATE_5YR"].clip(lower=-0.1, upper=1.0)

    # 5. Project 2027
    # Formula: 2022 Voters * (1 + Growth Rate)
    merged["PROJECTED_2027"] = (merged["VOTERS_2022"] * (1 + merged["GROWTH_RATE_5YR"])).round().astype(int)

    # 6. Calculate Voters per Polling Station (only for 2017, but useful metric)
    if "POLLING_STATIONS_2017" in merged.columns:
        merged["VOTERS_PER_STATION_2017"] = (merged["VOTERS_2017"] / merged["POLLING_STATIONS_2017"].replace(0, 1)).round(1)

    # 7. Reorder columns for the final dashboard
    final_cols = [
        "COUNTY_CODE", "COUNTY_NAME", "CONST_CODE", "CONSTITUENCY_NAME", 
        "VOTERS_2017", "VOTERS_2022", "PROJECTED_2027", "GROWTH_RATE_5YR",
        "POLLING_STATIONS_2017", "VOTERS_PER_STATION_2017"
    ]
    merged = merged[final_cols]
    
    # Sort by County and Constituency code
    merged = merged.sort_values(["COUNTY_CODE", "CONST_CODE"])

    # 8. Save to CSV
    merged.to_csv("voters_master.csv", index=False)
    print(f"\n🎉 Master dataset saved to 'voters_master.csv' with {len(merged)} constituencies.")
    print("\nPreview of the first 5 rows:")
    print(merged.head())

if __name__ == "__main__":
    build_master_dataset()