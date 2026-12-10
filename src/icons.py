"""Iconos de la interfaz dibujados con trazos (sin emoji): se ven igual en cualquier versión de Windows,
son nítidos con cualquier escala de pantalla y toman el color del tema."""
from __future__ import annotations

import math

from PySide6 import QtCore, QtGui

from . import theme

_SIZE = 18  # puntos lógicos; se dibujan al doble para pantallas con escala


def _dot(p: QtGui.QPainter, x: float, y: float, r: float = 1.8):
    """Punto de anclaje relleno (extremos de líneas en las herramientas de dibujo)."""
    brush = p.brush()
    p.setBrush(p.pen().color())
    p.drawEllipse(QtCore.QPointF(x, y), r, r)
    p.setBrush(brush)


def _dashed(p: QtGui.QPainter, on: bool):
    pen = p.pen()
    pen.setStyle(QtCore.Qt.CustomDashLine if on else QtCore.Qt.SolidLine)
    if on:
        pen.setDashPattern([1.5, 1.8])
    p.setPen(pen)


def _head(p: QtGui.QPainter, x0: float, y0: float, x1: float, y1: float, size: float = 4.5):
    """Punta de flecha en (x1, y1) para una línea que viene de (x0, y0)."""
    a = math.atan2(y1 - y0, x1 - x0)
    for da in (2.6, -2.6):
        p.drawLine(QtCore.QPointF(x1, y1), QtCore.QPointF(x1 + size * math.cos(a + da), y1 + size * math.sin(a + da)))


def _poly(p: QtGui.QPainter, pts):
    p.drawPolyline(QtGui.QPolygonF([QtCore.QPointF(x, y) for x, y in pts]))


