# 🗳️ Kenya Voter Projection Dashboard (2017 - 2027)

An interactive, data-driven GIS dashboard built with Streamlit and Plotly. This tool visualizes historical voter registration data for Kenya's 290 constituencies and projects 2027 voter numbers based on the 5-year growth rate between 2017 and 2022.

## 🚀 Live Demo
👉 **[Click here to view the Kenya Voter Projection Dashboard.](https://your-app-link-here.streamlit.app)** *(Replace with your actual deployment link)*

## 🎯 The Business Value
Political strategists, NGOs, and media houses need to know where voters are and where they are moving. This tool provides:
1. **Historical Context:** A side-by-side comparison of actual registered voters in 2017 and 2022.
2. **Predictive Analytics:** A 2027 projection model calculated using the constituency-level growth rate.
3. **Geospatial Insights:** An interactive map showing voter density hotspots across Kenya.
4. **Drill-Down Capabilities:** Filter by specific counties and view the top 10 constituencies by voter volume.

## 📊 Data Sources & Methodology
- **2017 & 2022 Actuals:** Extracted directly from IEBC (Independent Electoral and Boundaries Commission) official PDF reports.
- **GeoJSON Boundaries:** 290 constituency boundaries sourced from open-source election data.
- **Projection Formula:** 
  `Projected 2027 = 2022 Voters * (1 + ((2022 Voters - 2017 Voters) / 2017 Voters))`
  *(Note: Diaspora and Prisons voting blocs were excluded to maintain geographical mapping accuracy).*

## 🛠️ How to Run Locally
1. Clone the repository:
   ```bash
   git clone https://github.com/YOUR-USERNAME/kenya-voter-projection.git
   cd kenya-voter-projection
   ```
2. Install dependencies:
    ```bash
    python -m pip install streamlit pandas plotly requests pdfplumber
    ```
3. Run the data pipeline (if you want to re-extract the PDFs):
    ```bash
    python -m streamlit run app.py
    ```