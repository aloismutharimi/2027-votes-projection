import pandas as pd

def extract_insights():
    # Load the clean dataset
    df = pd.read_csv("data/voters_master.csv")

    print("=" * 60)
    print(" 📊 KENYA VOTER DATA — VERIFIED INSIGHTS 📊 ".center(60))
    print("=" * 60)

    # 1. National Totals
    total_2017 = df["VOTERS_2017"].sum()
    total_2022 = df["VOTERS_2022"].sum()
    total_2027 = df["PROJECTED_2027"].sum()
    
    print("\n1. NATIONAL ELECTORATE")
    print(f"2017 Actuals     : {total_2017:,}")
    print(f"2022 Actuals     : {total_2022:,}")
    print(f"2027 Projections : {total_2027:,}")
    print(f"5-Year Growth    : {((total_2022 - total_2017) / total_2017) * 100:.2f}%")

    # 2. Top 5 Fastest Growing Constituencies (by %)
    # We calculate the exact percentage growth first
    df["GROWTH_PCT"] = ((df["VOTERS_2022"] - df["VOTERS_2017"]) / df["VOTERS_2017"]) * 100
    # Filter out constituencies that had 0 voters in 2017 to avoid division by zero artifacts
    df_growth = df[df["VOTERS_2017"] > 5000] 
    
    top_growing = df_growth.nlargest(5, "GROWTH_PCT")[["CONSTITUENCY_NAME", "COUNTY_NAME", "VOTERS_2017", "VOTERS_2022", "GROWTH_PCT"]]
    
    print("\n2. FASTEST GROWING CONSTITUENCIES (2017 -> 2022)")
    for _, row in top_growing.iterrows():
        print(f"{row['CONSTITUENCY_NAME']} ({row['COUNTY_NAME']}): {row['VOTERS_2017']:,} -> {row['VOTERS_2022']:,} (+{row['GROWTH_PCT']:.1f}%)")

    # 3. Constituencies that SHRANK (Lost Voters)
    shrinking = df[df["VOTERS_2022"] < df["VOTERS_2017"]]
    shrinking = shrinking.sort_values("VOTERS_2022", ascending=True)
    
    print(f"\n3. CONSTITUENCIES THAT LOST VOTERS (Total: {len(shrinking)})")
    for _, row in shrinking.head(5).iterrows():
        loss = row["VOTERS_2017"] - row["VOTERS_2022"]
        print(f"{row['CONSTITUENCY_NAME']} ({row['COUNTY_NAME']}): Lost {loss:,} voters")

    # 4. The "Heavyweights" of 2022 and 2027
    top_2022 = df.nlargest(5, "VOTERS_2022")[["CONSTITUENCY_NAME", "COUNTY_NAME", "VOTERS_2022"]]
    top_2027 = df.nlargest(5, "PROJECTED_2027")[["CONSTITUENCY_NAME", "COUNTY_NAME", "PROJECTED_2027"]]

    print("\n4. THE HEAVYWEIGHTS (Top 5 by Voter Volume)")
    print("--- 2022 Actuals ---")
    for _, row in top_2022.iterrows():
        print(f"{row['CONSTITUENCY_NAME']} ({row['COUNTY_NAME']}): {row['VOTERS_2022']:,}")
        
    print("\n--- 2027 Projections ---")
    for _, row in top_2027.iterrows():
        print(f"{row['CONSTITUENCY_NAME']} ({row['COUNTY_NAME']}): {row['PROJECTED_2027']:,}")

    print("\n" + "=" * 60)

if __name__ == "__main__":
    extract_insights()