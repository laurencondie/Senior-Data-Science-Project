"""Search questions, inspect value labels, and decode BRFSS columns."""
from pathlib import Path
import json
import pandas as pd


class BRFSSExplorer:
    def __init__(self, data_path=None, metadata_path=None):
        self.project_root = Path(__file__).resolve().parent.parent
        self.data_path = Path(data_path) if data_path else None
        if metadata_path is None:
            candidates = [
                self.project_root / "metadata" / "brfss_2025_questions.json",
                self.project_root / "brfss_tools" / "metadata" / "brfss_2025_questions.json",
            ]
            metadata_path = next((p for p in candidates if p.exists()), candidates[0])
        path = Path(metadata_path)
        if not path.exists():
            raise FileNotFoundError(
                f"Metadata file not found: {path}. Run python build_metadata.py first."
            )
        if path.suffix.lower() == ".json":
            records = json.loads(path.read_text(encoding="utf-8"))
        elif path.suffix.lower() == ".csv":
            records = pd.read_csv(path).fillna("").to_dict("records")
            for record in records:
                if isinstance(record.get("value_labels"), str):
                    record["value_labels"] = json.loads(record["value_labels"])
        else:
            raise ValueError("Metadata must be a .json or .csv file")
        if isinstance(records, dict):
            records = list(records.values())
        self.questions = {item["variable"].upper(): item for item in records}
        self._data = None

    def get_question(self, variable):
        record = self._record(variable)
        return record.get("question") or record.get("label", "")

    def get_details(self, variable):
        return dict(self._record(variable))

    def get_value_labels(self, variable):
        return dict(self._record(variable).get("value_labels", {}))

    def search_questions(self, phrase):
        phrase = phrase.strip().casefold()
        if not phrase:
            raise ValueError("Please provide a search phrase")
        hits = []
        for record in self.questions.values():
            haystack = " ".join(str(record.get(k, "")) for k in
                                ("variable", "label", "section", "question", "prologue"))
            if phrase in haystack.casefold():
                hits.append({k: record.get(k, "") for k in
                             ("variable", "label", "section", "question")})
        return pd.DataFrame(hits, columns=["variable", "label", "section", "question"])

    def load_data(self):
        if self.data_path is None:
            raise ValueError("Pass data_path='LLCP2025.XPT' to load survey responses")
        if not self.data_path.exists():
            raise FileNotFoundError(f"BRFSS data file not found: {self.data_path}")
        if self._data is None:
            self._data = pd.read_sas(self.data_path, format="xport")
            self._data.columns = [str(c).upper() for c in self._data.columns]
        return self._data

    def decode_variable(self, variable, data=None):
        if data is None:
            data = self.load_data()
        key = variable.upper()
        if key not in data.columns:
            raise KeyError(f"Column {variable!r} not found in dataset")
        labels = self.get_value_labels(variable)
        def normalize(value):
            if pd.isna(value):
                return pd.NA
            if isinstance(value, bytes):
                value = value.decode("utf-8", errors="replace")
            if isinstance(value, (float, int)) and float(value).is_integer():
                return str(int(value))
            return str(value).strip()
        values = data[key].map(normalize)
        return values.map(lambda value: labels.get(value, value) if pd.notna(value) else pd.NA)

    def _record(self, variable):
        key = variable.upper()
        if key not in self.questions:
            raise KeyError(f"Unknown variable {variable!r}; use search_questions()")
        return self.questions[key]
