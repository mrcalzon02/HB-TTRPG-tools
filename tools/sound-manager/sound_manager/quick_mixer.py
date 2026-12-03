"""Small, on-demand tray mixer using the existing native endpoint/session controls."""
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QCursor
from PySide6.QtWidgets import (QApplication, QComboBox, QHBoxLayout, QLabel,
    QPushButton, QScrollArea, QSlider, QVBoxLayout, QWidget)
from .controls import linked_volume_targets


def default_output_id(defaults, windows):
    # Windows' taskbar/media controls use the console render default.
    return (defaults.get('output:0') or defaults.get('output:1')) if windows else defaults.get('output')


def visible_outputs(devices, preferences):
    return [d for d in devices if d.kind == 'output' and not d.virtual
            and not preferences(d.id).get('hidden', False)]


class VolumeRow(QWidget):
    def __init__(self, label, volume, muted, commit, toggle, parent=None):
        super().__init__(parent)
        self.commit, self.toggle = commit, toggle
        self.last_volume = None
        self.muted = False
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 1, 0, 1)
        self.label = QLabel()
        self.label.setWordWrap(True)
        self.label.setFixedWidth(140)
        row.addWidget(self.label)
        self.slider = QSlider(Qt.Orientation.Horizontal)
        self.slider.setRange(0, 100)
        row.addWidget(self.slider, 1)
        self.percent = QLabel()
        self.percent.setFixedWidth(40)
        row.addWidget(self.percent)
        self.mute = QPushButton()
        self.mute.setFixedWidth(72)
        row.addWidget(self.mute)
        self.slider.valueChanged.connect(self.changed)
        self.slider.sliderReleased.connect(self.commit_level)
        self.mute.clicked.connect(lambda: self.toggle(not self.muted))
        self.sync(label, volume, muted)

    def sync(self, label, volume, muted, mute_allowed=True):
        self.label.setText(label)
        self.label.setToolTip(label)
        self.slider.setAccessibleName(label+' volume')
        self.mute.setAccessibleName(label+' mute')
        self.muted = bool(muted)
        self.mute.setText('Unmute' if self.muted else 'Mute')
        self.mute.setEnabled(mute_allowed)
        if not self.slider.isSliderDown():
            value = round(max(0.0, min(1.0, volume))*100)
            self.slider.blockSignals(True)
            self.slider.setValue(value)
            self.slider.blockSignals(False)
            self.percent.setText(f'{value}%')
            self.last_volume = value

    def changed(self, value):
        self.percent.setText(f'{value}%')
        if not self.slider.isSliderDown():
            self.commit_level()

    def commit_level(self):
        value = self.slider.value()
        if self.last_volume != value:
            self.last_volume = value
            self.commit(value/100)


