# Data Science — Bakas Motor

**Capstone Project Asah 2026 | Team A26-CS209**

The Data Science division supports the development of an inventory management and business analytics system for Bakas Motor. The work focuses on inventory data preparation, exploratory analysis, stock movement analysis, restock recommendations, and dashboard development.

## 1. Project Overview

The Data Science division consists of two main work areas:

- **Data Analysis — Adelia:** Synthetic dataset preparation, data wrangling, exploratory data analysis, inventory analytics, and rule-based restock recommendations.
- **Dashboard — Della:** Business analytics dashboard development using Streamlit, PostgreSQL integration, and inventory monitoring.

Both components support inventory management while maintaining separate data processing and application responsibilities.

## 2. Dataset Overview

Data Analysis uses Synthetic Dataset V2, prepared for development, analysis, and demonstration purposes.

| Description | Total |
|---|---:|
| Sparepart items (SKU) | 104 |
| Transactions | 2,632 |
| Product categories | 4 |
| Observation period | 60 days |
| Observation dates | 25 September–23 November 2026 |
| Total quantity IN | 2,949 |
| Total quantity OUT | 2,629 |

The dataset covers four product categories:

- Engine Oil
- Brake Pads
- Tires
- Batteries

The dataset is synthetic and does not represent actual confidential transaction records from the business partner.

## 3. Data Analysis Workflow

The Data Analysis process includes:

1. **Data Generation:** Preparing synthetic master item, inventory summary, and transaction datasets.
2. **Data Validation and Wrangling:** Checking missing values, duplicate records, and data consistency.
3. **Exploratory Data Analysis:** Exploring inventory distribution and transaction movements.
4. **Inventory Analytics:** Analyzing current stock, daily outflow, and inventory conditions.
5. **Movement Classification:** Categorizing spareparts into Fast-Moving and Slow-Moving.
6. **Restock Recommendation:** Calculating recommended order quantities, estimated costs, and urgency levels.
7. **Data Visualization:** Producing charts to support inventory analysis.

## 4. Data Analysis Results

Based on Synthetic Dataset V2:

| Indicator | Result |
|---|---:|
| Fast-Moving items | 53 SKU |
| Slow-Moving items | 51 SKU |
| Items requiring restock | 11 SKU |
| Safe stock items | 93 SKU |
| Average supplier lead time | 0.52 days |
| Estimated restock cost | Rp12,603,000 |

The movement classification uses the median (Q50) of total outgoing quantities during the observation period.

The restock recommendation uses inventory thresholds, stock capacity, item movement, and supplier lead time as supporting information.

The recommendation is rule-based and does not represent an automated purchase order or machine learning demand forecast.

## 5. Dashboard Analytics

The Dashboard component provides business analytics and inventory monitoring through Streamlit.

**Technology:**
- Python
- Streamlit
- Pandas
- NumPy
- PostgreSQL (Neon)
- Psycopg 3

The dashboard retrieves operational inventory data directly from PostgreSQL using a read-only connection.

Its main features include:

- Inventory overview and stock monitoring.
- Fast-Moving and Slow-Moving classification.
- Restock recommendations.
- Inventory financial indicators.
- Item search and filtering.
- Data refresh and loading metadata.

The dashboard uses PostgreSQL as its operational data source. Synthetic CSV datasets are retained for development, demonstration, analysis, and validation.

## 6. Project Structure

```text
data-science/
│
├── dashboard/                 # Streamlit dashboard (Della)
│
├── data/
│   ├── synthetic/             # Synthetic Dataset V2
│   └── processed/             # Processed analytical datasets
│
├── notebooks/
│   ├── 01_eda_calibrated_inventory.ipynb
│   └── 02_data_wrangling.ipynb
│
├── scripts/
│   ├── generate_data.py
│   ├── analyze_inventory.py
│   ├── restock_recommender.py
│   └── visualize_eda.py
│
├── docs/
│   ├── data_dictionary.md
│   └── database_mapping.md
│
├── reports/
│   └── figures/               # EDA visualizations
│
└── README.md
```

## 7. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data processing and application development |
| Pandas | Data manipulation and analysis |
| NumPy | Numerical operations |
| Jupyter Notebook | Exploratory data analysis |
| Matplotlib | Data visualization |
| Streamlit | Dashboard development |
| PostgreSQL | Operational database |
| Psycopg 3 | PostgreSQL connectivity |

## 8. Installation and Usage

Run commands from the `data-science/` directory.

### Data Analysis

Install the required dependencies:

```bash
python -m pip install -r requirements.txt
```

Run inventory analysis:

```bash
python scripts/analyze_inventory.py
```

Generate restock recommendations:

```bash
python scripts/restock_recommender.py
```

Generate EDA visualizations:

```bash
python scripts/visualize_eda.py
```

The resulting analytical CSV files are stored in `data/processed/`, while visualizations are stored in `reports/figures/`.

### Dashboard

Dashboard setup uses the Conda environment and database configuration documented in the dashboard documentation.

The database connection must be configured using an approved read-only credential. Never upload `.env` files or actual database credentials to GitHub.

## 9. Documentation

Additional documentation is available in the `docs/` directory:

- `data_dictionary.md` — Dataset fields and descriptions.
- `database_mapping.md` — Mapping between analytical datasets and the PostgreSQL database structure.

The `notebooks/` directory contains the data analysis process, while `reports/figures/` contains the generated visualizations.

## 10. Limitations

- The synthetic dataset is intended for development and demonstration.
- The observation period covers 60 simulated days.
- Movement classification is based on historical outgoing quantities.
- Restock recommendations use predefined inventory rules.
- Actual operational results may differ from synthetic analysis.
- The dashboard and Data Analysis components may produce different financial estimates because they use their respective data sources and analytical implementations.

---

**Bakas Motor — Data Science Division** 
**Team A26-CS209 | Asah 2026**