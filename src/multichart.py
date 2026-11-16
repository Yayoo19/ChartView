"""Varias gráficas en una ventana: el panel de cada gráfica y los diseños disponibles."""
from __future__ import annotations

from copy import deepcopy

import pandas as pd
from PySide6 import QtCore, QtGui, QtWidgets

from . import theme
from .chart import ChartWidget
from .indicators import REGISTRY

# Cada diseño es un árbol: un número es una gráfica; ("h", ...) las pone en columnas y ("v", ...) en filas.
LAYOUTS = {
    "1": ("1 gráfica", 0),
    "2c": ("2 en columnas", ("h", 0, 1)),
    "2f": ("2 en filas", ("v", 0, 1)),
    "3c": ("3 en columnas", ("h", 0, 1, 2)),
    "3i": ("1 grande a la izquierda y 2 a la derecha", ("h", 0, ("v", 1, 2))),
    "3s": ("1 grande arriba y 2 abajo", ("v", 0, ("h", 1, 2))),
    "4": ("4 en cuadrícula", ("v", ("h", 0, 1), ("h", 2, 3))),
    "6": ("6 en cuadrícula", ("v", ("h", 0, 1, 2), ("h", 3, 4, 5))),
    "8": ("8 en cuadrícula", ("v", ("h", 0, 1, 2, 3), ("h", 4, 5, 6, 7))),
}
MAX_CHARTS = 8
SYNC_OPTIONS = [("symbol", "Símbolo"), ("interval", "Intervalo"), ("cursor", "Cursor"), ("time", "Rango de tiempo")]


def translate_time(t: float, source: "ChartPane", target: "ChartPane") -> float:
    """Fecha de ``source`` expresada en el reloj de ``target``. Cada gráfica guarda la hora local de su
    mercado. Solo se convierte entre dos gráficas intradía: una vela diaria representa un día de
    calendario, y convertirla a otra zona la movería al día anterior."""
    if not (source.intraday and target.intraday) or not source.tz or not target.tz or source.tz == target.tz:
        return t
    try:
        stamp = pd.Timestamp(t, unit="s").tz_localize(source.tz, ambiguous=False, nonexistent="shift_forward")
        return stamp.tz_convert(target.tz).tz_localize(None).value / 1e9
    except Exception:  # noqa: BLE001 - zona desconocida o fecha fuera de rango: mejor sin convertir
        return t


def chart_count(kind: str) -> int:
    def walk(node):
        return 1 if isinstance(node, int) else sum(walk(c) for c in node[1:])
    return walk(LAYOUTS[kind][1])


def build_grid(kind: str, panes: list) -> tuple[QtWidgets.QWidget, list[QtWidgets.QSplitter]]:
    """Acomoda las gráficas según el diseño. Devuelve el widget raíz y sus divisores."""
    splitters = []

    def walk(node):
        if isinstance(node, int):
            return panes[node]
        sp = QtWidgets.QSplitter(QtCore.Qt.Horizontal if node[0] == "h" else QtCore.Qt.Vertical)
        sp.setChildrenCollapsible(False)
        sp.setHandleWidth(4)
        splitters.append(sp)
        children = [walk(c) for c in node[1:]]
        for c in children:
            sp.addWidget(c)
        sp.setSizes([1000] * len(children))  # partes iguales; Qt las escala al tamaño real
        return sp

    return walk(LAYOUTS[kind][1]), splitters


def layout_icon(kind: str, size: int = 18) -> QtGui.QIcon:
    """Miniatura del diseño, dibujada al vuelo."""
    pm = QtGui.QPixmap(size, size)
    pm.fill(QtCore.Qt.transparent)
    p = QtGui.QPainter(pm)
    p.setPen(QtGui.QPen(QtGui.QColor(theme.c("#d1d4dc")), 1))
    p.setBrush(QtCore.Qt.NoBrush)

    def walk(node, r: QtCore.QRectF):
        if isinstance(node, int):
            p.drawRect(r)
            return
        n = len(node) - 1
        for i, c in enumerate(node[1:]):
            if node[0] == "h":
                walk(c, QtCore.QRectF(r.x() + r.width() * i / n, r.y(), r.width() / n, r.height()))
            else:
                walk(c, QtCore.QRectF(r.x(), r.y() + r.height() * i / n, r.width(), r.height() / n))

    walk(LAYOUTS[kind][1], QtCore.QRectF(1.5, 1.5, size - 3, size - 3))
    p.end()
    return QtGui.QIcon(pm)


