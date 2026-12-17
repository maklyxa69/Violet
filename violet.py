import sys

if "--violet-download" in sys.argv:
    import yt_dlp

    yt_dlp.main(sys.argv[2:])
    sys.exit(0)
import os
import sys
import json
import math
import wave
import io
import struct
import shutil
import subprocess
import threading

from pathlib import Path
from urllib.parse import urlsplit
from importlib.util import find_spec


ROOT = Path(__file__).resolve().parent

BIN = (
    ROOT / "runtime"
    if os.name == "nt"
    else ROOT / "bin"
)


def fail(message):
    if os.name == "nt":
        import ctypes

        ctypes.windll.user32.MessageBoxW(
            0,
            message,
            "Violet Mini",
            16
        )
    else:
        print(message, file=sys.stderr)

    raise SystemExit(1)


try:
    from PySide6.QtCore import (
        Qt,
        QTimer,
        QProcess,
        QUrl,
        QSettings,
        QPropertyAnimation,
        QByteArray
    )

    from PySide6.QtGui import (
        QDesktopServices,
        QPixmap,
        QPainter,
        QIcon
    )

    from PySide6.QtSvg import QSvgRenderer
    from PySide6.QtWidgets import *

except ImportError as error:
    fail(
        f"Не удалось загрузить PySide6.\n\n{error}\n\n"
        "Открой CMD и введи:\n\n"
        'py -m pip install -U PySide6-Essentials '
        '"yt-dlp[default]" imageio-ffmpeg'
    )


# ==================================================
# ВСТРОЕННЫЙ ФИОЛЕТОВЫЙ ФУРРИ
# ==================================================

