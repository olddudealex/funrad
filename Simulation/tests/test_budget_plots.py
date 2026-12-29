import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import blocks  # noqa: F401  (registers block types)
import budget_plots as bp
from config import ConfigurationError, load_configuration, validate_configuration
from graph.node_graph import NodeGraph

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "reference_reva.toyradar"


def sections(document):
    graph = NodeGraph()
    graph.from_dict(document)
    graph.run()
    return {s["title"]: [e["label"] for e in s["entries"]] for s in graph.get_budget_plots()}


class BudgetPlotTests(unittest.TestCase):
    def setUp(self):
        self.document, _ = load_configuration(FIXTURE, require_connected=False)

    def block(self, document, block_id):
        return next(b for b in document["blocks"] if b["id"] == block_id)

    def test_auto_assignment_splits_rf_lo_if(self):
        plots = sections(self.document)
        self.assertEqual(list(plots), ["RF path", "LO path", "IF path"])
        lo = plots["LO path"]
        self.assertTrue(lo[0].endswith(")"), "LO path starts at the tap into it")
        for block_id in ("lo_level_trim", "lo_split", "lo_split_a", "lo_split_b"):
            self.assertIn(self.block(self.document, block_id)["name"], lo)
        self.assertIn(self.block(self.document, "source_divider")["name"], plots["RF path"])
        self.assertIn(self.block(self.document, "adc")["name"], plots["IF path"])

    def test_manual_assignment_moves_block_and_adds_entry_level(self):
        doc = copy.deepcopy(self.document)
        doc["budget_plots"] = ["RF path", "Receiver", "LO path", "IF path"]
        self.block(doc, "rx_lna")["budget_plot"] = "Receiver"
        validate_configuration(doc, require_connected=False)
        plots = sections(doc)
        lna = self.block(doc, "rx_lna")["name"]
        self.assertNotIn(lna, plots["RF path"])
        receiver = plots["Receiver"]
        self.assertEqual(receiver[-1], lna)
        self.assertEqual(len(receiver), 2, "entry level from the RX antenna, then the LNA")
        self.assertEqual(list(plots), ["RF path", "Receiver", "LO path", "IF path"])

    def test_hidden_block_is_not_drawn_and_not_used_as_entry(self):
        doc = copy.deepcopy(self.document)
        target = self.block(doc, "target")
        target["budget_plot"] = bp.HIDDEN
        plots = sections(doc)
        self.assertFalse(any(label.startswith(target["name"]) for rows in plots.values() for label in rows))

    def test_mixed_domains_are_split(self):
        doc = copy.deepcopy(self.document)
        doc["budget_plots"] = ["Mine"]
        self.block(doc, "rx_lna")["budget_plot"] = "Mine"
        self.block(doc, "adc")["budget_plot"] = "Mine"
        plots = sections(doc)
        self.assertIn("Mine (RF)", plots)
        self.assertIn("Mine (IF)", plots)

    def test_builtins_always_present_and_validation(self):
        self.assertEqual(bp.plot_names({"budget_plots": ["X"]}), ["X", *bp.BUILTIN_PLOTS])
        doc = copy.deepcopy(self.document)
        self.block(doc, "rx_lna")["budget_plot"] = "Nowhere"
        with self.assertRaises(ConfigurationError):
            validate_configuration(doc, require_connected=False)
        doc = copy.deepcopy(self.document)
        doc["budget_plots"] = ["A", "A"]
        with self.assertRaises(ConfigurationError):
            validate_configuration(doc, require_connected=False)

    def test_rename_and_remove_follow_assignments(self):
        doc = copy.deepcopy(self.document)
        doc["budget_plots"] = ["Old"]
        self.block(doc, "rx_lna")["budget_plot"] = "Old"
        bp.rename(doc, "Old", "New")
        self.assertEqual(self.block(doc, "rx_lna")["budget_plot"], "New")
        bp.remove(doc, "New")
        self.assertNotIn("budget_plot", self.block(doc, "rx_lna"))
        with self.assertRaises(ValueError):
            bp.remove(doc, "RF path")
        validate_configuration(doc, require_connected=False)

    def test_assignment_round_trips_through_block_dict(self):
        graph = NodeGraph()
        doc = copy.deepcopy(self.document)
        doc["budget_plots"] = ["Receiver"]
        self.block(doc, "rx_lna")["budget_plot"] = "Receiver"
        graph.from_dict(doc)
        saved = graph.to_dict()
        self.assertEqual(self.block(saved, "rx_lna")["budget_plot"], "Receiver")
        self.assertNotIn("budget_plot", self.block(saved, "adc"))
        self.assertEqual(saved["budget_plots"], ["Receiver"])


if __name__ == "__main__":
    unittest.main()