def _draw_tool(name: str, p: QtGui.QPainter) -> bool:
    """Herramientas de la barra de dibujo. Devuelve False si no es una de ellas."""
    P, R = QtCore.QPointF, QtCore.QRectF
    if name == "cursor":
        path = QtGui.QPainterPath(P(6, 3))
        for x, y in ((6, 19), (10, 15.5), (13, 21), (15.5, 20), (12.5, 14.5), (18, 14.5)):
            path.lineTo(x, y)
        path.closeSubpath()
        p.drawPath(path)
    elif name == "hline":
        p.drawLine(P(2, 12), P(22, 12))
        _dot(p, 12, 12)
    elif name == "hray":
        p.drawLine(P(6, 12), P(22, 12))
        _dot(p, 6, 12)
    elif name == "vline":
        p.drawLine(P(12, 2), P(12, 22))
        _dot(p, 12, 12)
    elif name == "trend":
        p.drawLine(P(5, 19), P(19, 5))
        _dot(p, 5, 19)
        _dot(p, 19, 5)
    elif name == "ray":
        p.drawLine(P(5, 19), P(22, 2))
        _dot(p, 5, 19)
        _dot(p, 12, 12)
    elif name == "arrow":
        p.drawLine(P(5, 19), P(19, 5))
        _head(p, 5, 19, 19, 5, 6)
    elif name == "channel":
        p.drawLine(P(3, 15), P(17, 4))
        p.drawLine(P(7, 20), P(21, 9))
        _dot(p, 3, 15)
        _dot(p, 17, 4)
    elif name == "pitchfork":
        _dot(p, 3, 12)
        p.drawLine(P(3, 12), P(21, 12))
        p.drawLine(P(9, 5), P(21, 5))
        p.drawLine(P(9, 19), P(21, 19))
        p.drawLine(P(9, 5), P(9, 19))
    elif name == "regression":
        p.drawLine(P(3, 17), P(21, 7))
        _dashed(p, True)
        p.drawLine(P(3, 12), P(21, 2))
        p.drawLine(P(3, 22), P(21, 12))
        _dashed(p, False)
    elif name == "rect":
        p.drawRect(R(4, 6, 16, 12))
    elif name == "ellipse":
        p.drawEllipse(R(3, 6, 18, 12))
    elif name == "pen":
        path = QtGui.QPainterPath(P(3, 16))
        path.cubicTo(P(6, 6), P(9, 6), P(11, 13))
        path.cubicTo(P(13, 20), P(17, 18), P(21, 7))
        p.drawPath(path)
    elif name == "text":
        p.drawLine(P(5, 5), P(19, 5))
        p.drawLine(P(12, 5), P(12, 20))
        p.drawLine(P(9, 20), P(15, 20))
    elif name == "note":
        path = QtGui.QPainterPath(P(4, 4))
        for x, y in ((20, 4), (20, 15), (15, 20), (4, 20)):
            path.lineTo(x, y)
        path.closeSubpath()
        p.drawPath(path)
        p.drawLine(P(15, 20), P(15, 15))
        p.drawLine(P(15, 15), P(20, 15))
        p.drawLine(P(7, 9), P(17, 9))
        p.drawLine(P(7, 13), P(12, 13))
    elif name == "callout":
        path = QtGui.QPainterPath()
        path.addRoundedRect(R(3, 4, 18, 12), 3, 3)
        p.drawPath(path)
        _poly(p, [(8, 16), (6, 21), (12, 16)])
    elif name == "image":
        p.drawRect(R(3, 5, 18, 14))
        _poly(p, [(3, 17), (9, 11), (13, 15), (16, 12), (21, 17)])
        p.drawEllipse(P(16, 9), 1.6, 1.6)
    elif name == "fib":
        for y in (4, 9, 13, 20):
            p.drawLine(P(3, y), P(21, y))
        _dashed(p, True)
        p.drawLine(P(5, 20), P(19, 4))
        _dashed(p, False)
    elif name == "fibext":
        _poly(p, [(3, 20), (9, 9), (13, 15)])
        for y in (4, 9, 15):
            p.drawLine(P(15, y), P(22, y))
        _dot(p, 3, 20, 1.4)
        _dot(p, 9, 9, 1.4)
        _dot(p, 13, 15, 1.4)
    elif name == "fibfan":
        _dot(p, 3, 20)
        for x, y in ((21, 3), (21, 9), (21, 14), (21, 19)):
            p.drawLine(P(3, 20), P(x, y))
    elif name == "fibtime":
        for x in (3, 6, 9, 13, 20):
            p.drawLine(P(x, 4), P(x, 20))
    elif name == "gannbox":
        p.drawRect(R(3, 3, 18, 18))
        _dashed(p, True)
        for k in (7.5, 12, 16.5):
            p.drawLine(P(k, 3), P(k, 21))
            p.drawLine(P(3, k), P(21, k))
        _dashed(p, False)
        p.drawLine(P(3, 21), P(21, 3))
    elif name == "elliott":
        pts = [(2, 20), (6, 13), (9, 16), (14, 5), (17, 10), (22, 3)]
        _poly(p, pts)
        for x, y in pts:
            _dot(p, x, y, 1.3)
    elif name == "abc":
        pts = [(3, 4), (9, 17), (14, 10), (21, 21)]
        _poly(p, pts)
        for x, y in pts:
            _dot(p, x, y, 1.3)
    elif name == "xabcd":
        pts = [(2, 18), (7, 5), (12, 14), (16, 8), (22, 20)]
        _poly(p, pts)
        _dashed(p, True)
        p.drawLine(P(2, 18), P(12, 14))
        p.drawLine(P(12, 14), P(22, 20))
        _dashed(p, False)
    elif name == "measure":
        p.save()
        p.translate(12, 12)
        p.rotate(-45)
        p.drawRect(R(-10, -3.5, 20, 7))
        for k, x in enumerate(range(-7, 9, 3)):
            p.drawLine(P(x, -3.5), P(x, -3.5 + (3.5 if k % 2 == 0 else 2)))
        p.restore()
    elif name in ("long", "short"):
        top, bottom = (theme.up(), theme.down()) if name == "long" else (theme.down(), theme.up())
        for color, rect in ((top, R(4, 4, 16, 8)), (bottom, R(4, 12, 16, 7))):
            c = QtGui.QColor(color)
            c.setAlpha(110)
            p.fillRect(rect, c)
        p.drawLine(P(4, 12), P(20, 12))
        p.drawRect(R(4, 4, 16, 15))
    elif name == "avwap":
        p.drawEllipse(P(12, 5), 2.2, 2.2)
        p.drawLine(P(12, 7.2), P(12, 20))
        p.drawLine(P(8, 10.5), P(16, 10.5))
        p.drawArc(R(5, 11, 14, 9.5), 180 * 16, 180 * 16)
    elif name == "range":
        _dashed(p, True)
        p.drawRect(R(3, 3, 18, 18))
        _dashed(p, False)
        p.drawLine(P(7, 17), P(17, 7))
        _head(p, 7, 17, 17, 7, 4)
        _head(p, 17, 7, 7, 17, 4)
    elif name == "vprange":
        p.drawLine(P(21, 3), P(21, 21))
        for y, w in ((5, 5), (9, 10), (13, 15), (17, 8)):
            p.drawRect(R(21 - w, y - 1.3, w, 2.6))
    elif name == "eraser":
        p.save()
        p.translate(12, 12)
        p.rotate(-40)
        p.drawRoundedRect(R(-9, -4.5, 18, 9), 1.5, 1.5)
        p.drawLine(P(-2, -4.5), P(-2, 4.5))
        p.restore()
        p.drawLine(P(11, 21), P(21, 21))
    elif name == "magnet":
        p.drawArc(R(5, 7, 14, 14), 180 * 16, 180 * 16)
        p.drawArc(R(9, 11, 6, 6), 180 * 16, 180 * 16)
        for x0, x1 in ((5, 9), (15, 19)):
            p.drawLine(P(x0, 14), P(x0, 4))
            p.drawLine(P(x1, 14), P(x1, 4))
            p.drawLine(P(x0, 4), P(x1, 4))
            p.drawLine(P(x0, 7.5), P(x1, 7.5))
    elif name in ("undo", "redo"):
        if name == "redo":
            p.translate(24, 0)
            p.scale(-1, 1)
        path = QtGui.QPainterPath(P(5, 9))
        path.lineTo(15, 9)
        path.cubicTo(P(21, 9), P(21, 19), P(15, 19))
        path.lineTo(9, 19)
        p.drawPath(path)
        p.drawLine(P(5, 9), P(9, 5))
        p.drawLine(P(5, 9), P(9, 13))
    elif name == "eye":
        path = QtGui.QPainterPath(P(2, 12))
        path.quadTo(P(12, 2), P(22, 12))
        path.quadTo(P(12, 22), P(2, 12))
        p.drawPath(path)
        p.drawEllipse(P(12, 12), 3, 3)
    elif name == "trash":
        p.drawLine(P(4, 6), P(20, 6))
        p.drawLine(P(9, 6), P(9, 3.5))
        p.drawLine(P(9, 3.5), P(15, 3.5))
        p.drawLine(P(15, 3.5), P(15, 6))
        _poly(p, [(6, 6), (7, 21), (17, 21), (18, 6)])
        p.drawLine(P(10, 10), P(10, 17))
        p.drawLine(P(14, 10), P(14, 17))
    elif name == "swatch":
        p.setBrush(p.pen().color())
        p.drawRoundedRect(R(5, 5, 14, 14), 3, 3)
    else:
        return False
    return True