FOX = r'''
<svg viewBox="0 0 300 260"
xmlns="http://www.w3.org/2000/svg"
xmlns:xlink="http://www.w3.org/1999/xlink">

<defs>

<linearGradient id="fur"
x1="0" y1="0" x2=".28" y2="1">
<stop stop-color="#dfb1ff"/>
<stop offset=".45" stop-color="#aa69f5"/>
<stop offset="1" stop-color="#7540cb"/>
</linearGradient>

<linearGradient id="hair" x2=".4" y2="1">
<stop stop-color="#f6dbff"/>
<stop offset=".48" stop-color="#cc92ff"/>
<stop offset="1" stop-color="#9956f6"/>
</linearGradient>

<linearGradient id="coat" x2="0" y2="1">
<stop stop-color="#514185"/>
<stop offset="1" stop-color="#231c47"/>
</linearGradient>

<linearGradient id="iris" x2="0" y2="1">
<stop stop-color="#4f2fac"/>
<stop offset=".7" stop-color="#29d3ed"/>
<stop offset="1" stop-color="#a8fff6"/>
</linearGradient>

<g id="ear">
<path d="M56 129Q23 70 42 17Q48 4 67 18Q112 41 124 78"
fill="url(#fur)"/>

<path d="M61 99Q43 60 52 32Q84 47 101 81"
fill="#57327c" stroke="none"/>

<path d="M63 92L58 65 73 76 72 57 98 87"
fill="#f3a5d6" stroke="none"/>

<path d="M66 103L54 81 72 88 71 75 94 87"
stroke="none" fill="#ffe2f2"/>
</g>

<g id="phone">
<rect x="28" y="106" width="47" height="73"
rx="21" fill="url(#coat)"/>

<rect x="32" y="116" width="20" height="51"
rx="10" stroke="#ad80fa" stroke-width="4"
fill="#28193e"/>

<path d="M40 131v18"
stroke="#65f5ff" stroke-width="5"/>
</g>

<g id="eye">

<path d="M80 132Q83 106 108 108Q131 111 129 139Q124 158 104 156Q83 154 80 132"
fill="#fff"/>

<ellipse cx="109" cy="132"
rx="18" ry="23" fill="url(#iris)"/>

<ellipse cx="108" cy="126"
rx="13" ry="18" fill="#241739"/>

<path d="M80 133Q82 111 105 109Q124 109 129 126M83 120l-9-5"
fill="none" stroke="#26143e" stroke-width="7"/>

<circle cx="102" cy="121" r="6.8" fill="white"/>
<circle cx="118" cy="140" r="3" fill="white"/>

<path d="M88 101q12-11 24-6"
fill="none" stroke="#472568" stroke-width="5"/>

</g>

</defs>

<g stroke="#28163f"
stroke-linecap="round"
stroke-linejoin="round"
stroke-width="5">

<path fill="url(#coat)"
d="M60 265Q65 229 99 212Q55 172 112 172H197Q242 180 201 212Q237 222 243 265Z"/>

<path d="M100 210L150 240 200 209M150 240V268"
fill="none" stroke="#aa7aec" stroke-width="4"/>

<path d="M114 228l-4 30M187 228l4 30"
stroke="#e8dbff" stroke-width="6"/>

<g transform="rotate(-5 150 140)">

<path d="M40 135C30 5 269 5 260 135"
fill="none" stroke-width="24"/>

<path d="M40 135C30 5 269 5 260 135"
fill="none" stroke="#8462bd" stroke-width="12"/>

<use xlink:href="#ear"/>
<use xlink:href="#ear"
transform="translate(300 0) scale(-1 1)"/>

<use xlink:href="#phone"/>
<use xlink:href="#phone"
transform="translate(300 0) scale(-1 1)"/>

<path d="M52 136C40 20 258 14 248 135L273 126 257 153 276 158 248 181 253 190Q219 191 194 207L180 204 151 221 116 205 105 210Q78 191 48 190L54 181 24 158 44 153 28 126Z"
fill="url(#fur)"/>

<path d="M48 154Q80 136 120 159Q150 139 180 159Q221 136 252 154L234 166 248 171Q219 176 191 201L178 199 151 215 118 201 106 205Q85 185 50 173L67 168Z"
fill="#fff3ff" stroke="none"/>

<g stroke="none">
<use xlink:href="#eye"/>
<use xlink:href="#eye"
transform="translate(300 0) scale(-1 1)"/>
</g>

<path d="M78 161l-4 7m14-6-4 7m137-8 4 7m-14-6 4 7"
stroke="#ff98bd" stroke-width="4"/>

<path d="M124 175Q136 210 157 192L175 174Q161 181 150 168Q139 182 124 175"
fill="#812f64" stroke-width="3.5"/>

<path d="M137 188Q149 176 161 188Q151 202 137 188"
fill="#ff91b6" stroke="none"/>

<path d="M122 171Q131 184 150 167Q168 184 178 171"
fill="none" stroke-width="4"/>

<path d="M139 158Q148 154 161 158Q165 162 150 169Q136 164 139 158"
fill="#332549" stroke-width="3"/>

<path d="M80 78Q87 44 132 40L116 24Q146 19 174 38Q195 24 217 31L202 47Q222 50 236 77Q214 64 193 68Q184 90 140 99L151 78Q131 89 109 85L118 69Z"
fill="url(#hair)" stroke-width="4"/>

<path d="M105 54Q130 40 158 54L139 52 125 61Z"
fill="#fbdbff" stroke="none"/>

<path d="M210 66L216 78 230 81 218 91 218 105 206 97 192 102 196 88 187 77 202 77Z"
fill="#ffda75" stroke-width="3"/>

</g>
</g>
</svg>
'''


# ==================================================
# НАСТРОЙКИ
# ==================================================

cfg = QSettings("Violet", "Mini")

themes = {
    "Черника": "#b69aff",
    "Мята": "#7fdbc0",
    "Сакура": "#ffa6c8",
    "Лёд": "#8fc7ff",
    "Графит": "#dedee4"
}

sites = {
    "Все сайты": "",
    "YouTube": "youtube.com youtu.be youtube-nocookie.com",
    "TikTok": "tiktok.com",
    "Instagram": "instagram.com",
    "Pornhub": "pornhub.com pornhub.org",
    "VK Видео": "vkvideo.ru vk.com vk.ru",
    "Twitch": "twitch.tv",
    "RuTube": "rutube.ru",
    "Reddit": "reddit.com redd.it",
    "Vimeo": "vimeo.com",
    "X": "x.com twitter.com",
    "Bilibili": "bilibili.com b23.tv",
    "SoundCloud": "soundcloud.com",
    "Facebook": "facebook.com fb.watch",
    "Pinterest": "pinterest.com pin.it",
    "Dailymotion": "dailymotion.com dai.ly",
    "ОК": "ok.ru",
    "Дзен": "dzen.ru",
    "Bandcamp": "bandcamp.com",
    "Rumble": "rumble.com",
    "TED": "ted.com"
}

