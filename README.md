# Apriori Algorithm – Market Basket Analysis

A Python implementation of the **Apriori Algorithm** for discovering frequent itemsets and association rules in transactional datasets.

The project analyzes purchasing patterns to identify frequently purchased products and discover relationships between items using Support, Confidence, and Lift.

## Table of Contents

- [Apriori Algorithm – Market Basket Analysis](#apriori-algorithm--market-basket-analysis)
  - [Table of Contents](#table-of-contents)
  - [Overview](#overview)
  - [Features](#features)
  - [Technologies](#technologies)
  - [Project Structure](#project-structure)
  - [Dataset Format](#dataset-format)
  - [Installation](#installation)
  - [Usage](#usage)
  - [Algorithm Workflow](#algorithm-workflow)
  - [Evaluation Metrics](#evaluation-metrics)
    - [1. Support](#1-support)
    - [2. Confidence](#2-confidence)
    - [3. Lift](#3-lift)
  - [Contributors](#contributors)
  - [Copyright](#copyright)

## Overview

The Apriori Algorithm is a fundamental Data Mining technique used to discover frequent itemsets and association rules from transactional databases.

This project implements the algorithm from scratch using Python, allowing users to:

- Discover frequent combinations of items.
- Generate association rules.
- Identify strong rules based on minimum confidence.
- Analyze relationships using Lift.
- Visualize frequent itemsets and their support values.

## Features

- **Multiple File Formats:** Supports CSV, XLS, and XLSX datasets.
- **Data Preprocessing:** Cleans and organizes transactional data.
- **Frequent Itemset Mining:** Identifies frequent itemsets of different sizes.
- **Association Rules:** Generates relationships between items.
- **Support & Confidence:** Evaluates itemset frequency and rule strength.
- **Lift Analysis:** Measures relationships between items.
- **Visualization:** Displays frequent itemsets using Matplotlib.

## Technologies

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Pandas | Data loading and preprocessing |
| Matplotlib | Data visualization |
| itertools | Generating combinations |

## Project Structure

```text
Apriori-Algorithm/
│
├── app.py
├── gui.py
├── data.csv
└── README.md
```

- `app.py`: Main implementation of the Apriori algorithm.
- `gui.py`: Main implementation of the Visualization Window.
- `data.csv`: Example transactional dataset.
- `README.md`: Project documentation.

## Dataset Format

The input dataset must contain an `items` column, where each row represents a transaction and products are separated by commas.

Example:

```csv
items
MILK,BREAD,EGGS
MILK,BREAD
BREAD,EGGS
MILK,EGGS
MILK,BREAD,EGGS
```

Supported formats:

- `.csv`
- `.xls`
- `.xlsx`

The preprocessing stage removes missing transactions, converts product names to uppercase, removes surrounding whitespace, and represents each transaction as a set.

## Installation

**1. Clone the repository:**

```bash
git clone <repository-url>
cd Apriori-Algorithm
```

**2. (Recommended) Create a virtual environment:**

```bash
python -m venv venv
```

Activate it:

```bash
# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

**3. Install dependencies:**

```bash
pip install pandas matplotlib openpyxl xlrd PySide6
```


## Usage

Run the application:

```bash
python app.py `or`
python3 app.py
```

To use the graphical interface:

```bash
python gui.py `or`
python3 gui.py
```

The GUI provides Dashboard, Dataset, Analysis, and Results sections. It reuses
the functions in `app.py`, displays their printed output in a read-only console,
and embeds frequent-itemset support and association-rule lift charts. Running
`app.py` directly continues to launch the original interactive console
application.

Enter the requested thresholds:

```text
Enter Minimum Support: 0.4
Enter Minimum Confidence: 0.6
```

Both values should be between 0 and 1.

The application generates:

1. Frequent itemsets grouped by size.
2. Support values for each frequent itemset.
3. All possible association rules.
4. Strong association rules.
5. Lift analysis.
6. A bar chart of frequent itemsets.

## Algorithm Workflow

The implementation follows these main stages:

1. **Data Preprocessing:** Load, clean, and organize transactions.
2. **Frequent 1-Itemsets (L1):** Identify individual items satisfying minimum support.
3. **Candidate Generation:** Combine previous frequent itemsets to generate larger candidates.
4. **Frequent Itemset Mining:** Calculate support and retain candidates satisfying minimum support.
5. **Association Rule Generation:** Generate possible rules from frequent itemsets.
6. **Strong Rule Extraction:** Filter rules using minimum confidence.
7. **Lift Analysis:** Evaluate the relationships between antecedents and consequents.
8. **Visualization:** Display frequent itemsets and their support values.

## Evaluation Metrics

The project uses three fundamental Data Mining metrics.

### 1. Support

Measures how frequently an itemset occurs in the dataset.

\[
Support(X)=\frac{Count(X)}{TotalTransactions}
\]

### 2. Confidence

Measures how often the consequent appears when the antecedent occurs.

\[
Confidence(A\rightarrow B)=
\frac{Support(A\cup B)}{Support(A)}
\]

### 3. Lift

Measures the strength of the relationship between two itemsets compared with statistical independence.

\[
Lift(A\rightarrow B)=
\frac{Support(A\cup B)}
{Support(A)\times Support(B)}
\]

| Lift | Interpretation |
|---|---|
| Greater than 1 | Positive association |
| Less than 1 | Negative association |
| Equal to 1 | Statistical independence |

---

**Project Domain:** Data Mining

**Algorithm:** Apriori

**Language:** Python

**Input:** CSV / Excel Transactional Datasets

**Output:** Frequent Itemsets, Association Rules, Support, Confidence, Lift, and Visualizations

## Contributors

Developed by:

- **Youssef Ahmed Alshafei** – [GitHub Profile](https://github.com/ossox878)
- **Mostafa Medhat Ahmed** – [GitHub Profile](https://github.com/Mostafa-Medhat-JR)
- **Salsabil Adel** – [GitHub Profile](https://github.com/salsabila-adel)
- **Malak Mahmoud** – [GitHub Profile](https://github.com/Malak-Mahm0ud)
- **Youssef Diaa** – [GitHub Profile](https://github.com/yosefdyaa81)
- **Youssef Ahmed Zaki** – [GitHub Profile](https://github.com/Yousef-Ahmed384)

## Copyright

Copyright © 2026.

All rights reserved.