def _draw(name: str, p: QtGui.QPainter):
    """Cada icono en un lienzo de 24 × 24."""
    P = QtCore.QPointF
    if _draw_tool(name, p):
        return
    if name == "menu":
        for y in (6, 12, 18):
            p.drawLine(P(4, y), P(20, y))
    elif name == "pencil":
        path = QtGui.QPainterPath(P(15, 4))
        path.lineTo(20, 9)
        path.lineTo(9, 20)
        path.lineTo(4, 20)
        path.lineTo(4, 15)
        path.closeSubpath()
        p.drawPath(path)
        p.drawLine(P(13, 6), P(18, 11))
    elif name == "refresh":
        rect = QtCore.QRectF(5, 5, 14, 14)
        p.drawArc(rect, 60 * 16, 290 * 16)
        tip = P(12 + 7 * math.cos(math.radians(60)), 12 - 7 * math.sin(math.radians(60)))
        p.drawLine(tip, tip + P(-4.5, -1.2))
        p.drawLine(tip, tip + P(0.6, 4.4))
    elif name == "list":
        for y in (7, 12, 17):
            p.drawPoint(P(5, y))
            p.drawLine(P(9, y), P(20, y))
    elif name == "analysis":
        p.drawLine(P(4, 20), P(20, 20))
        for x, top in ((7, 13), (12, 6), (17, 10)):
            p.drawRect(QtCore.QRectF(x - 1.6, top, 3.2, 20 - top))
    elif name == "consensus":  # balanza: alcistas contra bajistas
        p.drawLine(P(12, 4), P(12, 20))
        p.drawLine(P(8, 20), P(16, 20))
        p.drawLine(P(4, 7), P(20, 7))
        for x in (4, 20):
            p.drawLine(P(x, 7), P(x - 3, 14))
            p.drawLine(P(x, 7), P(x + 3, 14))
            p.drawArc(QtCore.QRectF(x - 3, 11, 6, 6), 180 * 16, 180 * 16)
    elif name == "bell":
        path = QtGui.QPainterPath(P(5, 17))
        path.cubicTo(P(7, 15), P(6.5, 11), P(7, 9))
        path.cubicTo(P(7.5, 5), P(16.5, 5), P(17, 9))
        path.cubicTo(P(17.5, 11), P(17, 15), P(19, 17))
        path.closeSubpath()
        p.drawPath(path)
        p.drawLine(P(12, 3.5), P(12, 5))
        p.drawArc(QtCore.QRectF(10, 17.5, 4, 3.5), 180 * 16, 180 * 16)
    elif name == "indicators":
        p.drawLine(P(4, 4), P(4, 20))
        p.drawLine(P(4, 20), P(20, 20))
        p.drawPolyline(QtGui.QPolygonF([P(6, 16), P(10, 11), P(13, 14), P(19, 6)]))
    elif name == "compare":
        p.drawLine(P(4, 9), P(19, 9))
        p.drawLine(P(19, 9), P(15.5, 5.5))
        p.drawLine(P(5, 15), P(20, 15))
        p.drawLine(P(5, 15), P(8.5, 18.5))
    elif name == "gear":
        p.drawEllipse(P(12, 12), 3, 3)
        p.drawEllipse(P(12, 12), 6.5, 6.5)
        for k in range(8):
            a = k * math.pi / 4
            p.drawLine(P(12 + 6.5 * math.cos(a), 12 + 6.5 * math.sin(a)),
                       P(12 + 9 * math.cos(a), 12 + 9 * math.sin(a)))


