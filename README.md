Netflix Movies and TV Shows -- Exploratory Data Analysis
Project Overview
This project performs Exploratory Data Analysis (EDA) on the Netflix
Movies and TV Shows dataset from Kaggle. It uses Python to inspect,
clean, analyze, and visualize information about titles available in the
dataset.

The goal is to discover patterns in Netflix's content catalogue,
including content type, release years, countries, genres, ratings, movie
durations, TV show seasons, and the dates titles were added to Netflix.
Note: This is an analysis of the supplied dataset snapshot. It
does not measure current Netflix availability, audience views, or
popularity.

Dataset
- Dataset: Netflix Movies and TV Shows (netflix_titles.csv)
- Original source: Kaggle -- Netflix Movies and TV
  Shows
- Rows: 8,807
- Columns: 12
Dataset columns
  Column           Description
  show_id        Unique identifier for a title
type           Movie or TV Show
title          Title name
director       Director or directors
cast           Cast members
country        Country or countries associated with the title
date_added     Date the title was added to Netflix
release_year   Original release year
rating         Content rating
duration       Movie runtime or number of TV show seasons
listed_in      Genres/categories
description    Short description of the title

Technologies Used
- Python
- NumPy
- Pandas
- Matplotlib
- Seaborn
- Regular Expressions (re)
- collections.Counter

Project Features
1. Dataset inspection
- Load the CSV dataset.
- Inspect rows, columns, data types, and descriptive statistics.
- Check missing values and duplicate records.

2. Data cleaning and preparation
- Remove duplicate rows.
- Correct duration values mistakenly stored in the rating column.
- Fill missing categorical values with Unknown.
- Convert date_added to a datetime value.
- Extract the year, month number, and month name from the date.
- Create additional analysis columns, including primary country,
  release decade, movie duration, and TV show seasons.

3. Content analysis
- Compare Movies and TV Shows.
- Analyze country information.
- Explore release-year and decade trends.
- Analyze when titles were added to Netflix.
- Examine genre and content-rating distributions.
- Explore movie durations and TV show seasons.
- Identify frequently listed directors and actors.
- Analyze common words in title descriptions.
Visualizations
The script saves generated charts as PNG files in the visualizations/
folder. Depending on the available data, charts can include:
- Missing values
- Movies vs TV Shows
- Content distribution
- Top countries
- Top release years
- Content by release year and decade
- Content added by year and month
- Year-month heatmap
- Top genres
- Content ratings and ratings by content type
- Movie duration distribution
- TV show season distribution
- Top directors and actors
- Common words in descriptions
Some charts are skipped automatically when the required data is empty or
unavailable.

Project Structure

Netflix_Data_Analysis/
│
├── netflix_analysis.py
├── netflix_titles.csv
├── requirements.txt
├── README.md
│
├── visualizations/
│   └── Generated PNG charts
│
└── outputs/
    ├── netflix_cleaned.csv
    └── eda_summary.txt
The visualizations/ and outputs/ folders are created automatically
when the script runs.
Installation and Setup
1. Clone or download the project
Place the project files in one folder. Make sure netflix_titles.csv is
in the same folder as netflix_analysis.py.
2. Create a virtual environment (recommended)
python -m venv .venv
Activate it on Windows:
.venv\Scripts\activate
3. Install dependencies
pip install -r requirements.txt
4. Run the analysis
python netflix_analysis.py

After successful execution:
- PNG charts will be saved in visualizations/.
- The cleaned dataset will be saved as outputs/netflix_cleaned.csv.
- A text summary will be saved as outputs/eda_summary.txt.
Requirements
The requirements.txt file contains:
numpy
pandas>=2.0
matplotlib
seaborn

Important Analysis Notes and Limitations
- Some titles are associated with multiple countries, genres,
  directors, or cast members. These values may be stored as
  comma-separated lists.
- The primary_country column uses only the first country listed. It
  is a simplified field for analysis and does not represent every
  country associated with a title.
- Missing categorical values are labelled Unknown; this does not
  mean the original information was actually unknown.
- release_year and date_added represent different events: when a
  title was released and when it was added to Netflix.
- The dataset is a snapshot and should not be treated as a live
  catalogue.
- Common-word analysis is a simple text-frequency exercise, not a
  complete natural-language-processing model.

Author

D.reddy vaishnavi


B.Tech -- Computer Science and Engineering

License and Dataset Attribution

This project is intended for learning and educational purposes. Refer to
the original Kaggle dataset page for its source and applicable dataset
terms.
