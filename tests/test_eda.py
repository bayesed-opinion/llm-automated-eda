import json

import numpy as np
import pandas as pd
import pytest
import requests

from eda.__main__ import explore, load, main
from eda.analyses import missing_values, outliers, overview
from eda.llm import ModelError, ask, choose_steps, describe_columns


@pytest.fixture
def data():
    size = np.arange(40.0)
    table = pd.DataFrame(
        {
            "size": size,
            "weight": size * 2 + 1,
            "kind": ["cat", "dog"] * 20,
            "owner": [f"Person {i}" for i in range(40)],
        }
    )
    table.loc[:9, "weight"] = np.nan
    table.loc[39, "size"] = 5000
    return table


@pytest.fixture
def csv(data, tmp_path):
    path = tmp_path / "pets.csv"
    data.to_csv(path, index=False)
    return path


def fake_model(*steps):
    return lambda data: choose_steps(data, ask=lambda messages: json.dumps({"steps": steps}))


def test_missing_values_are_measured_before_anything_is_dropped(data):
    section = missing_values(data)
    assert section.table.to_dict("records") == [{"column": "weight", "missing": 10, "percent": 25.0}]
    assert "25.0% of rows" in section.text
    assert overview(data).text.startswith("40 rows")


def test_outliers(data):
    counts = outliers(data, None).table.set_index("column")["outside"]
    assert counts.to_dict() == {"size": 1, "weight": 0}


def test_standard_report(csv, tmp_path):
    path, notes = explore(csv, tmp_path / "out", use_model=False)
    report = path.read_text(encoding="utf-8")
    assert notes == []
    assert "| weight | 10 | 25 |" in report
    for name in ("correlation", "distribution-of-size", "counts-of-kind", "size-by-kind"):
        (chart,) = path.parent.glob(f"*{name}.png")
        assert f"({chart.name})" in report


def test_model_chooses_from_the_fixed_analyses(csv, tmp_path):
    model = fake_model(
        {"analysis": "group_comparison", "column": "size", "by": "kind", "reason": "Compare | <b>kinds</b>"},
        {"analysis": "histogram", "column": "owner"},
        {"analysis": "histogram", "column": "missing"},
        {"analysis": "group_comparison", "column": "size", "by": "owner"},
    )
    path, notes = explore(csv, tmp_path / "out", choose=model)
    report = path.read_text(encoding="utf-8")
    assert "size by kind" in report
    assert "Compare \\| &lt;b>kinds" in report
    assert sum(note.startswith("Skipped") for note in notes) == 3


@pytest.mark.parametrize(
    "reply",
    [
        "Error: 401 - Unauthorized",
        "import os; os.remove('x')",
        '{"steps": []}',
        '{"steps": [{"analysis": "python", "code": "print(1)"}]}',
        '{"steps": [{"analysis": "correlation", "code": "print(1)"}]}',
    ],
)
def test_other_replies_are_never_run(csv, tmp_path, reply):
    path, notes = explore(csv, tmp_path / "out", choose=lambda data: choose_steps(data, ask=lambda m: reply))
    assert "not valid" in notes[0]
    assert "## Correlation" in path.read_text(encoding="utf-8")


def test_model_sees_summaries_and_no_text_values(data):
    sent = json.dumps(describe_columns(data))
    assert "weight" in sent
    assert "Person" not in sent and "cat" not in sent


class Response:
    def __init__(self, status, content="{}"):
        self.status_code, self.content = status, content

    def json(self):
        return {"choices": [{"message": {"content": self.content}}]}


def answers(*responses):
    queue = list(responses)

    def post(url, **options):
        assert options["timeout"]
        answer = queue.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return answer

    return post, queue


def test_temporary_failures_are_retried(monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "test")
    post, queue = answers(requests.Timeout(), Response(503), Response(200, "done"))
    assert ask([], post, wait=lambda seconds: None) == "done"
    assert queue == []


@pytest.mark.parametrize(
    "responses, message", [([Response(401)], "401"), ([Response(429)] * 3, "3 attempts")]
)
def test_failures_are_reported(monkeypatch, responses, message):
    monkeypatch.setenv("LLM_API_KEY", "test")
    post, queue = answers(*responses)
    with pytest.raises(ModelError, match=message):
        ask([], post, wait=lambda seconds: None)
    assert queue == []


def test_missing_key_falls_back_with_a_message(csv, tmp_path, monkeypatch, capsys):
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    main([str(csv), "--out", str(tmp_path / "out")])
    assert "LLM_API_KEY is not set" in capsys.readouterr().out


@pytest.mark.parametrize("content", ["name\nana\nbo\n", "a,b\n1,\n1,\n", "x|y,z\n1,2\n3,5\n"])
def test_small_tables(tmp_path, content):
    path = tmp_path / "small.csv"
    path.write_text(content, encoding="utf-8")
    assert explore(path, tmp_path / "out", use_model=False)[0].exists()


def test_other_encodings(tmp_path):
    path = tmp_path / "old.csv"
    path.write_bytes("name,n\nJosé,1\n".encode("cp1252"))
    assert load(path)["name"].tolist() == ["José"]


@pytest.mark.parametrize("content", [None, ""])
def test_unreadable_files(tmp_path, content):
    path = tmp_path / "none.csv"
    if content is not None:
        path.write_text(content)
    with pytest.raises(SystemExit):
        main([str(path), "--out", str(tmp_path / "out"), "--no-llm"])
