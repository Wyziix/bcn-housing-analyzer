# How we work

## Rules

1. **Never push to `main`.** Make your own branch and open a pull request:
   - #1 `feat/data-cleaning`
   - #2 `feat/benchmarks`
   - #3 `feat/ml-model`
   - #4 `feat/streamlit-ui`
2. **Only edit the files you own** (table in README). Need a change in someone else's file? Tell them.
3. **Run everything from the repo root.** Use relative paths like `data/airbnb_clean.csv`. No `C:/Users/...`.
4. **Don't commit big files.** Raw `.csv.gz` stays in `data/raw/` (gitignored). GitHub rejects files over 100 MB.
5. **Understand every line you push.** Jordi will ask each of us about our own code.

```bash
git clone https://github.com/Wyziix/bcn-housing-analyzer.git
cd bcn-housing-analyzer
git checkout -b feat/your-branch
# ... work ...
git add <your files>
git commit -m "Short description"
git push -u origin feat/your-branch
# then open a Pull Request on GitHub
```

## Deadlines

| When | What |
|---|---|
| Sat 14 Nov, 15:00 | Push whatever you have, even if it's broken |
| Sat 14 Nov, 20:00 | Your file runs, PR open |
| Sun 15 Nov, 12:00 | Call: everyone explains their code to the group |
| Sun 15 Nov, 19:00 | Full rehearsal with live demo |
| Mon 16 Nov, 09:00 | Presentation, room A73 |
| Mon 30 Nov | Final version + README |

## Data contract (do not rename these)

**#1 → `data/airbnb_clean.csv`** must contain at least:

`district, room_type, accommodates, bedrooms, beds, bathrooms, review_scores_rating, number_of_reviews, has_ac, has_wifi, has_elevator, has_kitchen, price, snapshot, id`

- `district` = Inside Airbnb `neighbourhood_group_cleansed` (the 10 official districts, e.g. `Eixample`, `Sant Martí`).
- `snapshot` = file name like `listings_2026_09` so #3 can pick the latest one.
- `price` = float in €/night.

**#2 → `src/market_benchmarks.py`** must expose:

```python
compare_airbnb_vs_idealista(district, sqm, predicted_nightly_price, occupancy_rate=0.70) -> dict
get_district_history(district) -> pd.DataFrame
```

District names must match #1's spelling exactly.

**#3 → `models/price_model.pkl`** = a scikit-learn `Pipeline` that takes a DataFrame with the 12 feature columns above (no `price`) and returns €/night.

**#4 → `app.py`** imports #2's functions and loads #3's pickle with `joblib.load`.