class QuickMixer(QWidget):
    """Popup inventory is refreshed only while visible; native controls own state."""
    def __init__(self, window):
        super().__init__(window, Qt.WindowType.Popup)
        self.window = window
        self.rows = {}
        self.signature = None
        self.master_id = None
        self.inventory = {}
        self.setWindowTitle('Quick mixer')
        self.setAccessibleName('Simple Sound Manager quick mixer')
        self.resize(510, 550)
        layout = QVBoxLayout(self)
        title = QHBoxLayout()
        title.addWidget(QLabel('Quick mixer'), 1)
        main = QPushButton('Full manager')
        main.clicked.connect(window.show_window)
        title.addWidget(main)
        layout.addLayout(title)
        self.route = QLabel()
        self.route.setWordWrap(True)
        layout.addWidget(self.route)
        protection = QHBoxLayout()
        self.protection_note = QLabel()
        self.protection_note.setWordWrap(True)
        protection.addWidget(self.protection_note, 1)
        configure = QPushButton('Protection…')
        configure.clicked.connect(window.show_playback_protection)
        protection.addWidget(configure)
        layout.addLayout(protection)
        self.master_note = QLabel()
        self.master_note.setWordWrap(True)
        layout.addWidget(self.master_note)
        group = QHBoxLayout()
        self.group = QComboBox()
        self.group.addItem('Visible selected outputs', 'selected')
        self.group.addItem('Visible pinned outputs', 'pinned')
        self.group.setAccessibleName('Linked volume target group')
        group.addWidget(self.group, 1)
        for amount in (-5, 5):
            button = QPushButton(f'{amount:+d}%')
            button.setToolTip('Move every connected group member by the same percentage points, stopping together at a limit.')
            button.clicked.connect(lambda _, delta=amount/100: self.adjust_group(delta))
            group.addWidget(button)
        layout.addLayout(group)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        body = QWidget()
        self.row_layout = QVBoxLayout(body)
        self.row_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        scroll.setWidget(body)
        layout.addWidget(scroll, 1)
        actions = QHBoxLayout()
        self.output_mute = QPushButton()
        self.output_mute.clicked.connect(lambda: self.group_mute('output'))
        actions.addWidget(self.output_mute)
        self.mic_mute = QPushButton()
        self.mic_mute.clicked.connect(lambda: self.group_mute('input'))
        actions.addWidget(self.mic_mute)
        layout.addLayout(actions)
        scenes = QHBoxLayout()
        self.scene = QComboBox()
        self.scene.setAccessibleName('Saved audio scene')
        scenes.addWidget(self.scene, 1)
        self.apply_scene = QPushButton('Apply scene')
        self.apply_scene.clicked.connect(lambda: self.act(lambda: self.window.scenes.apply(self.scene.currentText())))
        scenes.addWidget(self.apply_scene)
        layout.addLayout(scenes)
        self.message = QLabel()
        self.message.setWordWrap(True)
        layout.addWidget(self.message)
        self.timer = QTimer(self)
        self.timer.setInterval(1000)
        self.timer.timeout.connect(self.refresh)

    def open_mixer(self):
        self.message.clear()
        if not self.window.screenshot:
            self.window.app_mixer.poll()
        self.refresh()
        pos = QCursor.pos()
        screen = QApplication.screenAt(pos) or QApplication.primaryScreen()
        if screen is not None:
            bounds = screen.availableGeometry()
            self.resize(min(510, bounds.width()), min(550, bounds.height()))
            x = max(bounds.left(), min(pos.x()-self.width()//2, bounds.right()-self.width()+1))
            y = max(bounds.top(), min(pos.y()-self.height(), bounds.bottom()-self.height()+1))
            self.move(x, y)
        self.show()
        self.raise_()
        self.activateWindow()
        self.timer.start()

    def hideEvent(self, event):
        self.timer.stop()
        super().hideEvent(event)

    def read_inventory(self):
        backend = self.window.backend
        master_id = default_output_id(backend.defaults(), backend.windows)
        inventory = {d.id: d for d in backend.devices() if d.kind == 'output'}
        return inventory, master_id

    def refresh(self):
        # Avoid deleting/rebinding a row in the middle of a drag.
        if any(row.slider.isSliderDown() for row in self.rows.values()):
            return
        try:
            self.inventory, self.master_id = self.read_inventory()
            self.sync_rows()
        except Exception as exc:
            self.message.setText('Audio inventory unavailable: '+str(exc))
            for row in self.rows.values():
                row.setEnabled(False)

    def sync_rows(self):
        window = self.window
        master = self.inventory.get(self.master_id)
        specs = {}
        if master:
            specs[('master', master.id)] = (f'System master · {master.name}', master.volume, master.muted, True)
        self.master_note.setText(
            'Master follows the current system default.' if master else 'No system master endpoint available.')
        if window.running and self.master_id != window.bus:
            self.master_note.setText('System default changed outside the manager; master controls that endpoint, not the routed bus.')
        self.route.setText('Routing active' if window.running else 'Routing stopped · native controls remain available')
        ceiling, fade = window.settings.playback_protection()
        self.protection_note.setText(('Routed ceiling: '+str(ceiling)+'%' if ceiling < 100 else 'Routed ceiling: off')
                                     + (f' · soft start {fade} ms' if fade else ' · soft start off'))
        outputs = visible_outputs(self.inventory.values(), window.settings.preference)
        outputs.sort(key=lambda d: (not window.settings.preference(d.id).get('favorite', False),
                                   not window.selected(d), window.display_name(d).casefold()))
        for device in outputs:
            if master and device.id == master.id:
                continue  # The native master row already controls this endpoint.
            label = window.display_name(device)
            if window.selected(device):
                label += ' · Play here'
            specs[('output', device.id)] = (label, device.volume, device.muted, not window.mutes.active('output'))
        for key, item in sorted(window.app_mixer.mixer.items.items(), key=lambda pair: pair[1]['name'].casefold()):
            specs[('app', key)] = (item['name'], item['volume'], item['muted'], True)

        signature = tuple(specs)
        if signature != self.signature:
            for index in reversed(range(self.row_layout.count())):
                widget = self.row_layout.takeAt(index).widget()
                widget.hide()
                widget.deleteLater()
            self.rows.clear()
            section = None
            for (kind, identifier), (label, level, muted, allowed) in specs.items():
                if section != kind:
                    heading = QLabel({'master': 'System volume', 'output': 'Outputs', 'app': 'Active applications'}[kind])
                    heading.setObjectName('subtitle')
                    self.row_layout.addWidget(heading)
                    section = kind
                key = (kind, identifier)
                row = VolumeRow(label, level, muted,
                                lambda value, k=key: self.change(k, 'volume', value),
                                lambda value, k=key: self.change(k, 'mute', value))
                self.row_layout.addWidget(row)
                self.rows[key] = row
            if not specs:
                self.row_layout.addWidget(QLabel('No audio endpoints or active app sessions.'))
            self.signature = signature
        for key, (label, level, muted, allowed) in specs.items():
            self.rows[key].setEnabled(True)
            self.rows[key].sync(label, level, muted, allowed)
        self.output_mute.setText('Resume outputs' if window.mutes.active('output') else 'Mute outputs')
        self.mic_mute.setText('Restore mics' if window.mutes.active('input') else 'Mute mics')
        names = sorted(window.scenes.catalog, key=str.casefold)
        if [self.scene.itemText(i) for i in range(self.scene.count())] != names:
            current = self.scene.currentText()
            self.scene.clear()
            self.scene.addItems(names)
            if current in names:
                self.scene.setCurrentText(current)
        self.apply_scene.setEnabled(bool(names))
        self.scene.setEnabled(bool(names))

    def act(self, operation):
        self.message.clear()
        try:
            message = operation()
            if isinstance(message, str):
                self.message.setText(message)
        except Exception as exc:
            self.message.setText(str(exc))
        self.refresh()

    def change(self, key, action, value):
        kind, identifier = key
        def apply():
            if kind == 'app':
                mixer = self.window.app_mixer.mixer
                if identifier not in mixer.items:
                    raise RuntimeError('Application session ended')
                getattr(mixer, action)(identifier, value)
                # Keep the last successful value until the normal session poll.
                mixer.items[identifier]['muted' if action == 'mute' else 'volume'] = value
                return
            inventory, master_id = self.read_inventory()
            if kind == 'master' and master_id != identifier:
                raise RuntimeError('Default output changed; use the refreshed master row')
            device = inventory.get(identifier)
            if device is None:
                raise RuntimeError('Output disconnected')
            if action == 'mute' and kind == 'output' and self.window.mutes.active('output'):
                raise RuntimeError('Resume the output mute group first')
            if action == 'mute' and device.id != self.window.bus and self.window.mutes.active('output'):
                raise RuntimeError('Resume the output mute group first')
            getattr(self.window.backend, action)(device, value)
        self.act(apply)

    def group_mute(self, kind):
        def apply():
            self.window.group_mute(kind, not self.window.mutes.active(kind))
            return self.window.status.text()
        self.act(apply)

    def adjust_group(self, delta):
        def apply():
            inventory, _ = self.read_inventory()
            devices = visible_outputs(inventory.values(), self.window.settings.preference)
            if self.group.currentData() == 'pinned':
                devices = [d for d in devices if self.window.settings.preference(d.id).get('favorite', False)]
            else:
                devices = [d for d in devices if self.window.selected(d)]
            if not devices:
                return 'No connected visible members in this group.'
            targets, applied = linked_volume_targets({d.id: d.volume for d in devices}, delta)
            if abs(applied) < 1e-8:
                return 'Linked volume limit reached; adjust an individual trim to move farther.'
            errors = []
            for device in devices:
                try:
                    self.window.backend.volume(device, targets[device.id])
                except Exception as exc:
                    errors.append(f'{device.name}: {exc}')
            if errors:
                return 'Some group members could not be changed: '+'; '.join(errors)
            return f'Linked adjustment: {applied*100:+.1f} percentage points across {len(devices)} outputs.'
        self.act(apply)