class _Overlay(QtWidgets.QLabel):
    """Texto sobre la gráfica con un fondo translúcido del color de la gráfica: se lee aunque
    una línea o un dibujo pase por debajo."""

    relayout = None  # la gráfica lo asigna: el tamaño sigue al texto

    def setText(self, text):
        super().setText(text)
        if self.relayout:
            self.relayout()

    def paintEvent(self, ev):
        if self.text():
            p = QtGui.QPainter(self)
            p.setRenderHint(QtGui.QPainter.Antialiasing)
            color = QtGui.QColor(theme.c("#131722"))
            color.setAlpha(200)
            p.setPen(QtCore.Qt.NoPen)
            p.setBrush(color)
            p.drawRoundedRect(QtCore.QRectF(self.rect()), 3, 3)
            p.end()
        super().paintEvent(ev)


class _Veil(QtWidgets.QWidget):
    """Mientras se descarga otro símbolo: la gráfica anterior se atenúa y dice qué se está cargando,
    para que nunca parezca que esas velas son del símbolo nuevo."""

    def __init__(self, parent):
        super().__init__(parent)
        self.text = ""
        self.setAttribute(QtCore.Qt.WA_TransparentForMouseEvents)
        self.hide()

    def paintEvent(self, ev):
        p = QtGui.QPainter(self)
        bg = QtGui.QColor(theme.c("#131722"))
        bg.setAlpha(150)
        p.fillRect(self.rect(), bg)
        f = p.font()
        f.setPixelSize(15)
        p.setFont(f)
        fm = QtGui.QFontMetrics(f)
        w, h = fm.horizontalAdvance(self.text) + 32, fm.height() + 16
        box = QtCore.QRectF((self.width() - w) / 2, (self.height() - h) / 2, w, h)
        p.setRenderHint(QtGui.QPainter.Antialiasing)
        p.setPen(QtGui.QColor(theme.c("#363a45")))
        p.setBrush(QtGui.QColor(theme.c("#1e222d")))
        p.drawRoundedRect(box, 6, 6)
        p.setPen(QtGui.QColor(theme.c("#d1d4dc")))
        p.drawText(box, QtCore.Qt.AlignCenter, self.text)


class _Banner(QtWidgets.QFrame):
    """Aviso sobre la gráfica cuando algo no carga, con «Reintentar»; no interrumpe con una ventana."""

    def __init__(self, parent):
        super().__init__(parent)
        self.setObjectName("banner")
        theme.style(self, "#banner{background:#1e222d;border:1px solid #ef5350;border-radius:5px;}"
                          "QLabel{color:#d1d4dc;background:transparent;border:none;}"
                          "QPushButton{padding:3px 10px;}")
        lay = QtWidgets.QHBoxLayout(self)
        lay.setContentsMargins(10, 6, 6, 6)
        lay.setSpacing(8)
        self.label = QtWidgets.QLabel()
        self.label.setWordWrap(True)
        self.label.setTextFormat(QtCore.Qt.RichText)
        lay.addWidget(self.label, 1)
        self.retry = QtWidgets.QPushButton("Reintentar")
        self.retry.clicked.connect(self._on_retry)
        lay.addWidget(self.retry)
        close = QtWidgets.QToolButton()
        close.setText("✕")
        close.setToolTip("Cerrar el aviso")
        close.setAutoRaise(True)
        close.clicked.connect(self.hide)
        lay.addWidget(close)
        self._retry_fn = None
        self.hide()

    def show_message(self, title: str, detail: str = "", retry=None):
        detail = detail.replace("&", "&amp;").replace("<", "&lt;")
        self.label.setText(theme.css(f"<b style='color:#ef5350'>{title}</b>"
                                     + (f"<br><span style='color:#9598a1'>{detail}</span>" if detail else "")))
        self._retry_fn = retry
        self.retry.setVisible(retry is not None)
        self.show()
        self.raise_()

    def _on_retry(self):
        self.hide()
        if self._retry_fn:
            self._retry_fn()


