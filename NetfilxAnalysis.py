import os
import re
from collections import Counter
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

DATA_FILE = "netflix_titles.csv"

VIS_DIR = "visualizations"
OUT_DIR = "outputs"

DPI = 300

# Set True if you also want graphs to pop up on screen
SHOW_PLOTS = False

# Create folders before saving anything
os.makedirs(VIS_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)

# Set graph style
sns.set_theme(style="whitegrid")

# Function to save every graph
def save_graph(filename):

    plt.tight_layout()

    file_path = os.path.join(VIS_DIR, filename)

    # Always save first
    plt.savefig(
        file_path,
        dpi=DPI,
        bbox_inches="tight"
    )

    print("Graph saved:", file_path)

    if SHOW_PLOTS:
        plt.show()

    plt.close("all")

# Function to safely get the most common value
def safe_mode(series):

    mode_values = series.dropna().mode()

    if not mode_values.empty:
        return mode_values.iloc[0]

    return "N/A"

if not os.path.exists(DATA_FILE):
    raise FileNotFoundError(
        f"Dataset not found: {DATA_FILE}. "
        "Place netflix_titles.csv in the project folder."
    )
df = pd.read_csv(DATA_FILE)
print("\n DATASET LOADED ")
print("Dataset Shape:", df.shape)
print("\nFirst 5 Rows:")
print(df.head())
print("\nLast 5 Rows:")
print(df.tail())
print("\nColumn Names:")
print(df.columns.tolist())
print("\nDataset Information:")
df.info()
print("\nStatistical Summary:")
print(df.describe(include="all"))
# Check required columns
required_columns = [
    "show_id",
    "type",
    "title",
    "director",
    "cast",
    "country",
    "date_added",
    "release_year",
    "rating",
    "duration",
    "listed_in",
    "description"
]

missing_columns = [
    column for column in required_columns
    if column not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Dataset is missing these columns: {missing_columns}"
    )

print("\n DATA QUALITY ANALYSIS")

# Missing values
missing_values = df.isnull().sum()
missing_percentage = (
    df.isnull().sum() / len(df) * 100
)
missing_table = pd.DataFrame({
    "Missing Values": missing_values,
    "Percentage": missing_percentage
})

print("\nMissing Values:")
print(missing_table[missing_table["Missing Values"] > 0])
# Duplicate rows
duplicates = df.duplicated().sum()
print("\nDuplicate Rows:", duplicates)

# Data types
print("\nData Types:")
print(df.dtypes)

# Missing values graph
missing_data = df.isnull().sum()
missing_data = missing_data[missing_data > 0]

if not missing_data.empty:

    missing_data.sort_values().plot(
        kind="bar",
        figsize=(9, 5)
    )

    plt.title("Missing Values in Netflix Dataset")
    plt.xlabel("Columns")
    plt.ylabel("Number of Missing Values")
    plt.xticks(rotation=45)

    save_graph("missing_values.png")

else:
    print("No missing values found. Missing-values graph skipped.")
print("\n DATA CLEANING ")
# Remove duplicate rows
df = df.drop_duplicates().copy()
# Correct rating values that actually belong to duration
# Example: "74 min" should be in duration, not rating
duration_error = df["rating"].astype(str).str.contains(
    r"^\d+\s+min$",
    na=False
)
df.loc[duration_error, "duration"] = df.loc[
    duration_error, "rating"
]
df.loc[duration_error, "rating"] = np.nan
# Fill missing categorical values
columns_to_fill = [
    "director",
    "cast",
    "country",
    "rating"
]
for column in columns_to_fill:

    df[column] = df[column].fillna("Unknown")
# Convert date_added into datetime
# (format="mixed" needs pandas 2.0+, so fall back for older versions)
date_text = df["date_added"].astype("string").str.strip()
try:
    df["date_added"] = pd.to_datetime(
        date_text,
        format="mixed",
        errors="coerce"
    )
except (ValueError, TypeError):
    df["date_added"] = pd.to_datetime(
        date_text,
        errors="coerce"
    )
