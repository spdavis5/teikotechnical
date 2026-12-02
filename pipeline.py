# Run the Part 2-4 analysis and save the results to the outputs folder.
# Run load_data.py first so that cell_counts.db exists.

import os

import analysis

OUTPUT_FOLDER = "outputs"


def main():
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)

    # Part 2: frequency of each cell population in each sample
    frequency_table = analysis.get_frequency_table()
    frequency_table.to_csv(OUTPUT_FOLDER + "/part2_frequency_table.csv",
                           index=False)
    print("Part 2: saved frequency table with", len(frequency_table), "rows")

    # Part 3: responders vs non-responders
    responder_data = analysis.get_responder_data()
    comparison = analysis.compare_responders(responder_data)
    comparison.to_csv(OUTPUT_FOLDER + "/part3_statistics.csv", index=False)
    analysis.make_boxplot(responder_data).savefig(
        OUTPUT_FOLDER + "/part3_boxplot.png")
    print("Part 3: statistics for each population")
    print(comparison.round(4).to_string(index=False))

    # Part 4: baseline samples
    baseline_samples = analysis.get_baseline_samples()
    baseline_samples.to_csv(OUTPUT_FOLDER + "/part4_baseline_samples.csv",
                            index=False)
    print("Part 4: samples per project")
    print(analysis.count_samples_per_project(baseline_samples))
    print("Part 4: subjects by response")
    print(analysis.count_subjects_per_response(baseline_samples))
    print("Part 4: subjects by sex")
    print(analysis.count_subjects_per_sex(baseline_samples))
    print("Part 4: average B cells for melanoma male responders at time 0:",
          analysis.get_average_b_cells())


if __name__ == "__main__":
    main()
