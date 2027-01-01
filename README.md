# LLM Automated EDA

Explores a CSV file and writes a short report with tables and charts. A language model can choose which analyses to run, or you can use the standard set without one.

![Correlation heatmap from the example report](examples/penguins/04-correlation.png)

See the [example report](examples/penguins/report.md) on 344 penguins.

## How it works

1. The file is loaded, and the overview, number summary and missing values are measured on every row.
2. The model gets a summary of the columns and returns a plan in JSON.
3. The plan is checked. Steps that do not fit the data are skipped, and an invalid plan is replaced by the standard one.
4. The chosen analyses run, and the results go into `report.md`.

The model can choose from correlation, outliers, histograms, category counts and group comparisons. It never writes code, and it does not calculate or describe the results.

## What is sent to the model

For each column: its name, type, share of missing values, number of different values and, for numbers, the minimum, median and maximum. Rows and text values are not sent. With `--no-llm`, nothing is sent.

## Run it

You need Python 3.12 or later.

```bash
git clone https://github.com/bayesed-opinion/llm-automated-eda.git
cd llm-automated-eda
pip install -r requirements.txt
python -m eda examples/penguins.csv --out report/ --no-llm
```

To let a model choose the analyses, set these variables and leave out `--no-llm`:

| Variable | Meaning |
| --- | --- |
| `LLM_API_KEY` | Your key |
| `LLM_MODEL` | Model name, `gpt-4o-mini` by default |
| `LLM_API_URL` | Address of any service with OpenAI's chat completions format. The default is OpenAI |

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

The tests use a stand-in for the model.

## Layout

| Path | Contents |
| --- | --- |
| `eda/plan.py` | The analyses a plan may contain, and the checks |
| `eda/analyses.py` | The analyses and charts |
| `eda/llm.py` | The request to the model |
| `eda/report.py` | Writes the report |
| `examples/` | Example data and reports |

## Limitations

- It reads CSV files that fit in memory.
- Dates are treated as text.
- Numeric ids are analysed like any other number unless the model leaves them out.

## Licence

[MIT](LICENSE)
