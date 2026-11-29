# Barcelona Housing & Rental Yield Analyzer

A Streamlit app that predicts what a Barcelona Airbnb listing should cost per night, says if a listing is overpriced, and compares Airbnb income with a long-term rental for the same flat.

Group project for the AI coding course, EADA BBAI, class G1, 2026.

Presentation slides: [docs/presentation.pdf](docs/presentation.pdf)

## Why

Rent in Barcelona went from about €919 a month in 2021 to €1,139 in 2026, but it's hard to know if a specific price is fair. The app is for two kinds of users:

- someone looking at an Airbnb listing who wants to know if the price makes sense
- an owner deciding between Airbnb and a normal long-term lease

## What the app does

- **Price checker** (main page): enter the district, type of listing, guests, bedrooms, bathrooms, amenities, reviews and the listing price. The model predicts a fair price. If the listing is €10 or more above it, it's marked overpriced; €10 or more below, a good deal.
- **Airbnb vs long-term** (main page): estimated monthly Airbnb income next to the Idealista long-term rent for the same size, with the gross yield of each and the district's rent since 2021.
- **CSV check** (main page, second tab): upload a file with many listings and get a price and verdict for each one. Example file: [data/sample_listings.csv](data/sample_listings.csv).
- **District Map** (sidebar): every listing on a map, coloured by price, with filters and a table per district and neighbourhood.
- **Seasonality** (sidebar): how full the calendar is for each month until September 2027. Below it there is a price comparison between snapshots, which needs older data to show anything (see Limitations).

## How to run

You need Python 3.10 or newer. The data and the trained model are already in the repo, so there's nothing to download or train.

```bash
git clone https://github.com/Wyziix/bcn-housing-analyzer.git
cd bcn-housing-analyzer
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

On Windows, if `python3` or the activate step doesn't work, run `py -m pip install -r requirements.txt` and then `py -m streamlit run app.py`.

The app opens at http://localhost:8501. The map and seasonality pages are in the sidebar.

To rebuild everything from the raw data, download Barcelona's `listings.csv.gz` and `calendar.csv.gz` from [Inside Airbnb](http://insideairbnb.com/get-the-data), save them in `data/raw/` as `listings_2026_09.csv.gz` and `calendar_2026_09.csv.gz`, and run from the repo root:

```bash
python src/clean_airbnb.py      # cleans the listings
python src/train_model.py       # trains and saves the model
python src/calendar_stats.py    # summarises the calendar
```

## How it works

1. `src/clean_airbnb.py` turns prices into numbers, keeps listings between €20 and €600 a night, groups the 73 neighbourhoods into Barcelona's 10 districts, turns amenities into yes/no columns and fills missing values with the median.
2. `src/train_model.py` trains three models on 12 features and keeps the best one. It tests on 20% of the listings that the model never saw.
3. `src/market_benchmarks.py` holds the Idealista prices per district and the city's rent history.
4. `app.py` and the files in `pages/` are the Streamlit app.

## Data

- **Airbnb listings:** [Inside Airbnb](http://insideairbnb.com/get-the-data), Barcelona, September 2026. 11,965 listings after cleaning, median price €184 a night.
- **Airbnb calendar:** same source and scrape. Availability of every listing for each night from September 2026 to September 2027, summarised by month in `data/calendar_availability.csv`.
- **Long-term rent and sale prices:** Idealista reports by district, October 2026. Links are in `src/market_benchmarks.py`; a screenshot of the rent table is in [docs/idealista_oct2026_source.png](docs/idealista_oct2026_source.png).
- **Rent history 2021–2026:** [Barcelona Dades, Ajuntament de Barcelona](https://portaldades.ajuntament.barcelona.cat/ca/estadistiques/b37xv8wcjh), average monthly rent per district from INCASOL deposits.

## Results

Tested on 2,393 listings the models didn't see during training.

| Model | Average error (€/night) | RMSE (€/night) | R² |
|---|---|---|---|
| Ridge regression | 68.94 | 89.75 | 0.448 |
| Random Forest (used in the app) | 55.72 | 77.80 | 0.585 |
| XGBoost | 56.33 | 78.48 | 0.578 |

On average the prediction is about €56 off, for a median price of €184. The model explains about 59% of the differences in price. The rest depends on things the data doesn't include, like the size in m², the exact street, renovation or views. Random Forest and XGBoost are almost the same, and both beat the simple linear model.

What matters most for the price: how many guests the flat sleeps (42%), number of reviews (22%), review score (7%), bathrooms (7%) and beds (5%). The number of reviews probably stands for professional hosts with busy listings rather than causing a higher price.

## Limitations

- Airbnb data has no size in m², so the model uses guests, bedrooms and bathrooms. The m² input only changes the Idealista comparison.
- An average error of €56 means the verdict is a guide, not an exact valuation.
- The 70% occupancy is an assumption you can change in the app. The calendar shows about 72% of nights booked or blocked in the 30 days after the scrape, but "blocked" also includes nights the host closed.
- Airbnb income is before fees, cleaning, taxes and empty weeks.
- Barcelona won't renew its ~10,000 tourist-flat licences after November 2028, so the Airbnb vs long-term comparison only describes the current market.
- Barcelona caps rents, so Idealista asking prices can differ from what a new contract can legally charge.
- We only have one price snapshot (September 2026), so the price comparison on the Seasonality page is empty until older snapshots are added. In the calendar, months close to the scrape date always look fuller because bookings come in over time.

## Team

| Member | Did | Files |
|---|---|---|
| David Barnett Salar | Data cleaning | `src/clean_airbnb.py`, `data/airbnb_clean.csv` |
| Igor Stachowiak | Idealista and rent data, district map | `src/market_benchmarks.py`, `src/district_stats.py`, `pages/1_District_Map.py` |
| Krzysztof Korolec | Models | `src/train_model.py`, `models/` |
| Linus Dauder Orteu | Main app, CSV check | `app.py`, `data/sample_listings.csv` |
| Gleb Kopenkin | Repo, code review, testing, seasonality, slides | `src/seasonality.py`, `src/calendar_stats.py`, `pages/2_Seasonality.py`, `README.md`, `CONTRIBUTING.md` |

## AI and GitHub

We used Claude, Codex and Gemini. Gleb used Gemini to plan and Claude to set up the repo, review code and check data. Igor built the map with Codex and Linus built the CSV check with Claude; both are listed as co-authors in the commits.

Each file had one owner. `CONTRIBUTING.md` fixed the column and function names so code from five people and different AI tools would fit together. Changes went through branches and pull requests, and Gleb tested each one before merging.

The AI got several things wrong, so we checked everything:

| What the AI gave us | How we checked | Result |
|---|---|---|
| Idealista rent per district | Compared with the Idealista report | Correct |
| Rent up 5–9% in every district | The report says −3.0% to +7.2% | Wrong, replaced |
| Rent history 2021–2026 | Couldn't find a source | Made up, replaced with Ajuntament data |
| "4.7% vs 6.2% yield" for an Eixample flat | Ran our own code | Wrong, it's 3.83% vs 6.80% |
| Training on several snapshots | Same flat in training and test data | Leakage, fixed |
| An old file uploaded over a fixed one | Reviewed every push | Fix was lost, restored it |
| Commits saved under the AI's name | Checked authors before merging | Credited to the right person |

## Files

```
app.py                     main page
pages/                     District Map and Seasonality pages
src/                       cleaning, training, benchmarks, map and seasonality code
data/                      clean data, Idealista prices, rent history, calendar summary, sample CSV
models/                    trained model, results, feature importance
docs/                      slides and the Idealista screenshot
```
