import copy
import unittest
import pandas as pd
from tests.helpers import load_tool, make_meta, parse_value, workbook_bytes, excel_export, FakeConnection

class FilesAndTransactionTests(unittest.TestCase):
    def setUp(self):
        self.tool = load_tool()
        self.meta = make_meta("CHANNEL")
        self.target = '"DEMO"."TABLE_A"'
    def read(self, data, meta=None, target=None):
        return self.tool._sim_read_candidate_excel(data, "Oracle", target or self.target, meta or self.meta, parse_value)
    def test_candidate_template_header(self):
        from openpyxl import load_workbook
        import io
        data = self.tool._sim_candidate_template("Oracle", self.target, self.meta, excel_export)
        workbook = load_workbook(io.BytesIO(data))
        self.assertEqual(workbook["候选值"]["A1"].value, "CHANNEL")
        self.assertEqual(workbook["_候选模板关联"].sheet_state, "veryHidden")
        workbook.close()
    def test_candidate_values_leading_zero_and_markers(self):
        result = self.read(workbook_bytes(["CHANNEL"], [["DEMO_A"], ["00123"], ["<NULL>"], ["<TEXT><NULL>"], [None]]))
        self.assertEqual(result["text"].splitlines(), ["DEMO_A", "00123", "<NULL>", "<TEXT><NULL>"])
    def test_candidate_formula_rejected(self):
        with self.assertRaises(ValueError):
            self.read(workbook_bytes(["CHANNEL"], [["=1+1"]], text=False))
    def test_candidate_multiline_rejected(self):
        with self.assertRaises(ValueError):
            self.read(workbook_bytes(["CHANNEL"], [["A\nB"]]))
    def test_candidate_multi_column_selection(self):
        result = self.read(workbook_bytes(["NOTE", "CHANNEL"], [["X", "DEMO_A"], ["Y", "DEMO_B"]]))
        self.assertEqual(result["text"], "DEMO_A\nDEMO_B")
    def test_empty_candidate_template_rejected(self):
        data = self.tool._sim_candidate_template("Oracle", self.target, self.meta, excel_export)
        with self.assertRaises(ValueError):
            self.read(data)
    def test_wrong_candidate_target_rejected(self):
        data = self.tool._sim_candidate_template("Oracle", self.target, self.meta, excel_export)
        with self.assertRaises(ValueError):
            self.read(data, target='"DEMO"."TABLE_B"')
    def test_linked_insert_template_readable(self):
        class Upload:
            name = "sample.xlsx"
            def __init__(self, data): self.data = data
            def getvalue(self): return self.data
        meta = [self.meta]
        data = self.tool._insert_linked_template(excel_export(pd.DataFrame([{"CHANNEL": "DEMO_A"}])), "Oracle", self.target, meta)
        self.tool._insert_validate_template(Upload(data), "Oracle", self.target, meta)
        with self.assertRaises(ValueError):
            self.tool._insert_validate_template(Upload(data), "Oracle", '"DEMO"."OTHER"', meta)
    def frame_case(self):
        meta = [make_meta("ID", "NUMBER", False, precision=10, scale=0), make_meta("CHANNEL")]
        frame = pd.DataFrame([{"ID": "1", "CHANNEL": "DEMO_A"}, {"ID": "2", "CHANNEL": "<NULL>"}])
        return meta, frame
    def test_direct_insert_commits_once(self):
        meta, frame = self.frame_case()
        connection = FakeConnection()
        def insert(current, batch):
            connection.rows.extend(batch)
            return [{"字段": "ID", "原值": "[行不存在]", "更新后值": "1", "状态": "已新增"}]
        result = self.tool._sim_insert_transaction("Oracle", frame, meta, lambda: copy.deepcopy(meta), parse_value, insert, connection)
        self.assertEqual(result["status"], "committed")
        self.assertEqual(connection.commits, 1)
        self.assertEqual(len(connection.rows), 2)
    def test_direct_insert_structure_changed_no_write(self):
        meta, frame = self.frame_case()
        changed = copy.deepcopy(meta)
        changed[1]["char_length"] = 100
        connection = FakeConnection()
        def insert(current, batch):
            self.fail("must not write")
        result = self.tool._sim_insert_transaction("Oracle", frame, meta, lambda: changed, parse_value, insert, connection)
        self.assertEqual(result["status"], "failed")
        self.assertEqual(connection.commits, 0)
    def test_partial_insert_rolls_back(self):
        meta, frame = self.frame_case()
        connection = FakeConnection()
        def insert(current, batch):
            connection.rows.append(batch[0])
            raise ValueError("mock constraint failure")
        result = self.tool._sim_insert_transaction("Oracle", frame, meta, lambda: meta, parse_value, insert, connection)
        self.assertEqual(result["status"], "failed")
        self.assertEqual(connection.rows, [])
    def test_commit_reply_lost_is_uncertain(self):
        meta, frame = self.frame_case()
        connection = FakeConnection()
        connection.lose_commit_reply = True
        def insert(current, batch):
            connection.rows.extend(batch)
            return []
        result = self.tool._sim_insert_transaction("Oracle", frame, meta, lambda: meta, parse_value, insert, connection)
        self.assertEqual(result["status"], "uncertain")
        self.assertEqual(len(connection.rows), 2)

if __name__ == "__main__":
    unittest.main()