class ChartPane(QtWidgets.QFrame):
    """Una gráfica de la ventana, con su encabezado y todo lo que le es propio."""

    activated = QtCore.Signal(object)

    def __init__(self, state: dict, grid_alpha: float):
        super().__init__()
        state = deepcopy(state)
        self.setObjectName("chartpane")
        self.setMinimumSize(160, 120)
        self.df = None
        self.meta: dict = {}
        self.symbol = ""
        self.want = state.get("symbol") or ""  # el último símbolo pedido, aunque todavía no cargue
        self.interval = state.get("interval") or "1 día"
        self.period_key = state.get("period") or "2y"
        self.chart_type = state.get("chart_type") or "Velas"
        self.log = bool(state.get("log"))
        self.pct = bool(state.get("pct")) and not self.log
        self.invert = bool(state.get("invert"))  # gráfica de precio volteada de cabeza
        self.chart_params = dict(state.get("chart_params") or {})  # tipo de gráfica -> sus ajustes
        self.indicators = [a for a in state.get("indicators") or [] if a.get("key") in REGISTRY]
        self.comparisons = list(state.get("comparisons") or [])
        self._comp_closes: dict = {}  # símbolo -> cierres alineados a self.df
        self._req = 0

        self.chart = ChartWidget()
        self.header = self._label()  # van encima de la gráfica, para que ella tenga toda la altura
        self.info = self._label()
        self.veil = _Veil(self.chart)
        self.banner = _Banner(self.chart)
        self.chart.grid_alpha = grid_alpha
        self.chart.pane_heights = dict(state.get("pane_heights") or {})
        self.chart.collapsed = set(state.get("collapsed_panes") or [])
        self.chart.hovered.connect(self.info.setText)
        self.chart.viewport().installEventFilter(self)
        self.chart.installEventFilter(self)  # para reacomodar el encabezado al cambiar de tamaño
        lay = QtWidgets.QVBoxLayout(self)
        lay.setContentsMargins(1, 1, 1, 1)
        lay.setSpacing(0)
        lay.addWidget(self.chart, 1)
        self.compact = False
        self.set_appearance(False, True)

    @property
    def intraday(self) -> bool:
        return self.chart._intraday  # el de los datos que se ven, no el del intervalo que aún carga

    @property
    def tz(self) -> str | None:
        return self.meta.get("exchangeTimezoneName") or self.meta.get("indexTimezone")

    def _label(self) -> QtWidgets.QLabel:
        lab = _Overlay("", self.chart)
        lab.setTextFormat(QtCore.Qt.RichText)
        lab.setAttribute(QtCore.Qt.WA_TransparentForMouseEvents)  # el mouse sigue llegando a la gráfica
        lab.relayout = self._place_labels
        return lab

    def _place_labels(self):
        """Encabezado y datos de la vela arriba a la izquierda; la leyenda de indicadores, debajo."""
        width = max(self.chart.width() - 88, 40)  # sin tapar el eje de precios
        y = 2
        for lab in (self.header, self.info):
            hint = lab.sizeHint()
            lab.setGeometry(6, y, min(hint.width(), width), hint.height())  # el fondo solo cubre el texto
            lab.raise_()
            y += hint.height()
        self.chart.set_legend_top(y)
        self.veil.setGeometry(self.chart.rect())
        if self.banner.isVisible():
            bw = min(max(self.chart.width() - 120, 160), 520)
            self.banner.setFixedWidth(bw)
            self.banner.adjustSize()
            self.banner.move(max((self.chart.width() - 88 - bw) // 2, 6), y + 8)
            self.banner.raise_()

    def set_loading(self, text: str | None):
        """Atenúa la gráfica con un aviso mientras se descarga; ``None`` lo quita."""
        if text:
            self.veil.text = text
            self.veil.setGeometry(self.chart.rect())
            self.veil.show()
            self.veil.raise_()
            self.veil.update()
        else:
            self.veil.hide()

    def show_error(self, title: str, detail: str = "", retry=None):
        self.banner.show_message(title, detail, retry)
        self._place_labels()

    def clear_error(self):
        self.banner.hide()

    def set_appearance(self, compact: bool, active: bool):
        """``compact``: hay varias gráficas en la ventana. ``active``: es la que recibe las órdenes."""
        self.compact = compact
        theme.style(self.header, f"background:transparent; font-size:{13 if compact else 15}px; padding:1px 2px;")
        theme.style(self.info, f"background:transparent; font-size:{11 if compact else 12}px; padding:0 2px;")
        self.chart.set_compact(compact)
        color = "transparent" if not compact else "#2962ff" if active else "#2a2e39"
        theme.style(self, f"#chartpane{{border:1px solid {color};}}")
        self._place_labels()

    def state(self) -> dict:
        return {"symbol": self.symbol or self.want, "interval": self.interval, "period": self.period_key,
                "chart_type": self.chart_type, "log": self.log, "pct": self.pct, "invert": self.invert,
                "chart_params": self.chart_params, "indicators": self.indicators,
                "comparisons": self.comparisons, "pane_heights": dict(self.chart.pane_heights),
                "collapsed_panes": sorted(self.chart.collapsed)}

    def retire(self):
        """Saca la gráfica de la ventana; lo que aún se esté descargando para ella se descarta."""
        self._req += 1
        self.chart._countdown.stop()
        self.setParent(None)
        self.deleteLater()

    def eventFilter(self, obj, ev):
        if obj is self.chart:
            if ev.type() == QtCore.QEvent.Resize:
                self._place_labels()
            return False
        if ev.type() == QtCore.QEvent.MouseButtonPress:
            self.activated.emit(self)  # no se consume: el clic sigue hacia la gráfica
        return False

    def mousePressEvent(self, ev):  # clic en el borde
        self.activated.emit(self)
        super().mousePressEvent(ev)
