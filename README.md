# Loblaw Bio Miraclib Trial

Immune cell count analysis for `cell-count.csv`, stored in SQLite with a
Streamlit dashboard.

Dashboard: https://teikotechnical-spencerdavis.streamlit.app/

## Run it

```
make setup
make pipeline
make dashboard
```

`make pipeline` builds `cell_counts.db` and saves results to `outputs/`.
The dashboard opens at http://localhost:8501.

## Files

- `load_data.py`: creates the database and loads the CSV
- `analysis.py`: queries and statistics for Parts 2-4
- `pipeline.py`: runs the analysis and saves the results
- `dashboard.py`: the dashboard

## Database

```
subjects ---< samples ---< cell_counts
```

- `subjects`: subject_id, project, condition, age, sex, treatment, response
- `samples`: sample_id, subject_id, sample_type, time_from_treatment_start
- `cell_counts`: sample_id, population, count

Patient details repeat on every CSV row, so they live in one table. Counts get
one row per population, which keeps the Part 2 percentages simple.

## Results

**Part 3:** I ran a t-test on each population and multiplied the p-values by 5
since there were five tests. Only CD4 T cells are significant (adjusted
p = 0.025), and the difference is small (30.5% vs 29.9%). Each patient has up
to 3 samples, so the samples are not fully independent.

**Part 4:** For melanoma PBMC samples at time 0 on miraclib:

- Samples per project: prj1 = 384, prj3 = 272
- Subjects by response: yes = 331, no = 325
- Subjects by sex: M = 344, F = 312
- Average B cells, melanoma male responders at time 0: **10206.15**
