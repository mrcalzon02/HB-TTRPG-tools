"""Hardware-independent quick mixer tests; no native audio mutations."""
import os
import unittest
from types import SimpleNamespace
from unittest.mock import Mock
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
from PySide6.QtWidgets import QApplication, QWidget, QLabel
from sound_manager.backend import Device
from sound_manager.controls import linked_volume_targets
from sound_manager.quick_mixer import QuickMixer, default_output_id


class LinkedVolumeTests(unittest.TestCase):
    def test_shared_delta_preserves_offsets_at_both_limits(self):
        levels = {'a': .85, 'b': .25}
        targets, applied = linked_volume_targets(levels, .30)
        self.assertAlmostEqual(applied, .15)
        self.assertAlmostEqual(targets['a'], 1)
        self.assertAlmostEqual(targets['b'], .40)
        targets, applied = linked_volume_targets(levels, -.50)
        self.assertAlmostEqual(applied, -.25)
        self.assertAlmostEqual(targets['a'], .60)
        self.assertAlmostEqual(targets['b'], 0)
        self.assertEqual(levels, {'a': .85, 'b': .25})
        self.assertEqual(linked_volume_targets({}, .1), ({}, 0.0))

    def test_invalid_levels_and_default_identity(self):
        with self.assertRaises(ValueError):
            linked_volume_targets({'a': float('nan')}, .05)
        self.assertEqual(default_output_id({'output:0':'console','output:1':'media'}, True), 'console')
        self.assertEqual(default_output_id({'output':'sink'}, False), 'sink')


class FakeWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.devices = [Device('bus','Cable','output',volume=.5,virtual=True),
                        Device('a','Speakers','output',volume=.7),
                        Device('b','Headphones','output',volume=.3,muted=True),
                        Device('hidden','Unused','output',volume=.4),
                        Device('mic','Microphone','input',volume=.4)]
        self.running = True
        self.bus = 'bus'
        self.screenshot = True
        self.default = 'bus'
        self.backend = SimpleNamespace(windows=True, defaults=lambda: {'output:0': self.default},
                                       devices=lambda: self.devices, volume=Mock(side_effect=self.set_volume),
                                       mute=Mock(side_effect=self.set_mute))
        self.settings = SimpleNamespace(preference=lambda key: {'favorite':key=='a','hidden':key=='hidden'},
                                        playback_protection=lambda: (100, 200))
        self.show_playback_protection = Mock()
        self.mutes = SimpleNamespace(active=lambda kind: False)
        self.scenes = SimpleNamespace(catalog={'Desk':{}}, apply=Mock())
        self.app_mixer = SimpleNamespace(mixer=SimpleNamespace(items={'game':{'name':'Game','volume':.6,'muted':False}},
                                                              volume=Mock(), mute=Mock()), poll=Mock())
        self.status = QLabel()
        self.group_mute = Mock()
        self.show_window = Mock()

    def set_volume(self, device, value):
        device.volume = value

    def set_mute(self, device, value):
        device.muted = value

    def selected(self, device):
        return device.id in ('a','b','hidden')

    def display_name(self, device):
        return device.name


class QuickMixerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.window = FakeWindow()
        self.popup = QuickMixer(self.window)
        self.popup.refresh()

    def tearDown(self):
        self.popup.hide()
        self.popup.deleteLater()
        self.window.deleteLater()
        self.app.processEvents()

    def test_master_output_app_controls_share_existing_apis(self):
        rows = self.popup.rows
        self.assertEqual(set(rows), {('master','bus'),('output','a'),('output','b'),('app','game')})
        rows[('master','bus')].slider.setValue(25)
        self.assertEqual(self.window.devices[0].volume,.25)
        self.assertEqual(self.window.devices[1].volume,.7)
        rows[('master','bus')].mute.click()
        self.assertTrue(self.window.devices[0].muted)
        rows[('output','a')].slider.setValue(40)
        self.assertEqual(self.window.devices[1].volume,.4)
        rows[('app','game')].slider.setValue(20)
        self.window.app_mixer.mixer.volume.assert_called_once_with('game',.2)
        self.popup.apply_scene.click()
        self.window.scenes.apply.assert_called_once_with('Desk')

    def test_linked_only_visible_members_and_never_mutes(self):
        self.popup.adjust_group(.05)
        self.assertAlmostEqual(self.window.devices[1].volume,.75)
        self.assertAlmostEqual(self.window.devices[2].volume,.35)
        self.assertEqual(self.window.devices[3].volume,.4)
        self.assertEqual(self.window.devices[0].volume,.5)
        self.assertTrue(self.window.devices[2].muted)
        self.window.backend.mute.assert_not_called()
        self.popup.group.setCurrentIndex(1)
        self.popup.adjust_group(-.05)
        self.assertAlmostEqual(self.window.devices[1].volume,.70)
        self.assertAlmostEqual(self.window.devices[2].volume,.35)

    def test_master_change_refuses_stale_default_and_rebinds(self):
        self.window.default = 'a'
        self.popup.change(('master','bus'),'volume',.9)
        self.window.backend.volume.assert_not_called()
        self.assertIn(('master','a'),self.popup.rows)
        self.assertNotIn(('output','a'),self.popup.rows)
        self.assertIn('Default output changed',self.popup.message.text())

    def test_sync_does_not_write_or_replace_rows(self):
        row = self.popup.rows[('output','a')]
        self.window.devices[1].volume = .2
        self.popup.refresh()
        self.assertIs(self.popup.rows[('output','a')],row)
        self.assertEqual(row.slider.value(),20)
        self.window.backend.volume.assert_not_called()
        self.window.backend.mute.assert_not_called()

    def test_popup_timer_stops_when_hidden(self):
        self.popup.open_mixer()
        self.assertTrue(self.popup.timer.isActive())
        self.popup.hide()
        self.assertFalse(self.popup.timer.isActive())
        self.window.app_mixer.poll.assert_not_called()
