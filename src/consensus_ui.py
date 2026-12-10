"""Panel de Consenso técnico: veredicto alcista/bajista en varios periodos y el voto de cada indicador."""
from __future__ import annotations

from PySide6 import QtCore, QtGui, QtWidgets

from . import data, theme
from .chart import DOWN, UP
from .consensus import SENSITIVITIES, SENSITIVITY_NOTES, level_verdict, verdict, warning_text

MUTED = "#9598a1"
WARN = "#ff9800"
# periodos que se muestran siempre; el de la gráfica activa se agrega si no está
TIMEFRAMES = ["1 hora", "4 horas", "1 día", "1 semana", "1 mes"]
VOTE_TEXT = {1: ("▲ Alcista", UP), 0: ("● Neutral", "#787b86"), -1: ("▼ Bajista", DOWN), None: ("—", "#5d606b")}


def timeframes_for(current: str | None) -> list[str]:
    tfs = list(TIMEFRAMES)
    if current and current not in tfs:
        tfs.append(current)
    order = list(data.INTERVALS)
    return sorted(tfs, key=order.index)


class Gauge(QtWidgets.QWidget):
    """Barra de -100 (muy bajista) a +100 (muy alcista) con el puntaje marcado."""

    def __init__(self, score, parent=None):
        super().__init__(parent)
        self.score = score
        self.setMinimumHeight(40)

    def paintEvent(self, _ev):
        p = QtGui.QPainter(self)
        p.setRenderHint(QtGui.QPainter.Antialiasing)
        x0, x1, y, hgt = 8, self.width() - 8, 8, 10
        w = x1 - x0
        zones = [(-100, -50, "#b71c1c"), (-50, -10, "#ef5350"), (-10, 10, "#787b86"),
                 (10, 50, "#26a69a"), (50, 100, "#089981")]
        for a, b, color in zones:
            c = QtGui.QColor(color)
            c.setAlpha(90)
            p.setPen(QtCore.Qt.NoPen)
            p.setBrush(c)
            p.drawRect(QtCore.QRectF(x0 + w * (a + 100) / 200, y, w * (b - a) / 200, hgt))
        f = p.font()
        f.setPointSizeF(f.pointSizeF() - 1.5)
        p.setFont(f)
        p.setPen(QtGui.QColor(theme.c(MUTED)))
        for text, align, x in (("Muy bajista", QtCore.Qt.AlignLeft, x0), ("Neutral", QtCore.Qt.AlignHCenter, x0 + w / 2),
                               ("Muy alcista", QtCore.Qt.AlignRight, x1)):
            rect = QtCore.QRectF(x - (0 if align == QtCore.Qt.AlignLeft else 60 if align == QtCore.Qt.AlignRight else 30),
                                 y + hgt + 3, 60, 14)
            p.drawText(rect, align | QtCore.Qt.AlignTop, text)
        if self.score is not None:
            x = x0 + w * (max(-100, min(100, self.score)) + 100) / 200
            color = QtGui.QColor(verdict(self.score)[1])
            p.setPen(QtGui.QPen(QtGui.QColor(theme.c("#ffffff")), 1.5))
            p.setBrush(color)
            p.drawPolygon(QtGui.QPolygonF([QtCore.QPointF(x, y + hgt), QtCore.QPointF(x - 6, y - 4),
                                           QtCore.QPointF(x + 6, y - 4)]))


