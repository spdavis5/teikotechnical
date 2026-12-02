# Interactive dashboard for the Part 2-4 results.
# Run with: streamlit run dashboard.py

import os

import streamlit as st

import analysis
import load_data

st.set_page_config(page_title="Loblaw Bio Trial Dashboard", layout="wide")
st.title("Loblaw Bio: Miraclib Clinical Trial")

# If the pipeline has not been run yet, build the database from the CSV
if not os.path.exists(analysis.DB_FILE):
    with st.spinner("Building the database from cell-count.csv..."):
        load_data.main()

part2_tab, part3_tab, part4_tab = st.tabs(
    ["Part 2: Cell frequencies", "Part 3: Responders", "Part 4: Baseline"]
)

# Part 2: frequency of each cell population in each sample
with part2_tab:
    st.header("Relative frequency of each cell population")

    frequency_table = analysis.get_frequency_table()

    # Let the user pick which populations to show
    populations = sorted(frequency_table["population"].unique())
    chosen = st.multiselect("Show populations", populations,
                            default=populations)
    shown = frequency_table[frequency_table["population"].isin(chosen)]

    st.subheader("Average percentage by population")
    st.bar_chart(shown.groupby("population")["percentage"].mean())

    st.subheader("Frequency table")
    st.dataframe(shown.round(2), width="stretch")
    st.caption(f"Showing {len(shown):,} rows")
    st.download_button("Download as CSV", shown.to_csv(index=False),
                       file_name="frequency_table.csv", mime="text/csv")

# Part 3: responders vs non-responders
with part3_tab:
    st.header("Responders vs non-responders")
    st.caption("Melanoma patients treated with miraclib, PBMC samples")

    responder_data = analysis.get_responder_data()
    comparison = analysis.compare_responders(responder_data)

    # How many samples are in each group (the data has 5 rows per sample)
    samples = responder_data.drop_duplicates("sample")
    n_responders = (samples["response"] == "yes").sum()
    n_non_responders = (samples["response"] == "no").sum()
    total_column, yes_column, no_column = st.columns(3)
    total_column.metric("Samples analyzed", len(samples))
    yes_column.metric("Responder samples", n_responders)
    no_column.metric("Non-responder samples", n_non_responders)

    # Summarize the statistics in plain words
    significant = comparison[comparison["significant"]]["population"]
    if len(significant) > 0:
        st.success("Significant difference found in: "
                   + ", ".join(significant))
    else:
        st.info("No population has a significant difference.")

    st.pyplot(analysis.make_boxplot(responder_data))

    st.subheader("Statistics for each population")
    st.dataframe(comparison.round(4), width="stretch")
    st.caption("t-test for each population. Adjusted p-value = p-value x 5. "
               "Significant if adjusted p-value < 0.05.")

# Part 4: baseline samples
with part4_tab:
    st.header("Baseline samples")
    st.caption("Melanoma PBMC samples at time 0, treated with miraclib")

    baseline_samples = analysis.get_baseline_samples()

    total_column, average_column = st.columns(2)
    total_column.metric("Baseline samples", len(baseline_samples))
    average_column.metric(
        "Average B cells (melanoma male responders at time 0)",
        f"{analysis.get_average_b_cells():.2f}")

    # One small chart for each question Bob asked
    project_column, response_column, sex_column = st.columns(3)
    with project_column:
        st.subheader("Samples per project")
        st.bar_chart(analysis.count_samples_per_project(baseline_samples))
    with response_column:
        st.subheader("Subjects by response")
        st.bar_chart(analysis.count_subjects_per_response(baseline_samples))
    with sex_column:
        st.subheader("Subjects by sex")
        st.bar_chart(analysis.count_subjects_per_sex(baseline_samples))

    st.subheader("All baseline samples")
    st.dataframe(baseline_samples, width="stretch")
    st.download_button("Download as CSV", baseline_samples.to_csv(index=False),
                       file_name="baseline_samples.csv", mime="text/csv")
