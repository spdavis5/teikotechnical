# Analysis functions for the cell count data. Reading from cell_counts.db

import sqlite3

import pandas as pd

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


if __name__ == "__main__":
    frequency_table = get_frequency_table()
    print(frequency_table.head(10))