for domain in cfg.value("domains", [], type=list):
    sites[domain] = domain


# ==================================================
# ДИЗАЙН
# ==================================================

def theme(name):
    cfg.setValue("theme", name)

    app.setStyleSheet("""
        QWidget {
            background: #121215;
            color: #f1eff4;
            font: 13px "Segoe UI";
        }

        QLabel {
            background: transparent;
        }

        QLabel#muted,
        QLabel#status {
            color: #aaa8b2;
            font-size: 12px;
        }

        QLabel#bold {
            font-weight: 700;
            font-size: 17px;
        }

        QLineEdit,
        QComboBox,
        QListWidget,
        QPushButton {
            background: #1e1e23;
            border: 1px solid #303037;
            border-radius: 7px;
            min-height: 33px;
            padding: 0 10px;
        }

        QLineEdit:focus,
        QComboBox:focus {
            border-color: ACC;
        }

        QPushButton:hover,
        QComboBox:hover {
            background: #292930;
        }

        QPushButton:pressed {
            background: #34343b;
        }

        QPushButton#go {
            background: ACC;
            color: #141318;
            font-weight: 700;
            min-width: 110px;
        }

        QPushButton#go:hover {
            border: 1px solid white;
        }

        QPushButton:disabled,
        QComboBox:disabled {
            color: #77757e;
        }

        QPushButton#tab {
            background: transparent;
            color: #aaa8b2;
            border: 0;
        }

        QPushButton#tab:checked,
        QPushButton#tab:hover {
            background: #232329;
            color: ACC;
        }

        QComboBox QAbstractItemView,
        QListWidget {
            selection-background-color: #393446;
        }

        QListWidget::item {
            padding: 7px;
        }

        QProgressBar {
            background: #303036;
            border: 0;
            border-radius: 1px;
            max-height: 3px;
        }

        QProgressBar::chunk {
            background: ACC;
        }

        QSlider::groove:horizontal {
            background: #323238;
            height: 4px;
        }

        QSlider::sub-page:horizontal {
            background: ACC;
        }

        QSlider::handle:horizontal {
            width: 14px;
            background: ACC;
            margin: -5px 0;
            border-radius: 7px;
        }

        QCheckBox {
            min-height: 26px;
            spacing: 9px;
        }

        QFrame[frameShape="4"] {
            color: #2c2c32;
        }

    """.replace(
        "ACC",
        themes.get(name, "#b69aff")
    ))


# ==================================================
# ВСТРОЕННЫЕ ЗВУКИ
# ==================================================

def sound(hz=730):
    volume = cfg.value(
        "volume",
        35,
        type=int
    )

    if os.name != "nt" or not volume:
        return

    import winsound

    buf = io.BytesIO()

    with wave.open(buf, "wb") as w:
        w.setparams((
            1, 2, 22050,
            0, "NONE", ""
        ))

        for i in range(2100):
            t = i / 22050

            v = (
                math.sin(6.283 * hz * t)
                * math.exp(-49 * t)
                * min(1, i / 85)
            )

            w.writeframesraw(
                struct.pack(
                    "<h",
                    int(v * volume * 115)
                )
            )

    threading.Thread(
        target=winsound.PlaySound,
        args=(
            buf.getvalue(),
            winsound.SND_MEMORY
        ),
        daemon=True
    ).start()


# ==================================================
# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
# ==================================================

def label(text, style="muted"):
    x = QLabel(text)
    x.setTextFormat(Qt.PlainText)
    x.setObjectName(style)
    return x


def button(text, fn, style=""):
    b = QPushButton(text)

    b.setObjectName(style)
    b.setCursor(Qt.PointingHandCursor)

    b.clicked.connect(lambda: sound())
    b.clicked.connect(fn)

    return b


def combo(items, key):
    c = QComboBox()

    c.addItems(list(items))

    c.setCurrentText(
        cfg.value(key, c.currentText())
    )

    c.currentTextChanged.connect(
        lambda t: cfg.setValue(key, t)
    )

    return c


