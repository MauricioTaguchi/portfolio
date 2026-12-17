# Sales validation and revision history in Python

Maurício Taguchi

Extract the ZIP into a new folder and open a terminal there. Keep `csv-validation/`, `revisions/` and `run_examples.py` together. The examples use synthetic data and run on Python 3.11 or later with just the standard library.

On Windows, run `py -B run_examples.py`. On macOS or Linux, run `python3 -B run_examples.py`.

## What to expect

The runner starts 39 CSV tests and eight revision tests. Some systems restrict the creation of links. If that happens, the test log lists any cases it skipped.

The valid CSV returns 0. The invalid CSV returns 1 because it has five warnings in six records. The runner checks both outcomes, compares the saved JSON with the printed report and verifies that the input files kept their original hashes. The summary ends with `"source_files_unchanged": true`.

In the revision example, a request restores the original contents as revision 3. Someone then edits the file. Repeating the same request returns the receipt for revision 3 and leaves revision 4 active. The example keeps its history in memory.

## Keeping a report

By default, the runner deletes its temporary report on exit. To keep a copy, use a new directory. Replace `python` with your usual Python command if needed.

```sh
mkdir results-01
python -B run_examples.py --output-dir results-01
```

Open `results-01/invalid-report.json`. For a second run, choose a different directory. The runner refuses to replace an existing report.

## Further reading

- [How a repeated order ID changes the total](https://mauriciotaguchi.com.br/blog/csv-validation.html)
- [What a retry does to revision history](https://mauriciotaguchi.com.br/blog/data-revisions.html)
- [Download the CSV exercises](https://mauriciotaguchi.com.br/blog/downloads/learning-plan.md)

The file `SHA256SUMS.txt` contains the SHA-256 digest of every other file in this archive.