# Extract year and month
df["year_added"] = df["date_added"].dt.year
df["month_added"] = df["date_added"].dt.month
df["month_name"] = df["date_added"].dt.month_name()
# Extract the first country listed
df["primary_country"] = (
    df["country"]
    .str.split(", ")
    .str[0]
)
# Extract decade from release year
df["decade"] = (
    (df["release_year"] // 10) * 10
).astype("Int64")
# Extract numeric duration
df["duration_value"] = pd.to_numeric(
    df["duration"].astype("string").str.extract(r"(\d+)")[0],
    errors="coerce"
)
# Separate movie duration and TV show seasons
df["duration_min"] = np.where(
    df["type"] == "Movie",
    df["duration_value"],
    np.nan
)
df["seasons"] = np.where(
    df["type"] == "TV Show",
    df["duration_value"],
    np.nan
)
print("\nCleaning Completed!")
print("\nDataset Shape After Cleaning:")
print(df.shape)
print("\nRemaining Missing Values:")
print(df.isnull().sum()[df.isnull().sum() > 0])

print("\n MOVIES VS TV SHOWS ")
content_count = df["type"].value_counts()
content_percentage = (
    df["type"].value_counts(normalize=True) * 100
)
print("\nContent Count:")
print(content_count)
print("\nContent Percentage:")
print(content_percentage.round(2))

# Bar chart
if not content_count.empty:

    content_count.plot(
        kind="bar",
        figsize=(8, 5)
    )
    plt.title("Movies vs TV Shows on Netflix")
    plt.xlabel("Content Type")
    plt.ylabel("Number of Titles")
    plt.xticks(rotation=0)

    save_graph("movies_vs_tv_shows.png")
# Pie chart
if not content_count.empty:

    plt.figure(figsize=(7, 7))

    plt.pie(
        content_count,
        labels=content_count.index,
        autopct="%1.1f%%",
        startangle=90
    )

    plt.title("Netflix Content Distribution")

    save_graph("content_distribution.png")

print("\n COUNTRY ANALYSIS")
# Top primary countries
country_count = df["primary_country"].value_counts()
country_count = country_count[
    country_count.index != "Unknown"
]
print("\nTop 10 Countries:")
print(country_count.head(10))
if not country_count.empty:

    country_count.head(10).sort_values().plot(
        kind="barh",
        figsize=(9, 6)
    )
    plt.title("Top 10 Countries by Netflix Titles")
    plt.xlabel("Number of Titles")
    plt.ylabel("Country")

    save_graph("top_countries.png")

# Count individual countries
# A title may have multiple countries
individual_countries = (
    df["country"]
    .dropna()
    .str.split(", ")
    .explode()
)
individual_country_count = individual_countries[
    individual_countries != "Unknown"
].value_counts()
print("\nTop 10 Individual Countries:")
print(individual_country_count.head(10))
print("\n  RELEASE YEAR ANALYSIS  ")
year_count = df["release_year"].value_counts().sort_index()
print("\nMost Common Release Years:")
print(df["release_year"].value_counts().head(10))

# Top 10 release years
top_years = df["release_year"].value_counts().head(10)

if not top_years.empty:

    top_years.sort_index().plot(
        kind="bar",
        figsize=(10, 5)
    )
    plt.title("Top 10 Release Years")
    plt.xlabel("Release Year")
    plt.ylabel("Number of Titles")
    plt.xticks(rotation=45)

    save_graph("top_release_years.png")

# Content released by year and type
content_by_year = df.groupby(
    ["release_year", "type"]
).size().unstack(fill_value=0)

if not content_by_year.empty:

    content_by_year.plot(
        figsize=(12, 6)
    )
    plt.title("Movies and TV Shows Released Over the Years")
    plt.xlabel("Release Year")
    plt.ylabel("Number of Titles")

    save_graph("content_by_release_year.png")

# Decade analysis
decade_count = df["decade"].dropna().value_counts().sort_index()

if not decade_count.empty:
    decade_count.plot(
        kind="bar",
        figsize=(10, 5)
    )
    plt.title("Netflix Content by Release Decade")
    plt.xlabel("Decade")
    plt.ylabel("Number of Titles")
    plt.xticks(rotation=45)
    save_graph("content_by_decade.png")

print("\n CONTENT ADDED ANALYSIS")
year_added_count = (
    df["year_added"]
    .dropna()
    .value_counts()
    .sort_index()
)
print("\nContent Added by Year:")
print(year_added_count)

# Content added by year
if not year_added_count.empty:

    year_added_count.plot(
        kind="bar",
        figsize=(10, 5)
    )
    plt.title("Content Added to Netflix by Year")
    plt.xlabel("Year Added")
    plt.ylabel("Number of Titles")
    plt.xticks(rotation=45)

    save_graph("content_added_by_year.png")

# Content added by month
month_order = [
    "January", "February", "March",
    "April", "May", "June",
    "July", "August", "September",
    "October", "November", "December"
]
month_count = (
    df["month_name"]
    .value_counts()
    .reindex(month_order, fill_value=0)
)
if month_count.sum() > 0:

    month_count.plot(
        kind="bar",
        figsize=(11, 5)
    )

    plt.title("Content Added to Netflix by Month")
    plt.xlabel("Month")
    plt.ylabel("Number of Titles")
    plt.xticks(rotation=45)

    save_graph("content_added_by_month.png")
# Year and month heatmap
heatmap_data = df.pivot_table(
    index="year_added",
    columns="month_added",
    values="show_id",
    aggfunc="count"
)
heatmap_data = heatmap_data.reindex(
    columns=range(1, 13),
    fill_value=0
)
heatmap_data.columns = month_order
if not heatmap_data.empty:

    plt.figure(figsize=(13, 7))

    sns.heatmap(
        heatmap_data,
        cmap="YlOrRd",
        linewidths=0.5
    )
    plt.title("Netflix Content Added: Year vs Month")
    plt.xlabel("Month")
    plt.ylabel("Year")

    save_graph("year_month_heatmap.png")
print("\n  GENRE ANALYSIS ")
# Count complete genre combinations
genre_count = df["listed_in"].value_counts()
print("\nTop 10 Genre Combinations:")
print(genre_count.head(10))

# Split multiple genres into individual genres
genres = (
    df["listed_in"]
    .dropna()
    .str.split(", ")
)
genre_list = genres.explode()
individual_genre_count = genre_list.value_counts()
print("\nTop 15 Individual Genres:")
print(individual_genre_count.head(15))

if not individual_genre_count.empty:

    individual_genre_count.head(15).sort_values().plot(
        kind="barh",
        figsize=(10, 7)
    )

    plt.title("Top 15 Netflix Genres")
    plt.xlabel("Number of Titles")
    plt.ylabel("Genre")

    save_graph("top_genres.png")

print("\n CONTENT RATINGS ")
rating_count = df["rating"].value_counts()
print("\nContent Ratings:")
print(rating_count)
# Overall rating chart
if not rating_count.empty:

    rating_count.plot(
        kind="bar",
        figsize=(11, 5)
    )

    plt.title("Netflix Content Ratings")
    plt.xlabel("Rating")
    plt.ylabel("Number of Titles")
    plt.xticks(rotation=45)

    save_graph("content_ratings.png")

# Ratings by content type
rating_by_type = pd.crosstab(
    df["rating"],
    df["type"]
)

if not rating_by_type.empty:

    rating_by_type.plot(
        kind="bar",
        figsize=(12, 6)
    )

    plt.title("Content Ratings by Type")
    plt.xlabel("Rating")
    plt.ylabel("Number of Titles")
    plt.xticks(rotation=45)

    save_graph("ratings_by_content_type.png")

print("\n MOVIE DURATION ANALYSIS ")
movie_data = df[df["type"] == "Movie"]
print("\nMovie Duration Summary:")
print(movie_data["duration_min"].describe())
movie_durations = movie_data["duration_min"].dropna()
if not movie_durations.empty:

    plt.figure(figsize=(10, 5))

    sns.histplot(
        movie_durations,
        bins=30,
        kde=True
    )
    plt.title("Distribution of Movie Durations")
    plt.xlabel("Duration in Minutes")
    plt.ylabel("Number of Movies")
    save_graph("movie_duration.png")
print("\n TV SHOW SEASONS ANALYSIS ")
tv_data = df[df["type"] == "TV Show"]
print("\nTV Show Seasons Summary:")
print(tv_data["seasons"].describe())
season_count = (
    tv_data["seasons"]
    .dropna()
    .value_counts()
    .sort_index()
)
if not season_count.empty:
    season_count.plot(
        kind="bar",
        figsize=(9, 5)
    )
    plt.title("Number of Seasons in TV Shows")
    plt.xlabel("Number of Seasons")
    plt.ylabel("Number of TV Shows")
    plt.xticks(rotation=0)

    save_graph("tv_show_seasons.png")
print("\n DIRECTOR ANALYSIS ")
directors = (
    df.loc[df["director"] != "Unknown", "director"]
    .dropna()
    .str.split(", ")
    .explode()
)
director_count = directors.value_counts()
print("\nTop 10 Directors:")
print(director_count.head(10))
if not director_count.empty:
    director_count.head(10).sort_values().plot(
        kind="barh",
        figsize=(10, 6)
    )
    plt.title("Top 10 Directors on Netflix")
    plt.xlabel("Number of Titles")
    plt.ylabel("Director")

    save_graph("top_directors.png")

# Actor analysis
print("\n ACTOR ANALYSIS ")
actors = (
    df.loc[df["cast"] != "Unknown", "cast"]
    .dropna()
    .str.split(", ")
    .explode()
)
actor_count = actors.value_counts()
print("\nTop 10 Actors:")
print(actor_count.head(10))
if not actor_count.empty:
    actor_count.head(10).sort_values().plot(
        kind="barh",
        figsize=(10, 6)
    )
    plt.title("Top 10 Actors on Netflix")
    plt.xlabel("Number of Titles")
    plt.ylabel("Actor")

    save_graph("top_actors.png")
print("\n DESCRIPTION ANALYSIS ")
# Combine all descriptions
descriptions = (
    df["description"]
    .dropna()
    .astype(str)
    .str.lower()
    .str.cat(sep=" ")
)
# Extract words
words = re.findall(
    r"\b[a-z]{3,}\b",
    descriptions
)
# Remove common words
stop_words = {
    "the", "and", "for", "with", "from",
    "his", "her", "their", "they", "are",
    "who", "when", "what", "where", "has",
    "have", "into", "this", "that", "but",
    "not", "its", "will", "you", "him",
    "she", "one", "two", "all", "can"
}
filtered_words = [
    word for word in words
    if word not in stop_words
]
word_count = Counter(filtered_words)
top_words = word_count.most_common(15)
print("\nMost Common Description Words:")
print(top_words)
# Word frequency graph
if top_words:

    word_df = pd.DataFrame(
        top_words,
        columns=["Word", "Frequency"]
    )

    word_df.set_index("Word")["Frequency"].sort_values().plot(
        kind="barh",
        figsize=(9, 6)
    )

    plt.title("Most Common Words in Netflix Descriptions")
    plt.xlabel("Frequency")
    plt.ylabel("Word")

    save_graph("description_word_analysis.png")

print("\n  FINAL PROJECT SUMMARY  ")
total_titles = len(df)
movie_total = (df["type"] == "Movie").sum()
tv_total = (df["type"] == "TV Show").sum()
most_common_year = safe_mode(df["release_year"])
most_common_rating = safe_mode(df["rating"])
valid_countries = df.loc[
    df["primary_country"] != "Unknown",
    "primary_country"
]
most_common_country = safe_mode(valid_countries)
print("Total Titles:", total_titles)
print("Total Movies:", movie_total)
print("Total TV Shows:", tv_total)
print("Most Common Release Year:", most_common_year)
print("Most Common Rating:", most_common_rating)
print("Most Common Primary Country:", most_common_country)
print(
    "Missing Date Added Values:",
    df["date_added"].isnull().sum()
)
print(
    "Missing Duration Values:",
    df["duration"].isnull().sum()
)

# Export cleaned dataset
cleaned_file = os.path.join(
    OUT_DIR,
    "netflix_cleaned.csv"
)
df.to_csv(
    cleaned_file,
    index=False
)
# Create summary report
summary = [
    "NETFLIX DATA ANALYSIS SUMMARY",
    "______________________________",
    f"Total Titles: {total_titles}",
    f"Total Movies: {movie_total}",
    f"Total TV Shows: {tv_total}",
    f"Most Common Release Year: {most_common_year}",
    f"Most Common Rating: {most_common_rating}",
    f"Most Common Primary Country: {most_common_country}",
    f"Missing Date Added Values: {df['date_added'].isnull().sum()}",
    f"Missing Duration Values: {df['duration'].isnull().sum()}"
]
summary_file = os.path.join(
    OUT_DIR,
    "eda_summary.txt"
)
with open(summary_file, "w", encoding="utf-8") as file:
    file.write("\n".join(summary))

# List every graph that was saved
saved_files = sorted(os.listdir(VIS_DIR))
print("\nGraphs found in", VIS_DIR, ":", len(saved_files))
for name in saved_files:
    print(" -", name)

print("\n PROJECT COMPLETED ")
print("Cleaned dataset saved:", cleaned_file)
print("Summary report saved:", summary_file)
print("All generated graphs saved in:", VIS_DIR)
print("\nThank you for using the Netflix EDA project!")