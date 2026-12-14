BEIJING AIR QUALITY ANALYSIS
## 1. Project Overview
This project investigates the relationship between meteorological conditions, temporal patterns, and PM2.5 concentrations across multiple monitoring stations in Beijing.

The project is part of the Computer Science for Physics and Chemistry(CSPC) capstone.

## Research Question 
How are meteorological conditions and temporal patterns associated with PM2.5 concentrations across different monitoring stations in Beijing?

## Planned Methods 
- Data preprocessing and cleaning 
- Exploratory data analysis 
- Statistical analysis and hypothesis testing 
- Regression modeling 
- Data visualization

## Repository Structure 
- data/: Dataset storage
- src/: Python source code 
- tests/: Automated tests
- results/: Generated outputs 

## Reproducibility 
The project uses Python for the analysis and Snakemake to reproduce it. See [Run the workflow and tests](#7-run-the-workflow-and-tests).

## 2. Data loading (src/data_loader.py)
The data_loader.py module loads the raw air quality data from all the monitoring stations and puts it all together into one dataset.
The load_data(data_dir) function performs the following operations:
1. Converts the supplied directory path into a Path object.
2. Search the directory for all CSV files.
3. Raises a FileNotFoundError if no CSV files are found.
4. Reads each CSV file in turn using Pandas.
5. Combine all the station datasets into a single DataFrame using pd.concat().
The ignore_index=True parameter ensures that the resulting DataFrame has a continuous index.

The module also contains a main execution block which allows the data loading process to be tested in isolation. If run directly it will display the shape of the dataset, the column names, the first 5 rows, the data types and the number of missing values.

## 3.1 Initial Exploratory Data Analysis(src/exploratory_analysis.py)
The exploratory_analysis.py script does an initial analysis of the combined dataset to give us a feel for what it's like, how complete it is and what the data quality is like prior to any further analysis.
It imports the load_data() function from data_loader.py (so we don't duplicate the data loading code).

The inspect_data(df) function examines the following aspects:
1. Dataset overview: Number of observations and number of variables.
2. Monitoring stations: counts the number of observations available at each station.
3. Time coverage: the earliest and latest years covered in the dataset.
4. Missing values: the % of missing values in each column.
5. PM2.5 descriptive stats: count, mean, std dev, min, quartiles, max.

## 3.2 Initial Dataset Observations.
The initial inspection produced the following results:
| Characteristic | Result |
| --- | ---: |
Total observations  |  420768
Total variables  |  18
Monitoring stations  |  12
Observations per station  |  35064
First year  |  2013
Last year  |  2017
Valid PM2.5 observations  |  412029

The PM2.5 descriptive statistics show a mean concentration of approximately 79.8 and a median of 55.00. The standard deviation is approximately 80.82.

The maximum recorded PM2.5 value is 999. This value will be examined further during exploratory analysis rather than being removed without investigation.
Missing values are present in several pollutant and meteorological variables. Their distribution will be considered when preparing the data for statistical analysis and modelling.
These initial results provide an overview of the dataset and help identify aspects that require further investigation.

## 3.3 PM2.5 Distribution Visualization 
The exploratory_analysis.py module also generates a histogram to visualize the distribution of PM2.5 concentrations.

The plot_pm25_histogram(df, output_dir) function performs the following operations:
1. Selects the PM2.5 column from the combined dataset.
2. Removes missing PM2.5 values for the purpose of visualization using dropna().
3. Creates the output directory if it does not already exist.
4. Generates a histogram with 50 bins to show the frequency distribution of PM2.5 concentrations.
5. Adds a title, axis labels, and horizontal grid lines to improve readability.
6. Saves the resulting figure as a high-resolution PNG image.
The generated figure is saved at: results/figures/pm25_histogram.png

This visualization provides an initial understanding of the distribution of PM2.5 concentrations and helps identify possible skewness and unusually high observations. Extreme values will be investigated further rather than automatically removed.

## 3.4 PM2.5 Boxplot Visualization
The plot_pm25_boxplot(df, output_dir) function generates a boxplot to examine the distribution and spread of PM2.5 concentrations and perform the following operations: 
1. Selects the PM2.5 column from the combined dataset.
2. Removes missing PM2.5 values for the purpose of visualization using dropna().
3. Creates the output directory if it does not already exist.
4. Generates a boxplot showing the median, quartiles, whiskers and potential outliers.
5. Replaces the default horizontal-axis tick label with "All obseravations" using plt.xticks().
6. Adds a title, axis label and horizontal grid lines.
7. Saves the figure as a high-resolution PNG image.
The generated figure is saved at: results/figures/pm25_boxplot.png

The boxplot shows a considerable number of potential outliers above the upper whisker. These observations are not automatically considered errors and will require further investigation before any data-cleaning decisions are made.

## 3.5 Monthly PM2.5 Trend Visualization 
The plot_monthly_pm25(df, output_dir) function generates a line graph showing how average PM2.5 concentrations change over time and performs the following operations: 
1. Groups the observations by year and month.
2. Calculates the mean PM2.5 concentration for each month, automatically excluding missing measurements.
3. Combines the year and month columns into datetime values using the first day of each month.
4. Creates a line graph with monthly averages represented by points connected in chronological order.
5. Adds a title, axis labels and grid lines. Date labels are automatically formatted for readability.
6. Saves the resulting figure as a high-resolution PNG image.
The generated figure is saved at: results/figures/pm25_monthly_average.png

The visualization shows substantial month-to-month variation in average PM2.5 concentrations throughout the observation period. It provides an initial overview of temporal patterns that can be investigated further through seasonal analysis.

## 3.6 PM2.5 Comparison Across Monitoring Stations 
The plot_station_pm25(df, output_dir) function generates a bar chart comparing average PM2.5 concentrations across the 12 monitoring stations and performs the following operations:
1. Groups the dataset by monitoring station.
2. Calculates the mean PM2.5 concentration for each station, excluding missing measurements.
3. Sorts the station averages in ascending order.
4. Creates a bar chart displaying the average concentration for each station.
5. Adds a title, axis labels, rotated station names and horizontal grid lines.
6. Saves the figure as a high-resolution PNG image.
The generated figure is saved at: results/figures/pm25_station_comparison.png

The visualization shows difference in average PM2.5 concentrations between monitoring stations. Dingling has the lowest average in the displayed comparison, while Dongsi has the highest. These differences provide an initial overview of spatial variation in air pollution across the monitoring network.

## 3.7 Weather Relationship Visualizations
The plot_weather_relationships(df, output_dir) function generates scatter plots to explore the relationships between PM2.5 concentratiosn and four meteorological variables:
1. TEMP: Temperature
2. DEWP: Dew point
3. PRES: Atmoshperic pressure
4. WSPM: Wind speed
The function performs the following operations:
1. Defines the four meteorological variables to be investigated.
2. Selects the current weather variable together with the PM2.5 column.
3. Removes observations with missing values in either selected column using dropna().
4. Randomly selects up to 10000 observations for each plot to make visualizations easier to interpret.
5. Uses random_state=42 to ensure that the same sample is selected when the analysis is repeated with the same dataset.
6. Creates a scatter plot for each meteorological variable, with the weather variable on the X-axis and PM2.5 concentration on the Y-axis.
7. Adds titles, axis labels and grid lines.
8. Saves each figure as a high-resolution PNG image.
The generated figures are saved in results/figures/:
1. pm25_vs_temp.png
2. pm25_vs_dewp.png
3. pm25_vs_pres.png
4. pm25_vs_wspm.png

These visualizations provide an initial exploration of the associations between meteorological conditions and PM2.5 concentrations. They can help identify possible patterns and relationships that will be investigated further through statistical analysis. 

The scatter plots show associations only and do not establish causal relationships between weather conditions and air pollution.

## 3.8 Data Quality Check
The check_data_quality() function examines the original dataset before data preparation. It helps identify potential data issues that may affect further analysis and modelling and performs following operations:
1. Count the number of duplicated observations using df.duplicated().sum().
2. Counts observations where the target variable PM2.5 is missing.
3. Checks missing values in four weather variables: TEMP, DEWP, PRES and WSPM.
4. Counts observations with PM2.5 values above 250 to identify unusually high concentrations that may require further investigation.

The function prints a data quality report directly to the terminal. These checks help us understand the condition of the raw dataset before applying any preparation steps and high PM2.5 values are not removed because they may represent pollution events.

## 3.9 Data Preparation
The prepare_data() function prepares the combined dataset for further statistical analysis. It creates additional features, handles missing values in the target variable and performs following operations:
1. Creates a copy of the original DataFrame so that the raw dataset remains unchanged.
2. Combines the year, month, day and hour columns into a single datetime column. This makes it easier to perform time-based analysis.
3. Assigns each observation to one of four seasonsbased on its month:
- Winter: December, January, February
- Spring: March, April, May
- Summer: June, July, August
- Autumn: September, October, November
4. Removes rows where PM2.5 is missing because PM2.5 is the main target variable of our research.
5. Creates the data/processed/ directory if it does not exist and saves the resulting dataset as air_quality_prepared.csv.

The function also prints the shape of the prepared dataset and the number of missing PM2.5 values.
The prepared dataset is used as the input for subsequent statistical analysis and modelling. Other missing meteorological values are retained at this stage and can be handled later depending on the requirements of each analysis or model.

## 4. Seasonal PM2.5 analysis (H1)

The `src/statistical_analysis.py` script summarizes hourly PM2.5 by season and compares the seasons using weekly averages. The hourly summary includes the count, mean, median, sample standard deviation, minimum, and maximum.

| Season | Hourly readings | Mean PM2.5 (µg/m³) | Median PM2.5 (µg/m³) |
| --- | ---: | ---: | ---: |
| Spring | 103,705 | 76.97 | 58 |
| Summer | 103,671 | 64.67 | 51 |
| Autumn | 102,746 | 82.33 | 56 |
| Winter | 101,907 | 95.48 | 56 |

Winter had the highest hourly mean and summer had the lowest. Spring had the highest hourly median. The seasonal boxplot shows the spread of the hourly readings. It hides points beyond the whiskers for readability.

For the statistical test, the script averages hourly readings within each station and day, then combines the station averages into a daily network average. It keeps full Monday–Sunday weeks whose days all fall in the same season. The Kruskal–Wallis test gave **H = 11.9115** and **p = 0.007692** across 196 weeks. The pairwise Mann–Whitney tests with Holm correction found lower weekly values in summer than in autumn (adjusted p = 0.01093) and winter (adjusted p = 0.04793). The weekly aggregation reduces the dependence between nearby hourly readings. Nearby weeks can still be related, so the p-values are approximate.

## 5. Weather and PM2.5 correlations (H2)

The same script calculates Pearson and Spearman correlations between PM2.5 and each weather variable. For each calculation it keeps rows with both values present. The heatmap shows the Pearson correlation matrix for PM2.5 and the five weather variables.

| Weather variable | Valid pairs | Pearson r | Spearman ρ |
| --- | ---: | ---: | ---: |
| Temperature (TEMP) | 411,631 | −0.131 | −0.024 |
| Dew point (DEWP) | 411,626 | +0.115 | +0.241 |
| Atmospheric pressure (PRES) | 411,636 | +0.019 | −0.070 |
| Wind speed (WSPM) | 411,712 | −0.272 | −0.329 |
| Precipitation (RAIN) | 411,639 | −0.014 | −0.020 |

Wind speed had the strongest negative relationship with PM2.5 under both methods. Dew point showed a positive rank correlation, and precipitation was close to zero. The script prints nominal p-values. Repeated measurements across hours and stations limit how those p-values can be interpreted. The correlations describe associations in the observed data and do not establish causation.

## 6. PM2.5 regression (H3)

The `src/regression_analysis.py` script compares two models on a later time period. The first 80% of distinct timestamps are used for training and the last 20% for testing. This keeps measurements from the same hour together. Missing weather values are filled with medians calculated from the training data.

The baseline predicts the training mean for every test row. The linear model uses NumPy least squares with the five weather variables and sine/cosine features for hour and month. Training used 329,478 rows. Testing used 82,551 rows starting at 09:00 on 12 May 2016.

| Model | Test R² | MAE (µg/m³) | RMSE (µg/m³) |
| --- | ---: | ---: | ---: |
| Training-mean baseline | −0.00059 | 59.95 | 83.41 |
| Linear regression | 0.36109 | 47.48 | 66.65 |

The linear model improved all three metrics on the test period. It still produced 3,531 negative predictions and tended to underestimate many high pollution readings. Its weather inputs are for the hour being predicted, so advance forecasting would need forecast weather or inputs available earlier.

## 7. Run the workflow and tests

Download the [Beijing Multi-Site Air Quality dataset](https://doi.org/10.24432/C5RK5G) and put all 12 station CSV files directly in `data/raw/`. The workflow generates `data/processed/air_quality_prepared.csv`.

Use Python 3.11 with NumPy, pandas, Matplotlib, Seaborn, SciPy, and pytest. You can create a Conda environment with these dependencies:

```bash
conda create -n beijing-air-quality -c conda-forge python=3.11 numpy pandas matplotlib seaborn scipy pytest
conda activate beijing-air-quality
```

Install [Snakemake](https://snakemake.readthedocs.io/en/stable/getting_started/installation.html) if it is not already available. With the project environment active, run these commands from the repository root:

```bash
snakemake --cores 1 --dry-run
snakemake --cores 1
python -m pytest -q
```

The `Snakefile` runs data preparation before the statistical and regression scripts. It writes these four figures to `results/figures/`:

| Figure | What it shows |
| --- | --- |
| `seasonal_pm25_boxplot.png` | Hourly PM2.5 distribution by season |
| `weather_pearson_heatmap.png` | Pearson correlations for PM2.5 and the weather variables |
| `pm25_actual_vs_predicted.png` | Measured and predicted PM2.5 on the test period |
| `pm25_residuals.png` | Test errors, calculated as actual minus predicted |

The seven tests in `tests/test_analysis.py` cover seasonal summaries, Holm correction, missing and constant correlation inputs, the chronological split, training-only imputation, and regression metrics. The raw and processed data folders are ignored by Git.


## Team contributions 
-    Team member             |                 Contribution

1. Valiyev Ismayil           |  Data Processing, data loading, project code.
2. Rustam Karimli            |  Statistical and regression analysises, project code.
3. Aylin Mikayilova          |  Presentation preparation and slide design.
4. Ayan Quliyeva             |  Presentation preparation and visualizations.
5. Muhammad Amin Khojanazar  |  Research paper writing and results interpretation.
6. Ramal Mammadli            |  Research paper writing and literature review.