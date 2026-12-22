import datetime
import decimal
import importlib.util
import io
from pathlib import Path
from openpyxl import Workbook

SOURCE_FILE = Path(__file__).resolve().parents[1] / "database_tool_v12.py"

def load_tool():
    spec = importlib.util.spec_from_file_location("database_tool_under_test", SOURCE_FILE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def make_meta(name, kind="VARCHAR2", nullable=True, length=64, precision=None, scale=None, database="Oracle"):
    return {"name": name, "type": kind, "nullable": ("YES" if nullable else "NO") if database == "MySQL" else ("Y" if nullable else "N"),
            "char_length": length, "precision": precision, "scale": scale, "editable": True, "default": None,
            "identity": "NO", "virtual": "NO", "extra": "", "generation": ""}

def parse_value(value, meta):
    # A fixture validator for pure-engine tests, NOT a replacement for production DB parsers.
    if value == "<NULL>":
        if meta["nullable"] not in {"Y", "YES"}:
            raise ValueError("NULL not allowed")
        return None
    if value == "<EMPTY>":
        return ""
    if value.startswith("<TEXT>"):
        value = value[6:]
    kind = meta["type"].upper()
    if kind in {"NUMBER", "DECIMAL", "INT", "BIGINT"}:
        result = decimal.Decimal(value)
        if not result.is_finite():
            raise ValueError("finite number required")
        if meta.get("scale") is not None:
            unit = decimal.Decimal(1).scaleb(-meta["scale"])
            if result.quantize(unit, context=decimal.Context(prec=180)) != result:
                raise ValueError("scale mismatch")
        return result
    if kind in {"DATE", "DATETIME"} or kind.startswith("TIMESTAMP"):
        result = datetime.datetime.fromisoformat(value)
        if kind == "DATE" and result.microsecond:
            raise ValueError("DATE precision mismatch")
        return result
    if meta.get("char_length") and len(value) > meta["char_length"]:
        raise ValueError("text too long")
    return value

def workbook_bytes(headers, rows, text=True):
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "候选值"
    sheet.append(headers)
    for row in rows:
        sheet.append(row)
    if text:
        for row in sheet:
            for cell in row:
                cell.data_type = "s"
                cell.number_format = "@"
    out = io.BytesIO()
    workbook.save(out)
    workbook.close()
    return out.getvalue()

def excel_export(frame):
    return workbook_bytes(list(frame.columns), list(frame.itertuples(index=False, name=None)))

class FakeConnection:
    def __init__(self):
        self.rows = []
        self.saved = []
        self.commits = 0
        self.rollbacks = 0
        self.lose_commit_reply = False
    def rollback(self):
        self.rollbacks += 1
        self.rows = list(self.saved)
    def commit(self):
        self.commits += 1
        self.saved = list(self.rows)
        if self.lose_commit_reply:
            raise ConnectionError("mock lost commit reply")