class ConsensusPanel(QtWidgets.QScrollArea):
    """Muestra el consenso de cada periodo; al elegir una fila se ve el detalle de sus 20 indicadores."""
    refreshRequested = QtCore.Signal()
    showOnChartRequested = QtCore.Signal()
    sensitivityChanged = QtCore.Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setFrameShape(QtWidgets.QFrame.NoFrame)
        self.setMinimumWidth(330)
        self._body = QtWidgets.QWidget()
        self._lay = QtWidgets.QVBoxLayout(self._body)
        self._lay.setContentsMargins(8, 6, 8, 8)
        self._lay.setSpacing(4)
        self.setWidget(self._body)
        self.symbol = None
        self.results: dict = {}   # periodo -> dict de evaluate(), o str con el error, o None si carga
        self.tfs: list = []
        self.selected = None
        self.sensitivity = "Equilibrada"
        self.on_chart = lambda: True  # la ventana dice si la gráfica activa ya muestra el indicador
        self.set_message("Abre un símbolo para ver si los indicadores están alcistas o bajistas.")

    # ------------------------------------------------------------------ util
    def _clear(self):
        while self._lay.count():
            item = self._lay.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def _label(self, html, size=None, color=None):
        lab = QtWidgets.QLabel(theme.css(html))
        lab.setTextFormat(QtCore.Qt.RichText)
        lab.setWordWrap(True)
        style = []
        if size:
            style.append(f"font-size:{size}px")
        if color:
            style.append(f"color:{color}")
        theme.style(lab, ";".join(style))
        self._lay.addWidget(lab)
        return lab

    def _section(self, title):
        self._lay.addSpacing(8)
        self._label(f"<b>{title}</b>", size=13, color="#d1d4dc")
        line = QtWidgets.QFrame()
        line.setFrameShape(QtWidgets.QFrame.HLine)
        theme.style(line, "color:#2a2e39;")
        self._lay.addWidget(line)

    def _table(self, headers, rows, colors, clickable=False, selected_row=None):
        t = QtWidgets.QTableWidget(len(rows), len(headers))
        t.setHorizontalHeaderLabels(headers)
        t.verticalHeader().hide()
        t.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        t.setSelectionMode(QtWidgets.QAbstractItemView.SingleSelection if clickable
                           else QtWidgets.QAbstractItemView.NoSelection)
        t.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        t.setFocusPolicy(QtCore.Qt.NoFocus)
        t.setShowGrid(False)
        t.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        t.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        hdr = t.horizontalHeader()
        hdr.setSectionResizeMode(QtWidgets.QHeaderView.ResizeToContents)
        hdr.setSectionResizeMode(len(headers) - 1, QtWidgets.QHeaderView.Stretch)
        for r, row in enumerate(rows):
            for c, text in enumerate(row):
                it = QtWidgets.QTableWidgetItem(str(text))
                if colors[r][c]:
                    it.setForeground(QtGui.QColor(colors[r][c]))
                if c == 0 and clickable:
                    f = it.font()
                    f.setBold(True)
                    it.setFont(f)
                t.setItem(r, c, it)
        t.resizeRowsToContents()
        t.setFixedHeight(t.horizontalHeader().height() + sum(t.rowHeight(r) for r in range(len(rows))) + 4)
        if clickable:
            t.setCursor(QtCore.Qt.PointingHandCursor)
            if selected_row is not None:
                t.selectRow(selected_row)
        self._lay.addWidget(t)
        return t

    # --------------------------------------------------------------- estados
    def set_message(self, text, symbol=None):
        self.symbol = symbol
        self.results = {}
        self._clear()
        if symbol:
            self._label(f"<b style='font-size:15px'>{symbol}</b>")
        self._label(text, color=MUTED)
        self._lay.addStretch(1)

    def start(self, symbol: str, tfs: list[str], current: str | None):
        """Empieza un cálculo nuevo: todas las filas quedan «calculando…»."""
        self.symbol = symbol
        self.tfs = tfs
        self.results = {tf: None for tf in tfs}
        if self.selected not in tfs:
            self.selected = current if current in tfs else "1 día"
        self.render()

    def set_result(self, symbol: str, tf: str, result):
        if symbol != self.symbol or tf not in self.results:
            return
        self.results[tf] = result
        self.render()

    def select(self, tf):
        self.selected = tf
        self.render()

    def warning_for(self, tf) -> tuple[int, str, list[str]]:
        """Aviso de giro del periodo: el del cálculo más el del periodo menor que ya se volteó."""
        r = self.results.get(tf)
        if not isinstance(r, dict) or r["level"] is None:
            return 0, "", []
        level = r["level"]
        direction, reasons = r["warning"], list(r["warning_reasons"])
        k = self.tfs.index(tf)
        lower = next((self.tfs[j] for j in range(k - 1, -1, -1)
                      if isinstance(self.results.get(self.tfs[j]), dict)
                      and self.results[self.tfs[j]]["level"] is not None), None)
        if lower and level and self.sensitivity in ("Alta", "Equilibrada"):  # regla sin medir: solo en las sensibles
            low_level = self.results[lower]["level"]
            if low_level and (low_level > 0) != (level > 0):
                direction = 1 if low_level > 0 else -1
                reasons.append(f"en {lower} ya está {level_verdict(low_level)[0].lower()}")
        if not direction:
            return 0, "", []
        return direction, warning_text(level, direction), reasons

    def render(self):
        bar = self.verticalScrollBar().value()
        self._clear()
        self._label(f"<b style='font-size:15px'>{self.symbol}</b>&nbsp; "
                    f"<span style='color:{MUTED}'>consenso de 20 indicadores</span>")

        # ---------------- sensibilidad de los avisos
        row = QtWidgets.QHBoxLayout()
        lab = QtWidgets.QLabel("Sensibilidad de los avisos:")
        theme.style(lab, f"color:{MUTED}")
        combo = QtWidgets.QComboBox()
        combo.addItems(SENSITIVITIES)
        combo.setCurrentText(self.sensitivity)
        combo.setToolTip("Alta: avisa casi todos los giros, con más falsas alarmas. "
                         "Estricta: pocos avisos y más certeros, pero se le escapan más giros. "
                         "Equilibrada: el mejor balance entre los dos.")
        combo.currentTextChanged.connect(self.sensitivityChanged.emit)
        row.addWidget(lab)
        row.addWidget(combo)
        row.addStretch(1)
        self._lay.addLayout(row)
        self._label(SENSITIVITY_NOTES[self.sensitivity], size=11, color="#5d606b")

        # ---------------- resumen por periodo
        self._section("Veredicto por periodo")
        rows, colors = [], []
        for tf in self.tfs:
            r = self.results.get(tf)
            if r is None:
                rows.append([tf, "calculando…", "", ""])
                colors.append([None, MUTED, None, None])
            elif isinstance(r, str):
                rows.append([tf, "sin datos", "", ""])
                colors.append([None, "#5d606b", None, None])
            else:
                text, color = level_verdict(r["level"])
                if self.warning_for(tf)[0]:
                    text += "  ⚠"
                score = "—" if r["score"] is None else f"{r['score']:+.0f}"
                rows.append([tf, text, score, f"▲{r['bull']}  ●{r['neutral']}  ▼{r['bear']}"])
                colors.append([None, color, color, MUTED])
        sel_row = self.tfs.index(self.selected) if self.selected in self.tfs else None
        t = self._table(["Periodo", "Veredicto", "Puntaje", "Votos"], rows, colors, clickable=True,
                        selected_row=sel_row)
        t.cellClicked.connect(lambda row, _c: self.select(self.tfs[row]))
        self._label("⚠ = aviso de giro. Elige un periodo para ver el voto de cada indicador.",
                    size=11, color="#5d606b")

        # ---------------- detalle del periodo elegido
        r = self.results.get(self.selected)
        self._section(f"Detalle · {self.selected}")
        if r is None:
            self._label("Calculando…", color=MUTED)
        elif isinstance(r, str):
            self._label(f"No se pudo calcular: {r}", color=MUTED)
        else:
            text, color = level_verdict(r["level"])
            score = "—" if r["score"] is None else f"{r['score']:+.0f}"
            change = ""
            if r["score"] is not None and r["prev"] is not None and round(r["score"]) != round(r["prev"]):
                change = f" <span style='color:{MUTED}'>(vela anterior {r['prev']:+.0f})</span>"
            self._label(f"<span style='font-size:18px;color:{color}'><b>{text}</b></span>"
                        f" &nbsp;<b>{score}</b>{change}")
            direction, wtext, reasons = self.warning_for(self.selected)
            if direction:
                since = r["warning_bars"]
                when = (" · desde esta vela" if since == 1 else f" · desde hace {since} velas") if r["warning"] else ""
                self._label(f"<b style='color:{WARN}'>⚠ Aviso de giro: {wtext}</b>"
                            f"<span style='color:{MUTED}'>{when}</span><br>"
                            + "<br>".join(f"<span style='color:{MUTED}'>• {x}</span>" for x in reasons))
            self._lay.addWidget(Gauge(r["score"]))
            parts = []
            for g, v in r["groups"].items():
                gt, gc = verdict(v)
                parts.append(f"{g}: <b style='color:{gc}'>{gt}</b> ({v:+.0f})")
            self._label(" · ".join(parts), size=12)
            rows, colors = [], []
            for it in r["items"]:
                vt, vc = VOTE_TEXT[it["vote"]]
                rows.append([it["name"], vt, it["detail"]])
                colors.append([None, vc, MUTED])
            self._table(["Indicador", "Señal", "Lectura"], rows, colors)
            when = r["time"]
            self._label(f"Última vela: {when:%d/%m/%Y %H:%M}" if getattr(when, "hour", 0) or getattr(when, "minute", 0)
                        else f"Última vela: {when:%d/%m/%Y}", size=11, color="#5d606b")

        self._lay.addSpacing(6)
        buttons = QtWidgets.QHBoxLayout()
        btn = QtWidgets.QPushButton("Recalcular")
        btn.clicked.connect(self.refreshRequested.emit)
        buttons.addWidget(btn)
        if not self.on_chart():
            show = QtWidgets.QPushButton("Mostrar avisos en la gráfica")
            show.setToolTip("Dibuja los avisos de giro sobre las velas: triángulo naranja (▼) arriba cuando la "
                            "subida pierde fuerza y triángulo azul (▲) abajo cuando hay posible giro al alza.")
            show.clicked.connect(self.showOnChartRequested.emit)
            buttons.addWidget(show)
        buttons.addStretch(1)
        self._lay.addLayout(buttons)
        self._label("Puntaje = promedio de votos × 100. Sobre +10 alcista, sobre +50 muy alcista; bajo -10 bajista, "
                    "bajo -50 muy bajista. Para no cambiar con cada vela, el veredicto solo cambia si el puntaje "
                    "pasa el límite con 10 puntos de margen (p. ej. pasa a alcista en +20 y deja de serlo en 0). "
                    "El aviso de giro no cambia el veredicto: advierte que el momento ya va en contra, que el "
                    "puntaje se movió rápido o que el periodo menor ya se volteó. "
                    "La última vela puede estar en curso (p. ej. el mes actual). "
                    "Es una lectura técnica, no una recomendación de inversión.", size=11, color="#5d606b")
        self._lay.addStretch(1)
        QtCore.QTimer.singleShot(0, lambda: self.verticalScrollBar().setValue(bar))
