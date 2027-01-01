# Report on penguins.csv

## Overview

344 rows and 7 columns. No repeated rows.

| column | type | different values |
| --- | --- | --- |
| species | str | 3 |
| island | str | 3 |
| bill_length_mm | float64 | 164 |
| bill_depth_mm | float64 | 80 |
| flipper_length_mm | float64 | 55 |
| body_mass_g | float64 | 94 |
| sex | str | 2 |

## Numbers

| column | count | mean | std | min | median | max |
| --- | --- | --- | --- | --- | --- | --- |
| bill_length_mm | 342 | 43.92 | 5.46 | 32.1 | 44.45 | 59.6 |
| bill_depth_mm | 342 | 17.15 | 1.975 | 13.1 | 17.3 | 21.5 |
| flipper_length_mm | 342 | 200.9 | 14.06 | 172 | 197 | 231 |
| body_mass_g | 342 | 4,202 | 802 | 2,700 | 4,050 | 6,300 |

## Missing values

5 of 7 columns have gaps, and 3.2% of rows have at least one.

| column | missing | percent |
| --- | --- | --- |
| sex | 11 | 3.198 |
| bill_length_mm | 2 | 0.5814 |
| bill_depth_mm | 2 | 0.5814 |
| flipper_length_mm | 2 | 0.5814 |
| body_mass_g | 2 | 0.5814 |

## Correlation

The strongest linear relationship is between flipper_length_mm and body_mass_g (Pearson r = 0.87). Correlation does not show cause.

![Correlation](04-correlation.png)

## Outliers

Values more than 1.5 times the interquartile range beyond the middle half of the column. They are unusual, not necessarily wrong.

| column | lower limit | upper limit | outside | percent |
| --- | --- | --- | --- | --- |
| bill_length_mm | 25.31 | 62.41 | 0 | 0 |
| bill_depth_mm | 10.95 | 23.35 | 0 | 0 |
| flipper_length_mm | 155.5 | 247.5 | 0 | 0 |
| body_mass_g | 1,750 | 6,550 | 0 | 0 |

## Distribution of bill_length_mm

Median 44.45. The middle half lies between 39.23 and 48.5.

![Distribution of bill_length_mm](06-distribution-of-bill-length-mm.png)

## Distribution of bill_depth_mm

Median 17.3. The middle half lies between 15.6 and 18.7.

![Distribution of bill_depth_mm](07-distribution-of-bill-depth-mm.png)

## Distribution of flipper_length_mm

Median 197. The middle half lies between 190 and 213.

![Distribution of flipper_length_mm](08-distribution-of-flipper-length-mm.png)

## Distribution of body_mass_g

Median 4,050. The middle half lies between 3,550 and 4,750.

![Distribution of body_mass_g](09-distribution-of-body-mass-g.png)

## Counts of species

3 different values.

![Counts of species](10-counts-of-species.png)

## Counts of island

3 different values.

![Counts of island](11-counts-of-island.png)

## Counts of sex

2 different values.

![Counts of sex](12-counts-of-sex.png)

## bill_length_mm by species

![bill_length_mm by species](13-bill-length-mm-by-species.png)

| species | rows | median | mean | std |
| --- | --- | --- | --- | --- |
| Chinstrap | 68 | 49.55 | 48.83 | 3.339 |
| Gentoo | 123 | 47.3 | 47.5 | 3.082 |
| Adelie | 151 | 38.8 | 38.79 | 2.663 |

## bill_depth_mm by species

![bill_depth_mm by species](14-bill-depth-mm-by-species.png)

| species | rows | median | mean | std |
| --- | --- | --- | --- | --- |
| Chinstrap | 68 | 18.45 | 18.42 | 1.135 |
| Adelie | 151 | 18.4 | 18.35 | 1.217 |
| Gentoo | 123 | 15 | 14.98 | 0.9812 |

## flipper_length_mm by species

![flipper_length_mm by species](15-flipper-length-mm-by-species.png)

| species | rows | median | mean | std |
| --- | --- | --- | --- | --- |
| Gentoo | 123 | 216 | 217.2 | 6.485 |
| Chinstrap | 68 | 196 | 195.8 | 7.132 |
| Adelie | 151 | 190 | 190 | 6.539 |
