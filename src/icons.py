"""Iconos de la interfaz dibujados con trazos (sin emoji): se ven igual en cualquier versión de Windows,
son nítidos con cualquier escala de pantalla y toman el color del tema."""
from __future__ import annotations

import math

from PySide6 import QtCore, QtGui

from . import theme

_SIZE = 18  # puntos lógicos; se dibujan al doble para pantallas con escala


def _draw(name: str, p: QtGui.QPainter):
    """Cada icono en un lienzo de 24 × 24."""
    P = QtCore.QPointF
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


def icon(name: str, color: str = "#d1d4dc", badge: str = "") -> QtGui.QIcon:
    """Icono ``name`` del color dado (traducido al tema). ``badge``: número en una burbuja (alertas activas)."""
    scale = 2
    pm = QtGui.QPixmap(_SIZE * scale, _SIZE * scale)
    pm.fill(QtCore.Qt.transparent)
    pm.setDevicePixelRatio(scale)
    p = QtGui.QPainter(pm)
    p.setRenderHint(QtGui.QPainter.Antialiasing)
    p.scale(_SIZE / 24, _SIZE / 24)
    pen = QtGui.QPen(QtGui.QColor(theme.c(color)), 1.8)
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
        r = QtCore.QRectF(_SIZE - w, 0, w, 9)
        p.setPen(QtCore.Qt.NoPen)
        p.setBrush(QtGui.QColor("#2962ff"))
        p.drawRoundedRect(r, 4.5, 4.5)
        p.setPen(QtGui.QColor("#ffffff"))
        p.drawText(r, QtCore.Qt.AlignCenter, badge)
    p.end()
    return QtGui.QIcon(pm)
