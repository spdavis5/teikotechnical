# Create the SQLite database and load cell-count.csv into it

# Tables:
#   subjects:    subject_id, project, condition, age, sex, treatment, response
#   samples:     sample_id, subject_id, sample_type, time_from_treatment_start
#   cell_counts: sample_id, population, count

# A subject has many samples, and each sample has one count per cell population.

import csv
import sqlite3

CSV_FILE = "cell-count.csv"
DB_FILE = "cell_counts.db"

POPULATIONS = ["b_cell", "cd8_t_cell", "cd4_t_cell", "nk_cell", "monocyte"]

def create_tables(cursor):
    # Drop the old tables first so the script can be run more than once
    cursor.execute("DROP TABLE IF EXISTS cell_counts")
    cursor.execute("DROP TABLE IF EXISTS samples")
    cursor.execute("DROP TABLE IF EXISTS subjects")

    # One row per patient
    cursor.execute("""
        CREATE TABLE subjects (
            subject_id TEXT PRIMARY KEY,
            project TEXT NOT NULL,
            condition TEXT NOT NULL,
            age INTEGER,
            sex TEXT,
            treatment TEXT,
            response TEXT
        )
    """)

    # One row per sample taken from a patient
    cursor.execute("""
        CREATE TABLE samples (
            sample_id TEXT PRIMARY KEY,
            subject_id TEXT NOT NULL,
            sample_type TEXT,
            time_from_treatment_start INTEGER,
            FOREIGN KEY (subject_id) REFERENCES subjects (subject_id)
        )
    """)

    # One row per cell population in each sample
    cursor.execute("""
        CREATE TABLE cell_counts (
            sample_id TEXT NOT NULL,
            population TEXT NOT NULL,
            count INTEGER NOT NULL,
            PRIMARY KEY (sample_id, population),
            FOREIGN KEY (sample_id) REFERENCES samples (sample_id)
        )
    """)


def load_data(cursor):
    # Each patient shows up on several rows, so keep track of who is already added
    added_subjects = set()

    # Go through the csv one row at a time
    with open(CSV_FILE, newline="") as csv_file:
        for row in csv.DictReader(csv_file):
            subject_id = row["subject"]
            sample_id = row["sample"]

            if subject_id not in added_subjects:
                added_subjects.add(subject_id)

                # Healthy patients have no response, so save it as NULL
                response = row["response"]
                if response == "":
                    response = None

                cursor.execute(
                    "INSERT INTO subjects VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (subject_id, row["project"], row["condition"],
                     int(row["age"]), row["sex"], row["treatment"], response),
                )

            cursor.execute(
                "INSERT INTO samples VALUES (?, ?, ?, ?)",
                (sample_id, subject_id, row["sample_type"],
                 int(row["time_from_treatment_start"])),
            )

            # One row in cell_counts for each of the five populations
            for population in POPULATIONS:
                cursor.execute(
                    "INSERT INTO cell_counts VALUES (?, ?, ?)",
                    (sample_id, population, int(row[population])),
                )


def main():
    connection = sqlite3.connect(DB_FILE)
    cursor = connection.cursor()

    create_tables(cursor)
    load_data(cursor)
    connection.commit()

    # Print how many rows are in each table to check the load worked
    for table in ["subjects", "samples", "cell_counts"]:
        cursor.execute("SELECT COUNT(*) FROM " + table)
        print(table + ":", cursor.fetchone()[0], "rows")

    connection.close()


if __name__ == "__main__":
    main()
