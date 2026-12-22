import datetime
import decimal
import unittest
from unittest.mock import patch
from tests.helpers import load_tool, make_meta, parse_value

class SimulationTests(unittest.TestCase):
    def setUp(self):
        self.tool = load_tool()
        self.meta = [make_meta("ID", "NUMBER", False, precision=10, scale=0), make_meta("CHANNEL")]
        self.cfg = {"ID": {"mode": "number_sequence", "min": "0", "max": "10000", "start": "1", "step": "1", "unique": True},
                    "CHANNEL": {"mode": "choices", "choices": "DEMO_A\nDEMO_B\nDEMO_C"}}
    def generate(self, count=100, seed=42, cfg=None, relations=None):
        return self.tool._sim_generate("Oracle", self.meta, cfg or self.cfg, count, seed,
                [{"name": "PK_ID", "primary": True, "columns": ["ID"]}], parse_value, relations)
    def test_import_does_not_start_server(self):
        with patch("subprocess.Popen") as popen, patch("socket.create_connection") as connect:
            load_tool()
        popen.assert_not_called()
        connect.assert_not_called()
    def test_seed_reproducible(self):
        self.assertEqual(self.generate(), self.generate())
    def test_different_seed_changes_random_values(self):
        self.assertNotEqual(self.generate(seed=42)[0], self.generate(seed=43)[0])
    def test_sequence_and_unique(self):
        rows, _ = self.generate()
        self.assertEqual(rows[0]["ID"], "1")
        self.assertEqual(rows[-1]["ID"], "100")
        self.assertEqual(len({r["ID"] for r in rows}), 100)
    def test_candidates_only(self):
        rows, _ = self.generate()
        self.assertTrue(all(r["CHANNEL"] in {"DEMO_A", "DEMO_B", "DEMO_C"} for r in rows))
    def test_full_5000_rows(self):
        rows, _ = self.generate(count=5000)
        self.assertEqual(len(rows), 5000)
        self.assertEqual(len({r["ID"] for r in rows}), 5000)
    def test_too_many_rows(self):
        with self.assertRaises(ValueError):
            self.generate(count=5001)
    def test_missing_required_field(self):
        with self.assertRaises(ValueError):
            self.generate(cfg={"CHANNEL": self.cfg["CHANNEL"]})
    def test_random_step_list_is_cumulative(self):
        cfg = dict(self.cfg)
        cfg["ID"] = dict(cfg["ID"], step_mode="random", step_source="list", step_values="1,3,7")
        rows, _ = self.generate(cfg=cfg)
        values = [int(r["ID"]) for r in rows]
        self.assertTrue(all(b-a in {1, 3, 7} for a, b in zip(values, values[1:])))
    def test_null_and_literal_null_distinct(self):
        meta = [make_meta("C")]
        rows, _ = self.tool._sim_generate("Oracle", meta, {"C": {"mode": "fixed", "value": "<TEXT><NULL>"}}, 10, 42, [], parse_value)
        self.assertEqual({r["C"] for r in rows}, {"<TEXT><NULL>"})
    def test_null_not_allowed(self):
        with self.assertRaises(ValueError):
            self.tool._sim_generate("Oracle", [make_meta("ID", "NUMBER", False)], {"ID": {"mode": "null"}}, 2, 42, [], parse_value)
    def test_numeric_relation(self):
        meta = [make_meta("ORDER_QTY", "NUMBER", False), make_meta("SHIPPED_QTY", "NUMBER", False)]
        cfg = {m["name"]: {"mode": "number_random", "min": "0", "max": "1000", "decimals": 0} for m in meta}
        rules = [{"left": "SHIPPED_QTY", "right": "ORDER_QTY", "op": "<=", "unit": "value"}]
        rows, _ = self.tool._sim_generate("Oracle", meta, cfg, 100, 42, [], parse_value, rules)
        self.assertTrue(all(decimal.Decimal(r["SHIPPED_QTY"]) <= decimal.Decimal(r["ORDER_QTY"]) for r in rows))
    def test_derived_time_chain(self):
        meta = [make_meta(name, "DATE", False) for name in ["ORDER_T", "SHIP_T", "DELIVERY_T"]]
        cfg = {m["name"]: {"mode": "date_random", "min": "2026-01-01 00:00:00", "max": "2027-01-01 00:00:00"} for m in meta}
        cfg["ORDER_T"] = dict(cfg["ORDER_T"], mode="date_sequence", start="2026-01-01 00:00:00", step="60")
        rules = [{"mode": "derive", "left": "ORDER_T", "right": "SHIP_T", "unit": "seconds", "offset_spec": {"step": "60"}},
                 {"mode": "derive", "left": "SHIP_T", "right": "DELIVERY_T", "unit": "days", "offset_spec": {"step": "1"}}]
        rows, _ = self.tool._sim_generate("Oracle", meta, cfg, 100, 42, [], parse_value, rules)
        self.assertTrue(all(datetime.datetime.fromisoformat(r["ORDER_T"]) < datetime.datetime.fromisoformat(r["SHIP_T"]) < datetime.datetime.fromisoformat(r["DELIVERY_T"]) for r in rows))
    def test_derived_cycle_rejected(self):
        meta = [make_meta("A", "NUMBER"), make_meta("B", "NUMBER")]
        cfg = {m["name"]: {"mode": "fixed", "value": "1"} for m in meta}
        rules = [{"mode": "derive", "left": "A", "right": "B", "unit": "value", "offset_spec": {"step": "1"}},
                 {"mode": "derive", "left": "B", "right": "A", "unit": "value", "offset_spec": {"step": "1"}}]
        with self.assertRaises(ValueError):
            self.tool._sim_generate("Oracle", meta, cfg, 2, 42, [], parse_value, rules)
    def test_strict_relation_cycle_rejected(self):
        meta = [make_meta("A", "NUMBER"), make_meta("B", "NUMBER")]
        cfg = {m["name"]: {"mode": "fixed", "value": "1"} for m in meta}
        with self.assertRaises(ValueError):
            self.tool._sim_generate("Oracle", meta, cfg, 2, 42, [], parse_value,
                [{"left": "A", "right": "B", "op": "<"}, {"left": "B", "right": "A", "op": "<="}])

if __name__ == "__main__":
    unittest.main()
