# Day 1 Complete — SQL Data Layer

## What was done

1. **Project structure** created: `sql/`, `python/`, `data/`
2. **6 core CSVs** imported into SQLite (`data/olist_analytics.db`)
3. **`sales_fact` view** built (delivered orders only, line-item grain)
4. **12 analytics queries** saved in `sql/03_analytics_queries.sql`
5. **Exports** generated for Day 2 Python work

## How to re-run Day 1

```powershell
cd c:\Users\Lenovo\ecommerce
python -m pip install -r requirements.txt
python python/setup_database.py
```

## Outputs

| File | Purpose |
|------|---------|
| `data/olist_analytics.db` | SQLite database with all tables + `sales_fact` view |
| `data/daily_sales.csv` | Daily revenue series → **Day 2 forecasting input** |
| `data/exports/monthly_revenue.csv` | Monthly trend |
| `data/exports/revenue_by_category.csv` | Category breakdown |
| `data/exports/revenue_by_state.csv` | Regional breakdown |

## Key numbers (validation)

- **sales_fact rows:** 110,197 (delivered line items)
- **Date range:** 2016-09-15 → 2018-08-29
- **Total delivered revenue:** R$ 13,221,498.11

## SQL files

| File | Content |
|------|---------|
| `sql/01_import_schema.sql` | Row-count validation queries |
| `sql/02_sales_fact.sql` | Main analytical view |
| `sql/03_analytics_queries.sql` | 12 business queries |

## Open in DB Browser for SQLite

1. Install [DB Browser for SQLite](https://sqlitebrowser.org/)
2. Open `data/olist_analytics.db`
3. Browse **Views → sales_fact**
4. Run queries from `sql/03_analytics_queries.sql`

## Next: Day 2

Use `data/daily_sales.csv` in a Python notebook for EDA and train/test split.
