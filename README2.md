# Country Data Dashboard

A Streamlit dashboard for the existing country dataset and saved K-Means results.

## Files

- `app.py` — Streamlit dashboard.
- `dashboard_data.csv` — dataset exported from the provided `dashboard_data(1).xls` file.
- `requirements.txt` — required Python packages.

## Run on Windows with Anaconda

1. Open Anaconda Prompt.
2. Change to the project folder:

   ```bash
   cd path\to\country_dashboard
   ```

3. (Recommended) Create and activate an environment:

   ```bash
   conda create -n country-dashboard python=3.11 -y
   conda activate country-dashboard
   ```

4. Install the packages:

   ```bash
   pip install -r requirements.txt
   ```

5. Start the dashboard:

   ```bash
   streamlit run app.py
   ```

Streamlit will open the dashboard in your browser. If it does not, open the local URL printed in the terminal (usually `http://localhost:8501`).

## Notes

- The app loads `dashboard_data.csv` from the same folder as `app.py`.
- It uses the existing `Cluster` column and does not train a new model.
- The Silhouette Score shown is the saved project result: `0.607069077060202` (displayed rounded to `0.6071`).
- The map uses country names. Plotly may not recognize every territory or non-standard country name in the source dataset.
