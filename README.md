# Barcelona Housing & Rental Yield Analyzer

A Streamlit web app that uses machine learning to predict the fair nightly price of a Barcelona Airbnb listing, tells you whether a listing is a good deal or overpriced, and compares short-term (Airbnb) income with a long-term lease (Idealista) for the same flat.

EADA BBAI (Business Administration & Artificial Intelligence) — AI coding group project, class G1, 2026.

📊 **Presentation slides:** [docs/presentation.pdf](docs/presentation.pdf)

<!-- SCREENSHOT: save a screenshot of the main page as docs/screenshots/main_page.png, then remove these comment marks:
![Main page](docs/screenshots/main_page.png)
-->

## The problem

Barcelona rents keep rising (the city's average rent went from about €919/month in 2021 to €1,139 in 2026), but it's hard to tell whether a specific price is fair. The app answers two questions:

- **Renters and visitors:** is this Airbnb listing fairly priced for its district, size and amenities?
- **Owners and investors:** for a flat in a given district, does Airbnb earn more than a long-term lease, and what is the gross yield of each?

## Features

| Page | What it does |
|---|---|
| **Price checker** (main page, tab 1) | Enter a flat's district, type, guests, bedrooms, bathrooms, amenities, number of reviews, review score and listing price. The model predicts the fair nightly price and gives a verdict: good deal, fair or overpriced (€10 or more below or above the prediction). |
| **Airbnb vs long-term** (main page, tab 1) | Compares the estimated Airbnb monthly income (adjustable occupancy) with Idealista long-term rent for the same m², shows the gross annual yield of each and the district's rent history since 2021. |
| **CSV batch check** (main page, tab 2) | Upload a CSV of many listings and get a predicted price and verdict for each, with a results download. Try it with [data/sample_listings.csv](data/sample_listings.csv). |
| **District Map** (sidebar) | Map of all listings coloured by price, with district, type and price filters, median price per district, a comparison with Idealista rent and a neighbourhood breakdown. |
| **Seasonality** (sidebar) | Demand through the year from Inside Airbnb's calendar: the share of nights already booked or blocked for each month up to September 2027, per district, and the next 30 days compared with the app's 70% occupancy assumption. Below it, a price comparison across snapshots (city, districts, same listings), which activates when older snapshots are added. |

## How to run

You need Python 3.10 or newer. The cleaned data and the trained model are in the repo, so the app starts directly, without downloading or training anything.

```bash
git clone https://github.com/Wyziix/bcn-housing-analyzer.git
cd bcn-housing-analyzer

python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

streamlit run app.py
```

The app opens in your browser at http://localhost:8501. The District Map and Seasonality pages are in the left sidebar.

**Optional — rebuild everything from the raw data:**

```bash
# 1. Download Barcelona listings.csv.gz (and calendar.csv.gz) from http://insideairbnb.com/get-the-data
#    and save them as data/raw/listings_YYYY_MM.csv.gz and data/raw/calendar_2026_09.csv.gz
python src/clean_airbnb.py      # -> data/airbnb_clean.csv
python src/train_model.py       # -> models/price_model.pkl, metrics.csv, feature_importance.csv
python src/calendar_stats.py    # -> data/calendar_availability.csv
```

Always run commands from the repo root.

## How it works

```
Inside Airbnb listings ──► clean_airbnb.py ──► airbnb_clean.csv ──┬──► train_model.py ──► price_model.pkl ──► app.py
                                                                    ├──► district_stats.py ──► District Map page
                                                                    └──► seasonality.py ──┐
Inside Airbnb calendar ──► calendar_stats.py ──► calendar_availability.csv ───────────────┴──► Seasonality page
Idealista + Ajuntament data ──► market_benchmarks.py ──────────────────────────────────────────► app.py
```

1. **Data cleaning** (`src/clean_airbnb.py`): converts prices from text to numbers, keeps listings between €20 and €600/night, groups 73 neighbourhoods into Barcelona's 10 official districts (the same districts Idealista uses), turns amenities into yes/no columns (AC, wifi, elevator, kitchen), reads bathrooms from text when the number is missing, and fills remaining gaps with the median.
2. **Model training** (`src/train_model.py`): trains Ridge regression, Random Forest and XGBoost on 12 features, tests them on 20% of listings the models never saw, and saves the best one as a scikit-learn Pipeline (preprocessing + model in one file). It trains on the latest snapshot only, so the same flat can't appear in both the training and the test data.
3. **Market benchmarks** (`src/market_benchmarks.py`): Idealista October 2026 rent and sale €/m² per district, and the Ajuntament's average rent history 2021–2026.
4. **App** (`app.py` + `pages/`): a Streamlit interface that loads the model and the benchmarks.

## Data

| Dataset | Source | Coverage |
|---|---|---|
| Airbnb listings | [Inside Airbnb](http://insideairbnb.com/get-the-data), Barcelona (CC BY 4.0) | September 2026 snapshot: 11,965 listings after cleaning, median €184/night |
| Long-term rent and sale prices | Idealista price reports by district, October 2026 (links in `src/market_benchmarks.py`, screenshot of the rent table in [docs/idealista_oct2026_source.png](docs/idealista_oct2026_source.png)) | 10 districts |
| Airbnb availability calendar | [Inside Airbnb](http://insideairbnb.com/get-the-data), Barcelona, scraped 17–18 Sept 2026 | 5.5 million listing-nights, Sept 2026–Sept 2027, summarised per month in `data/calendar_availability.csv` |
| Rent history | [Barcelona Dades, Ajuntament de Barcelona](https://portaldades.ajuntament.barcelona.cat/ca/estadistiques/b37xv8wcjh) (INCASOL rental deposits, CC BY 4.0) | 2021–2026, €/month per district |

## Model results

Test set: 20% of the September 2026 listings (2,393 listings the models never saw during training).

| Model | MAE (€/night) | RMSE (€/night) | R² |
|---|---|---|---|
| Ridge (baseline) | 68.94 | 89.75 | 0.448 |
| **Random Forest (used in the app)** | **55.72** | **77.80** | **0.585** |
| XGBoost | 56.33 | 78.48 | 0.578 |

**In plain words:** on average the predicted price is about €56 away from the real one (the median listing costs €184/night), and the 12 features explain about 59% of the differences in price. The rest comes from things the data doesn't have: size in m², exact street, renovation, view and season. Random Forest and XGBoost perform almost the same; both clearly beat the linear baseline, because prices depend on combinations of features (an extra bedroom is worth more in Eixample than in Nou Barris).

**Top price drivers** (Random Forest feature importance): guests the flat sleeps (42%), number of reviews (22%), review score (7%), bathrooms (7%), beds (5%). Importance shows what the model relies on, not what causes the price: many reviews likely marks busy, professionally run listings.

## Limitations

- **No m² in Airbnb data:** the price model uses guests, bedrooms and bathrooms instead. The m² input only affects the Idealista comparison.
- **Accuracy:** with an average error of about €56/night, the verdict is a guide, not an exact valuation.
- **One price snapshot:** the model and the price comparison use the September 2026 snapshot only. The price-across-snapshots section activates once older snapshots are added to `data/raw/` and `src/clean_airbnb.py` is rerun.
- **Calendar lead-time effect:** months close to the scrape date always look fuller, because bookings arrive over time. Compare months at a similar distance (e.g. summer vs spring 2027, where summer is higher).
- **Occupancy (default 70%) is an assumption**, adjustable in the app. The calendar supports it: about 72% of nights in the 30 days after the scrape were booked or blocked (74% for entire homes). But "blocked" includes nights the host closed, so this is an upper bound on real bookings.
- **Airbnb income is gross:** no platform fees, cleaning, taxes or empty weeks.
- **Regulation:** Barcelona will not renew its ~10,000 tourist-flat licences when they expire in November 2028, so the Airbnb vs long-term comparison describes today's market, not a long-term investment.
- **Rent cap:** Barcelona is a regulated rental zone, so Idealista asking rents may differ from what new contracts can legally charge.
- **Snapshot prices:** Inside Airbnb records the price at the time of each scrape, so price changes between snapshots show a trend, not exact seasonal rates.

## Team

| Member | Role | Main files |
|---|---|---|
| David Barnett Salar | Data cleaning | `src/clean_airbnb.py`, `data/airbnb_clean.csv` |
| Igor Stachowiak | Market benchmarks, district map | `src/market_benchmarks.py`, `src/district_stats.py`, `pages/1_District_Map.py`, `data/idealista_oct2026.csv`, `data/bcn_rent_history.csv` |
| Krzysztof Korolec | Machine learning | `src/train_model.py`, `models/` |
| Linus Dauder Orteu | Streamlit app, batch check | `app.py`, `data/sample_listings.csv` |
| Gleb Kopenkin | Repo lead, code review, QA, seasonality, presentation | repo setup, `src/seasonality.py`, `src/calendar_stats.py`, `pages/2_Seasonality.py`, `README.md`, `CONTRIBUTING.md`, `requirements.txt`, `docs/` |

## How we used AI and GitHub

**AI tools:** the team used Claude, Codex and Gemini. Gleb used Gemini for planning and Claude for repo setup, code review and data checks; Igor's district map was built with Codex and Linus's batch check with Claude (both credited as co-authors in the commits).

**GitHub workflow:** one owner per file; rules, deadlines and a data contract (exact column and function names) in [CONTRIBUTING.md](CONTRIBUTING.md), so code written by five people with different AI tools fits together; feature branches and pull requests reviewed and tested by the repo lead before merging. More than 35 commits from all 5 members and 8 merged pull requests.

**What the AI got wrong, and how we caught it:**

| AI output | How we checked | Result |
|---|---|---|
| Idealista rent €/m² per district | Compared with the Idealista report | Correct |
| Rent change of +5–9% in every district | Same report shows −3.0% to +7.2% | Wrong → replaced |
| 2021–2026 rent history | No source existed | Invented → replaced with Ajuntament data |
| "4.7% vs 6.2% yield" for an Eixample flat | Ran our own code | Wrong → recalculated (3.83% vs 6.80%) |
| Training on several snapshots | The same flat ended up in training and test data | Data leakage → train on latest snapshot only |
| An old file re-uploaded over a fixed one | Code review of every push | The leakage fix had disappeared → restored |
| Commits made by AI agents under their own names | Checked commit authors before merging | Re-credited to the team members, AI kept as co-author |

**Lesson:** AI made us fast, but it presents real and invented data with the same confidence. We verified every dataset against its source and every number by running the code.

## Project structure

```
bcn-housing-analyzer/
├── app.py                      # main Streamlit page (price checker + CSV batch check)
├── pages/
│   ├── 1_District_Map.py
│   └── 2_Seasonality.py
├── src/
│   ├── clean_airbnb.py
│   ├── train_model.py
│   ├── market_benchmarks.py
│   ├── district_stats.py
│   ├── seasonality.py
│   └── calendar_stats.py
├── data/
│   ├── raw/                    # raw Inside Airbnb downloads (gitignored)
│   ├── airbnb_clean.csv
│   ├── idealista_oct2026.csv
│   ├── bcn_rent_history.csv
│   ├── calendar_availability.csv
│   └── sample_listings.csv
├── models/
│   ├── price_model.pkl
│   ├── metrics.csv
│   └── feature_importance.csv
├── docs/
│   ├── presentation.pdf
│   └── idealista_oct2026_source.png
├── CONTRIBUTING.md
└── requirements.txt
```