def _render(name: str, color: str, badge: str, size: int) -> QtGui.QPixmap:
    scale = 2
    pm = QtGui.QPixmap(size * scale, size * scale)
    pm.fill(QtCore.Qt.transparent)
    pm.setDevicePixelRatio(scale)
    p = QtGui.QPainter(pm)
    p.setRenderHint(QtGui.QPainter.Antialiasing)
    p.scale(size / 24, size / 24)
    pen = QtGui.QPen(QtGui.QColor(color), 1.8)
    pen.setCapStyle(QtCore.Qt.RoundCap)
    pen.setJoinStyle(QtCore.Qt.RoundJoin)
    p.setPen(pen)
    p.setBrush(QtCore.Qt.NoBrush)
    _draw(name, p)
    if badge:
        p.resetTransform()
        f = QtGui.QFont()
        f.setPixelSize(8)
        f.setBold(True)
        p.setFont(f)
        w = max(9, QtGui.QFontMetrics(f).horizontalAdvance(badge) + 4)
        r = QtCore.QRectF(size - w, 0, w, 9)
        p.setPen(QtCore.Qt.NoPen)
        p.setBrush(QtGui.QColor("#2962ff"))
        p.drawRoundedRect(r, 4.5, 4.5)
        p.setPen(QtGui.QColor("#ffffff"))
        p.drawText(r, QtCore.Qt.AlignCenter, badge)
    p.end()
    return pm


def icon(name: str, color: str = "#d1d4dc", badge: str = "", size: int = _SIZE,
         on_color: str | None = None) -> QtGui.QIcon:
    """Icono ``name`` del color dado (traducido al tema). ``badge``: número en una burbuja (alertas activas).
    ``on_color``: color cuando el botón está activado (p. ej. blanco sobre el azul de la herramienta elegida)."""
    ic = QtGui.QIcon(_render(name, theme.c(color), badge, size))
    if on_color:
        ic.addPixmap(_render(name, on_color, badge, size), QtGui.QIcon.Normal, QtGui.QIcon.On)
    return ic


def swatch(color: str, size: int = _SIZE) -> QtGui.QIcon:
    """Cuadro relleno del color elegido para dibujar (se usa tal cual, sin traducirlo al tema)."""
    return QtGui.QIcon(_render("swatch", color, "", size))