def row(layout, *items):
    h = QHBoxLayout()
    h.setSpacing(8)

    for x in items:
        if x is None:
            h.addStretch()
        else:
            h.addWidget(
                x,
                1 if x.objectName() == "status"
                else 0
            )

    layout.addLayout(h)


def center(win):
    screen = app.primaryScreen().availableGeometry()

    win.move(
        screen.center() - win.rect().center()
    )


def fade(win, start, end, ms, after=None):
    a = QPropertyAnimation(
        win,
        b"windowOpacity",
        win
    )

    a.setDuration(ms)
    a.setStartValue(start)
    a.setEndValue(end)

    if after:
        a.finished.connect(after)

    win.anim = a
    a.start()


# ==================================================
# СОЗДАНИЕ КАРТИНКИ ИЗ КОДА
# ==================================================

def fox():
    svg = QSvgRenderer(
        QByteArray(FOX.encode("utf-8"))
    )

    if not svg.isValid():
        fail(
            "Повреждён рисунок.\n"
            "Скопируй блок FOX целиком."
        )

    image = QPixmap(600, 520)

    image.fill(Qt.transparent)

    painter = QPainter(image)

    painter.setRenderHint(
        QPainter.Antialiasing
    )

    svg.render(painter)

    painter.end()

    return image


# ==================================================
# ЗАГРУЗОЧНОЕ ОКНО
# ==================================================

class Splash(QWidget):

    def __init__(self, main):
        super().__init__(
            None,
            Qt.FramelessWindowHint
            | Qt.WindowStaysOnTopHint
        )

        self.setFixedSize(440, 280)

        center(self)

        box = QVBoxLayout(self)

        box.setContentsMargins(
            15, 16, 15, 21
        )

        box.setSpacing(3)

        face = QLabel()

        face.setPixmap(
            picture.scaledToHeight(
                137,
                Qt.SmoothTransformation
            )
        )

        bar = QProgressBar()

        bar.setTextVisible(False)
        bar.setFixedSize(175, 3)
        bar.setValue(0)

        note = label(
            "Читаю настройки…"
        )

        for w in [
            label(
                "скачиваю весь интернет",
                "bold"
            ),
            face,
            label(
                "ладно, давай по одному",
                "bold"
            ),
            bar,
            note
        ]:
            box.addWidget(
                w,
                0,
                Qt.AlignCenter
            )

        self.version = label("v4.1")

        self.version.setParent(self)
        self.version.adjustSize()
        self.version.move(397, 253)

        # Полоса загрузки

        self.progress = QPropertyAnimation(
            bar,
            b"value",
            self
        )

        self.progress.setDuration(1220)
        self.progress.setStartValue(0)
        self.progress.setEndValue(100)
        self.progress.start()

        self.show()

        fade(
            self,
            0,
            1,
            130
        )

        QTimer.singleShot(
            610,
            lambda: note.setText(
                "Открываю Violet…"
            )
        )

        QTimer.singleShot(
            1210,
            lambda: note.setText(
                "Готово"
            )
        )

        def reveal():
            main.setWindowOpacity(0)

            main.show()

            self.close()

            fade(
                main,
                0,
                1,
                180
            )

        QTimer.singleShot(
            1480,
            lambda: fade(
                self,
                1,
                0,
                160,
                reveal
            )
        )


# ==================================================
# ГЛАВНОЕ ПРИЛОЖЕНИЕ
# ==================================================

