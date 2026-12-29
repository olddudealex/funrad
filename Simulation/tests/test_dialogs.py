import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import dearpygui.dearpygui as dpg
from app import App
from scenario import ConfigurationSession


class ConfirmationDialogTests(unittest.TestCase):
    def setUp(self):
        dpg.create_context()
        self.app = App.__new__(App)
        self.confirmed = []

    def tearDown(self):
        dpg.destroy_context()

    def open(self):
        self.app._confirm_dialog('Delete scenario?', lambda: self.confirmed.append(True))
        return dpg.get_alias_id('_confirm_dlg')

    def button_callback(self, label, tag='_confirm_dlg'):
        for child in dpg.get_item_children(tag, 1):
            for button in dpg.get_item_children(child, 1) or []:
                configuration = dpg.get_item_configuration(button)
                if configuration.get('label') == label:
                    return configuration['callback']
        self.fail(f'Missing {label} button')

    def test_duplicate_open_and_repeated_confirmation(self):
        first = self.open()
        self.assertEqual(first, self.open())
        confirm = self.button_callback('Yes')
        confirm()
        confirm()
        self.assertEqual([True], self.confirmed)
        self.assertFalse(dpg.does_item_exist('_confirm_dlg'))

    def test_cancel_and_window_close_allow_reopening(self):
        self.open()
        self.button_callback('Cancel')()
        self.open()
        dpg.get_item_configuration('_confirm_dlg')['on_close']()
        self.assertFalse(dpg.does_item_exist('_confirm_dlg'))
        self.open()
        self.assertEqual([], self.confirmed)

    def test_hidden_dialog_and_stale_callback(self):
        first = self.open()
        stale_confirm = self.button_callback('Yes')
        dpg.configure_item(first, show=False)
        second = self.open()
        self.assertNotEqual(first, second)
        stale_confirm()
        self.assertTrue(dpg.does_item_exist(second))
        self.assertEqual([], self.confirmed)

    def test_scenario_delete_reuses_editor_and_cancel_restores_it(self):
        app = self.app
        app._session = ConfigurationSession(dict(blocks=[], scenarios=[
            dict(id='test', label='Test scenario', overrides={})]))
        app._session.select('test')
        app._unsaved = False
        app._refresh_scenario_selector = lambda: None
        app._rebuild_effective_graph = lambda: None
        app._open_edit_scenario_dialog()
        editor = dpg.get_alias_id('_edit_scenario_dlg')
        app._delete_active_scenario()
        self.assertEqual(editor, dpg.get_alias_id('_edit_scenario_dlg'))
        self.assertFalse(dpg.does_item_exist('_confirm_dlg'))
        stale_yes = self.button_callback('Yes', '_edit_scenario_dlg')
        self.button_callback('Cancel', '_edit_scenario_dlg')()
        self.assertEqual('Edit scenario', dpg.get_item_configuration(editor)['label'])
        self.assertTrue(dpg.does_item_exist('_scenario_edit_name'))
        stale_yes()
        self.assertEqual('test', app._session.active_scenario_id)
        app._delete_active_scenario()
        self.button_callback('Yes', '_edit_scenario_dlg')()
        self.assertEqual([], app._session.document['scenarios'])
        self.assertIsNone(app._session.active_scenario_id)
        self.assertFalse(dpg.does_item_exist(editor))


if __name__ == '__main__':
    unittest.main()
