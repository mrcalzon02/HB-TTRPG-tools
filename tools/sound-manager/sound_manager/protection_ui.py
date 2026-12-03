"""Explicit, local playback protection controls for the routed signal only."""
from PySide6.QtWidgets import (QDialog, QDialogButtonBox, QFormLayout, QLabel,
                               QSpinBox, QVBoxLayout)
from .output_guard import DEFAULT_CEILING, DEFAULT_FADE_MS, MAX_FADE_MS


class PlaybackProtectionDialog(QDialog):
    def __init__(self, window):
        super().__init__(window)
        self.window = window
        self.setWindowTitle('Playback protection')
        self.setMinimumWidth(400)
        layout = QVBoxLayout(self)
        note = QLabel('Applies to audio routed through Sound Manager only. '
                      'It does not change Windows/Linux master volume, native device trims or direct-to-device audio. '
                      'This is software attenuation, not a calibrated safe listening limit.')
        note.setWordWrap(True)
        layout.addWidget(note)
        form = QFormLayout()
        self.ceiling = QSpinBox()
        self.ceiling.setRange(0, 100)
        self.ceiling.setSuffix('%')
        self.ceiling.setToolTip('100% disables additional attenuation; 0% silences managed playback.')
        form.addRow('Routed playback ceiling', self.ceiling)
        self.fade = QSpinBox()
        self.fade.setRange(0, MAX_FADE_MS)
        self.fade.setSingleStep(50)
        self.fade.setSuffix(' ms')
        self.fade.setToolTip('Time for a full-scale software gain rise; 0 ms disables soft start.')
        form.addRow('Soft start / gain rise', self.fade)
        layout.addLayout(form)
        explanation = QLabel('Lower volume, mute and a reduced ceiling take effect immediately in the output worker. '
                             'Higher software gain fades in on start, reconnect or resume. '
                             'Native hardware volume changes are not smoothed. '
                             'Settings are local and are not replaced by audio scenes or portable backups.')
        explanation.setWordWrap(True)
        layout.addWidget(explanation)
        self.message = QLabel()
        self.message.setWordWrap(True)
        layout.addWidget(self.message)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save |
                                   QDialogButtonBox.StandardButton.Cancel |
                                   QDialogButtonBox.StandardButton.RestoreDefaults)
        buttons.accepted.connect(self.apply)
        buttons.rejected.connect(self.reject)
        buttons.button(QDialogButtonBox.StandardButton.RestoreDefaults).clicked.connect(self.defaults)
        layout.addWidget(buttons)

    def defaults(self):
        self.ceiling.setValue(DEFAULT_CEILING)
        self.fade.setValue(DEFAULT_FADE_MS)

    def load(self):
        ceiling, fade = self.window.settings.playback_protection()
        self.ceiling.setValue(ceiling)
        self.fade.setValue(fade)
        self.message.clear()

    def apply(self):
        try:
            self.window.set_playback_protection(self.ceiling.value(), self.fade.value())
        except Exception as exc:
            self.message.setText(str(exc))
            return
        self.accept()