class Violet(QWidget):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Violet")

        self.setWindowIcon(
            QIcon(picture)
        )

        self.resize(624, 319)

        self.folder = Path(
            cfg.value(
                "folder",
                str(
                    Path.home()
                    / "Downloads"
                    / "Violet"
                )
            )
        )

        self.proc = None
        self.host = ""
        self.domains = []

        box = QVBoxLayout(self)

        box.setContentsMargins(
            20, 12, 20, 17
        )

        box.setSpacing(10)

        self.pages = QStackedWidget()

        self.tabs = QButtonGroup(self)

        # Логотип

        logo = QLabel()

        logo.setPixmap(
            picture.scaledToHeight(
                29,
                Qt.SmoothTransformation
            )
        )

        buttons = []

        for i, name in enumerate([
            "Скачать",
            "История",
            "Настройки"
        ]):
            b = button(
                name,
                lambda checked=False, n=i:
                self.pages.setCurrentIndex(n),
                "tab"
            )

            b.setCheckable(True)

            self.tabs.addButton(b)

            b.setChecked(i == 0)

            buttons.append(b)

        row(
            box,
            logo,
            label("violet", "bold"),
            None,
            *buttons
        )

        line = QFrame()

        line.setFrameShape(
            QFrame.HLine
        )

        box.addWidget(line)
        box.addWidget(self.pages)

        def page():
            w = QWidget()

            self.pages.addWidget(w)

            layout = QVBoxLayout(w)

            layout.setContentsMargins(
                0, 3, 0, 0
            )

            layout.setSpacing(9)

            return layout

        # СТРАНИЦА СКАЧИВАНИЯ

        p = page()

        self.url = QLineEdit()

        self.url.setPlaceholderText(
            "Ссылка на видео или трек"
        )

        self.url.setClearButtonEnabled(True)

        self.url.returnPressed.connect(
            self.start
        )

        self.paste = button(
            "Вставить",
            lambda: self.url.setText(
                app.clipboard().text().strip()
            )
        )

        row(
            p,
            self.url,
            self.paste
        )

        # Сайты

        self.site = button(
            "Все сайты  ▾",
            self.pick
        )

        self.site.setMinimumWidth(146)

        self.visit = button(
            "↗",
            lambda: QDesktopServices.openUrl(
                QUrl("https://" + self.host)
            )
        )

        self.visit.setToolTip(
            "Открыть сайт"
        )

        self.visit.setEnabled(False)

        # Формат

        self.fmt = combo(
            [
                "MP4",
                "MKV",
                "MP3 320",
                "MP3 192",
                "M4A",
                "WAV"
            ],
            "format"
        )

        # Качество

        self.quality = combo(
            [
                "Лучшее",
                "2160p",
                "1440p",
                "1080p",
                "720p",
                "480p",
                "360p"
            ],
            "quality"
        )

        for c in [
            self.fmt,
            self.quality
        ]:
            c.setSizePolicy(
                QSizePolicy.Expanding,
                QSizePolicy.Fixed
            )

        row(
            p,
            self.site,
            self.visit,
            self.fmt,
            self.quality
        )

        p.addSpacing(3)

        # Папка загрузок

        p.addWidget(
            label("Папка загрузок")
        )

        self.path = QLineEdit(
            str(self.folder)
        )

        self.path.setReadOnly(True)

        self.change = button(
            "Изменить",
            self.choose
        )

        row(
            p,
            self.path,
            self.change
        )

        p.addStretch()

        # Прогресс

        self.bar = QProgressBar()

        self.bar.setTextVisible(False)
        self.bar.setFixedHeight(3)
        self.bar.setValue(0)

        p.addWidget(self.bar)

        self.status = label("Жду ссылку")

        self.status.setObjectName("status")

        self.status.setSizePolicy(
            QSizePolicy.Ignored,
            QSizePolicy.Preferred
        )

        self.go = button(
            "↓   Скачать",
            self.action,
            "go"
        )

        row(
            p,
            self.status,
            button(
                "Открыть папку",
                self.open_folder
            ),
            self.go
        )

        self.fmt.currentIndexChanged.connect(
            self.controls
        )

        self.controls()

        # ИСТОРИЯ

        h = page()

        self.history = QListWidget()

        self.history.addItems(
            cfg.value(
                "history",
                [],
                type=list
            )
        )

        self.history.itemDoubleClicked.connect(
            self.reveal_file
        )

        row(
            h,
            label(
                "Двойной щелчок откроет папку файла"
            ),
            None,
            button(
                "Очистить",
                self.clear
            )
        )

        h.addWidget(self.history)

        # НАСТРОЙКИ

        s = page()

        palette = combo(
            themes,
            "theme"
        )

        palette.currentTextChanged.connect(
            theme
        )

        row(
            s,
            label("Оформление"),
            None,
            palette
        )

        volume = QSlider(
            Qt.Horizontal
        )

        volume.setRange(0, 100)

        volume.setValue(
            cfg.value(
                "volume",
                35,
                type=int
            )
        )

        volume.setFixedWidth(210)

        volume.valueChanged.connect(
            lambda n: cfg.setValue(
                "volume",
                n
            )
        )

        volume.sliderReleased.connect(
            lambda: sound(950)
        )

        row(
            s,
            label(
                "Громкость кнопок   ·   0 выключает звук"
            ),
            None,
            volume
        )

        for k, title in [
            (
                "splash",
                "Показывать заставку"
            ),
            (
                "remember",
                "Сохранять историю"
            )
        ]:
            check = QCheckBox(title)

            check.setChecked(
                cfg.value(
                    k,
                    True,
                    type=bool
                )
            )

            check.toggled.connect(
                lambda on, key=k:
                cfg.setValue(key, on)
            )

            s.addWidget(check)

        s.addStretch()

        s.addWidget(
            label(
                "Violet 4.1  ·  Настройки сохраняются автоматически"
            )
        )

        center(self)

    # ==================================================
    # УПРАВЛЕНИЕ
    # ==================================================

    def controls(self):
        for x in (
            self.fmt,
            self.change,
            self.url,
            self.paste,
            self.site
        ):
            x.setEnabled(
                self.proc is None
            )

        self.quality.setEnabled(
            self.proc is None
            and self.fmt.currentIndex() < 2
        )

        self.go.setText(
            "Отменить"
            if self.proc
            else "↓   Скачать"
        )

    def choose(self):
        path = QFileDialog.getExistingDirectory(
            self,
            "Папка загрузок",
            str(self.folder)
        )

        if path:
            self.folder = Path(path)

            self.path.setText(
                str(self.folder)
            )

            cfg.setValue(
                "folder",
                path
            )

    def open_folder(self):
        try:
            self.folder.mkdir(
                parents=True,
                exist_ok=True
            )

            QDesktopServices.openUrl(
                QUrl.fromLocalFile(
                    str(self.folder)
                )
            )

        except OSError as error:
            QMessageBox.warning(
                self,
                "Ошибка",
                str(error)
            )

    def reveal_file(self, item):
        path = Path(item.text()).parent

        QDesktopServices.openUrl(
            QUrl.fromLocalFile(
                str(path)
            )
        )

    def clear(self):
        self.history.clear()

        cfg.setValue(
            "history",
            []
        )

    # ==================================================
    # ВЫБОР САЙТА
    # ==================================================

    def pick(self):
        dialog = QDialog(self)

        dialog.setWindowTitle(
            "Выбрать сайт"
        )

        dialog.resize(345, 390)

        layout = QVBoxLayout(dialog)

        search_input = QLineEdit()

        search_input.setPlaceholderText(
            "Поиск или свой домен"
        )

        layout.addWidget(search_input)

        site_list = QListWidget()

        layout.addWidget(site_list)

        def search(text):
            site_list.clear()

            site_list.addItems([
                name for name in sites
                if text.lower()
                in (
                    name + " " + sites[name]
                ).lower()
            ])

            site_list.setCurrentRow(0)

        def select():
            item = site_list.currentItem()

            name = (
                item.text()
                if item
                else ""
            )

            text = (
                search_input.text()
                .strip()
                .lower()
            )

            if not name and "." in text:
                try:
                    address = (
                        text
                        if "://" in text
                        else "https://" + text
                    )

                    host = urlsplit(
                        address
                    ).hostname

                    if (
                        not host
                        or "." not in host
                        or " " in host
                    ):
                        raise ValueError

                except ValueError:
                    QMessageBox.warning(
                        dialog,
                        "Сайт",
                        "Проверь домен."
                    )
                    return

                name = host.removeprefix(
                    "www."
                )

                sites[name] = name

                cfg.setValue(
                    "domains",
                    [
                        x for x in sites
                        if x == sites[x]
                    ]
                )

            if name:
                self.domains = (
                    sites[name].split()
                )

                self.host = (
                    self.domains[0]
                    if self.domains
                    else ""
                )

                self.site.setText(
                    name[:20] + "  ▾"
                )

                self.visit.setEnabled(
                    bool(self.host)
                )

                dialog.accept()

        search("")

        search_input.textChanged.connect(
            search
        )

        site_list.itemClicked.connect(
            lambda _: select()
        )

        layout.addWidget(
            button(
                "Выбрать",
                select
            )
        )

        dialog.exec()

    # ==================================================
    # ОТМЕНА
    # ==================================================

    def action(self):
        if not self.proc:
            return self.start()

        self.cancelled = True

        if (
            os.name == "nt"
            and self.proc.processId()
        ):
            subprocess.run(
                [
                    "taskkill",
                    "/PID",
                    str(
                        self.proc.processId()
                    ),
                    "/T",
                    "/F"
                ],
                creationflags=(
                    subprocess.CREATE_NO_WINDOW
                ),
                capture_output=True
            )

        if self.proc:
            self.proc.kill()

    # ==================================================
    # СКАЧИВАНИЕ
    # ==================================================

    def start(self):
        if self.proc:
            return

        url = self.url.text().strip()

        try:
            parsed = urlsplit(url)

            if (
                parsed.scheme not in (
                    "http",
                    "https"
                )
                or not parsed.hostname
                or any(
                    x.isspace()
                    for x in url
                )
            ):
                raise ValueError

        except ValueError:
            self.status.setText(
                "Вставь ссылку с https://"
            )
            return

        if self.host:
            matches = any(
                parsed.hostname == x
                or parsed.hostname.endswith(
                    "." + x
                )
                for x in self.domains
            )

            if not matches:
                self.status.setText(
                    "Проверь сайт или выбери «Все сайты»"
                )
                return

        try:
            self.folder.mkdir(
                parents=True,
                exist_ok=True
            )

        except OSError as error:
            QMessageBox.warning(
                self,
                "Папка",
                str(error)
            )
            return

        fmt = self.fmt.currentText()

        quality = self.quality.currentText()

        python = BIN / "python.exe"

        # Проверяем yt-dlp

        if (
            not python.exists()
            and not find_spec("yt_dlp")
        ):
            QMessageBox.warning(
                self,
                "Violet",
                "Не найден yt-dlp.\n\n"
                "Выполни команду:\n"
                'py -m pip install -U "yt-dlp[default]"'
            )
            return

        # Находим FFmpeg

        ffmpeg = next(
            (
                BIN
                / "imageio_ffmpeg"
                / "binaries"
            ).glob("ffmpeg*.exe"),
            None
        ) or shutil.which("ffmpeg")

        if not ffmpeg:
            try:
                import imageio_ffmpeg

                ffmpeg = (
                    imageio_ffmpeg
                    .get_ffmpeg_exe()
                )

            except (
                ImportError,
                RuntimeError,
                OSError
            ):
                QMessageBox.warning(
                    self,
                    "Violet",
                    "Не найден FFmpeg.\n\n"
                    "Выполни команду:\n"
                    "py -m pip install imageio-ffmpeg"
                )
                return

        node = (
            BIN / "node.exe"
            if (BIN / "node.exe").exists()
            else shutil.which("node")
        )

        tag = (
            fmt + " " + quality
            if self.fmt.currentIndex() < 2
            else fmt
        )

        args = [
            "-B",
            "-m",
            "yt_dlp",

            "--ignore-config",
            "--no-plugin-dirs",

            "--no-playlist",
            "--playlist-end",
            "1",

            "--no-colors",
            "--newline",

            "--no-simulate",

            "--encoding",
            "utf-8",

            "--progress",

            "--progress-template",
            (
                "download:DL:"
                "%(progress._percent_str)s  "
                "%(progress._speed_str)s"
            ),

            "--print",
            "after_move:OK:%(filepath)j",

            "--windows-filenames",
            "--no-overwrites",

            "-P",
            str(
                self.folder
            ).replace("%", "%%"),

            "-o",
            (
                "%(title).125B "
                "[%(id)s] "
                + tag
                + ".%(ext)s"
            ),

            "--ffmpeg-location",
            str(ffmpeg)
        ]

        if node:
            args += [
                "--js-runtimes",
                "node:" + str(node)
            ]

        # Видео

        if fmt in ("MP4", "MKV"):
            limit = (
                ""
                if quality == "Лучшее"
                else f"[height<=?{quality[:-1]}]"
            )

            args += [
                "-f",
                f"bv{limit}+ba/b{limit}",

                "--merge-output-format",
                fmt.lower(),

                "--remux-video",
                fmt.lower()
            ]

        # Музыка

        else:
            args += [
                "-f",
                "ba/b",

                "-x",

                "--audio-format",
                fmt.split()[0].lower()
            ]

            if fmt.startswith("MP3"):
                args += [
                    "--audio-quality",
                    fmt.split()[1] + "K"
                ]

        self.cancelled = False

        self.saved = ""
        self.error = ""

        self.status.setToolTip("")

        self.status.setText(
            "Получаю видео…"
        )

        self.bar.setRange(0, 0)

        self.proc = QProcess(self)

        self.proc.setProcessChannelMode(
            QProcess.MergedChannels
        )

        self.proc.readyReadStandardOutput.connect(
            self.read
        )

        self.proc.finished.connect(
            self.finish
        )

        self.proc.errorOccurred.connect(
            self.failed
        )

        self.controls()

        executable = (
            str(python)
            if python.exists()
            else sys.executable
        )

        if getattr(sys, "frozen", False):
            self.proc.start(
                sys.executable,
                ["--violet-download"] + args[3:] + ["--", url]
            )
        else:
            self.proc.start(
                executable,
                args + ["--", url]
            )

    # ==================================================
    # ОБРАБОТКА ОШИБОК
    # ==================================================

    def failed(self, code):
        if code == QProcess.FailedToStart:
            self.error = (
                self.proc.errorString()
            )

            self.finish(-1)

    # ==================================================
    # ПРОГРЕСС
    # ==================================================

    def read(self):
        while (
            self.proc
            and self.proc.canReadLine()
        ):
            line = bytes(
                self.proc.readLine()
            ).decode(
                "utf-8",
                "replace"
            ).strip()

            if line.startswith("OK:"):
                self.saved = json.loads(
                    line[3:]
                )

            elif line.startswith("DL:"):
                self.status.setText(
                    line[3:].replace(
                        "Unknown B/s",
                        ""
                    )
                )

                try:
                    value = float(
                        line[3:].split("%")[0]
                    )

                    self.bar.setRange(
                        0,
                        1000
                    )

                    self.bar.setValue(
                        int(value * 10)
                    )

                    if value >= 100:
                        self.status.setText(
                            "Обрабатываю файл…"
                        )

                except ValueError:
                    pass

            elif line:
                self.error = line

    # ==================================================
    # ЗАВЕРШЕНИЕ ЗАГРУЗКИ
    # ==================================================

    def finish(self, code):
        self.read()

        self.proc.deleteLater()

        self.proc = None

        self.controls()

        self.bar.setRange(0, 1000)
        self.bar.setValue(0)

        if self.cancelled:
            self.status.setText(
                "Отменено"
            )

        elif (
            code == 0
            and Path(self.saved).is_file()
        ):
            self.bar.setValue(1000)

            self.status.setText(
                "Готово  ·  "
                + Path(self.saved).name
            )

            self.status.setToolTip(
                self.saved
            )

            sound(1080)

            if cfg.value(
                "remember",
                True,
                type=bool
            ):
                entries = [
                    self.saved
                ] + cfg.value(
                    "history",
                    [],
                    type=list
                )

                entries = list(
                    dict.fromkeys(entries)
                )[:60]

                self.history.clear()

                self.history.addItems(
                    entries
                )

                cfg.setValue(
                    "history",
                    entries
                )

        else:
            self.status.setText(
                "Не удалось скачать"
            )

            QMessageBox.warning(
                self,
                "Violet",
                self.error
                or "Сайт не предоставил файл."
            )

    # ==================================================
    # ЗАКРЫТИЕ
    # ==================================================

    def closeEvent(self, event):
        if self.proc:
            event.ignore()

            answer = QMessageBox.question(
                self,
                "Violet",
                "Прервать загрузку и выйти?"
            )

            if answer == QMessageBox.Yes:
                if self.proc:
                    self.proc.finished.connect(
                        lambda:
                        QTimer.singleShot(
                            0,
                            self.close
                        )
                    )

                    self.action()

                else:
                    self.close()

        else:
            event.accept()


# ==================================================
# ЗАПУСК
# ==================================================

if __name__ == "__main__":
    app = QApplication(sys.argv)

    app.setApplicationName("Violet")

    app.setStyle("Fusion")

    theme(
        cfg.value(
            "theme",
            "Черника"
        )
    )

    picture = fox()

    win = Violet()

    if cfg.value(
        "splash",
        True,
        type=bool
    ):
        intro = Splash(win)

    else:
        win.show()

    sys.exit(app.exec())