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
The analysis will be organized into a reproducible workflow using Python and Snakemake.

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
Characteristic  |  Result 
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