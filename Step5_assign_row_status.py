
import argparse
from pathlib import Path
import re
import sys
import pandas as pd

ALLOWED_STATUSES = {
    "loaded",
    "loaded_with_correction",
    "set_aside",
    "pending_review"
}

TEST_DEMO_PATTERN = re.compile(
    r"\b(demo|test|test entry)\b",
    re.IGNORECASE
)


def find_test_demo(row):
    """Find columns containing TEST or DEMO text."""
    matches = []

    for column, value in row.items():
        if value and TEST_DEMO_PATTERN.search(str(value)):
            matches.append(column)

    return ", ".join(matches)


def main():
    parser = argparse.ArgumentParser(
        description="HarvestIQ Step 5: Assign row statuses"
    )

    parser.add_argument("input_csv")
    parser.add_argument("--decisions", default=None)

    args = parser.parse_args()

    input_path = Path(args.input_csv)

    if not input_path.exists():
        sys.exit(f"ERROR: File not found: {input_path}")

    # Read original transaction data
    source = pd.read_csv(
        input_path,
        dtype=str,
        keep_default_na=False
    )

    original_count = len(source)

    if original_count == 0:
        sys.exit("ERROR: No transaction rows found.")

    # Create output without changing original transaction values
    result = source.copy()

    # Header is line 1; first transaction is line 2
    result.insert(
        0,
        "source_row_number",
        range(2, original_count + 2)
    )

    # Default status
    result["row_status"] = "loaded"

    result["status_reason"] = (
        "No TEST/DEMO marker detected; retained pending normal validation."
    )

    result["review_match_fields"] = ""

    # Identify TEST/DEMO candidates
    candidate_mask = source.apply(
        lambda row: bool(find_test_demo(row)),
        axis=1
    )

    for idx in source.index[candidate_mask]:

        fields = find_test_demo(source.loc[idx])

        result.at[idx, "row_status"] = "pending_review"

        result.at[idx, "status_reason"] = (
            "Contains TEST/DEMO text; human confirmation required."
        )

        result.at[idx, "review_match_fields"] = fields

    # Apply manually reviewed decisions, if supplied
    if args.decisions:

        decisions_path = Path(args.decisions)

        if not decisions_path.exists():
            sys.exit("ERROR: Decisions file not found.")

        decisions = pd.read_csv(
            decisions_path,
            dtype=str,
            keep_default_na=False
        )

        required = {
            "source_row_number",
            "status",
            "reason"
        }

        missing = required - set(decisions.columns)

        if missing:
            sys.exit(
                "Missing columns: " + ", ".join(sorted(missing))
            )

        if decisions["source_row_number"].duplicated().any():
            sys.exit("ERROR: Duplicate source row numbers in decisions.")

        valid_rows = set(
            result["source_row_number"].astype(str)
        )

        for _, decision in decisions.iterrows():

            row_number = decision["source_row_number"].strip()
            status = decision["status"].strip()
            reason = decision["reason"].strip()

            if row_number not in valid_rows:
                sys.exit(f"Unknown source row: {row_number}")

            if status not in ALLOWED_STATUSES:
                sys.exit(f"Invalid status: {status}")

            if not reason:
                sys.exit(
                    f"Written reason required for row {row_number}"
                )

            idx = int(row_number) - 2

            result.at[idx, "row_status"] = status
            result.at[idx, "status_reason"] = reason

    # Reconciliation
    output_count = len(result)

    status_counts = result["row_status"].value_counts().to_dict()

    accounted_count = sum(status_counts.values())

    if output_count != original_count:
        sys.exit("ERROR: Output row count does not match source.")

    if accounted_count != original_count:
        sys.exit("ERROR: Some rows are not accounted for.")

    # Output files
    output_path = input_path.with_name(
        input_path.stem + "_with_status.csv"
    )

    review_path = input_path.with_name(
        input_path.stem + "_review_candidates.csv"
    )

    summary_path = input_path.with_name(
        input_path.stem + "_status_summary.txt"
    )

    result.to_csv(output_path, index=False)

    result[
        result["row_status"] == "pending_review"
    ].to_csv(review_path, index=False)

    # Create summary report
    with summary_path.open("w", encoding="utf-8") as f:

        f.write("HARVESTIQ STEP 5 SUMMARY\n")
        f.write("========================\n")

        f.write(f"Source rows: {original_count}\n")
        f.write(f"Output rows: {output_count}\n")
        f.write(f"Accounted rows: {accounted_count}\n")

        f.write(
            f"Reconciliation: "
            f"{'PASS' if original_count == output_count == accounted_count else 'FAIL'}\n"
        )

        f.write("\nStatus counts:\n")

        for status in sorted(ALLOWED_STATUSES):
            f.write(
                f"{status}: {status_counts.get(status, 0)}\n"
            )

        f.write(
            f"\nReview candidates: {int(candidate_mask.sum())}\n"
        )

        f.write(
            "\nNote: TEST/DEMO candidates require human review. "
            "They are not automatically deleted or set aside.\n"
        )

        f.write(
            "\nNote: loaded means retained at this stage, "
            "not fully validated.\n"
        )

    # Display results
    print("\n--- HARVESTIQ STEP 5 ---")

    print(f"Input rows:         {original_count}")
    print(f"Output rows:        {output_count}")
    print(f"Accounted rows:     {accounted_count}")

    print("\nStatus counts:")

    for status in sorted(ALLOWED_STATUSES):
        print(
            f"{status:24s}: {status_counts.get(status, 0)}"
        )

    print(f"\nReview candidates: {int(candidate_mask.sum())}")

    print("\nCreated files:")
    print(output_path)
    print(review_path)
    print(summary_path)


if __name__ == "__main__":
    main()
