# Analysis functions for the cell count data. Reading from cell_counts.db

import sqlite3

import pandas as pd
from scipy import stats

DB_FILE = "cell_counts.db"


def run_query(sql):
    # Run SQL query and return the result as a DataFrame
    connection = sqlite3.connect(DB_FILE)
    result = pd.read_sql_query(sql, connection)
    connection.close()
    return result


# Frequency of each cell population in each sample
def get_frequency_table():
    # First get the total cells in each sample, then divide each count by it
    sql = """
        WITH sample_totals AS (
            SELECT sample_id, SUM(count) AS total_count
            FROM cell_counts
            GROUP BY sample_id
        )
        SELECT counts.sample_id AS sample,
               totals.total_count,
               counts.population,
               counts.count,
               100.0 * counts.count / totals.total_count AS percentage
        FROM cell_counts counts
        JOIN sample_totals totals ON counts.sample_id = totals.sample_id
        ORDER BY counts.sample_id
    """
    frequency_table = run_query(sql)
    return frequency_table

# Part 3
def get_responder_data():
    # Relative frequencies for melanoma patients treated with miraclib.
    # Only PBMC samples are included, and all time points are used.
    sql = """
        WITH sample_totals AS (
            SELECT sample_id, SUM(count) AS total_count
            FROM cell_counts
            GROUP BY sample_id
        )
        SELECT counts.sample_id AS sample,
               subjects.response,
               counts.population,
               100.0 * counts.count / totals.total_count AS percentage
        FROM cell_counts counts
        JOIN sample_totals totals ON counts.sample_id = totals.sample_id
        JOIN samples ON counts.sample_id = samples.sample_id
        JOIN subjects ON samples.subject_id = subjects.subject_id
        WHERE subjects.condition = 'melanoma'
          AND subjects.treatment = 'miraclib'
          AND samples.sample_type = 'PBMC'
    """
    responder_data = run_query(sql)
    return responder_data


def split_by_response(responder_data, population):
    # Get the percentages for one population, split into responders and non-responders
    data = responder_data[responder_data["population"] == population]
    responders = data[data["response"] == "yes"]
    non_responders = data[data["response"] == "no"]
    return responders["percentage"], non_responders["percentage"]


def compare_responders(responder_data):
    # Compare responders and non-responders for each cell population
    populations = sorted(responder_data["population"].unique())
    results = []

    for population in populations:
        responders, non_responders = split_by_response(
            responder_data, population)

        # t-test compares the average percentage of the two groups
        p_value = stats.ttest_ind(responders, non_responders).pvalue

        # We ran one test per population, so multiply the p-value by the
        # number of tests to avoid false positives
        adjusted_p_value = min(p_value * len(populations), 1)

        results.append({
            "population": population,
            "responder_mean": responders.mean(),
            "non_responder_mean": non_responders.mean(),
            "p_value": p_value,
            "adjusted_p_value": adjusted_p_value,
            "significant": adjusted_p_value < 0.05,
        })

    return pd.DataFrame(results)


def make_boxplot(responder_data):
    # One box for each population and response combination
    axis = responder_data.boxplot(
        column="percentage", by=["population", "response"],
        figsize=(12, 5), rot=45)
    axis.set_title("")
    axis.set_ylabel("Relative frequency (%)")
    axis.figure.suptitle("Relative frequency by cell population and response")
    axis.figure.tight_layout()
    return axis.figure


if __name__ == "__main__":
    frequency_table = get_frequency_table()
    print(frequency_table.head(10))

    responder_data = get_responder_data()
    print(compare_responders(responder_data).round(4).to_string(index=False))
    make_boxplot(responder_data).savefig("boxplot.png")
