"""Consenso técnico: 20 indicadores populares votan alcista (+1), neutral (0) o bajista (-1).

El puntaje es el promedio de los votos × 100 (de -100 a +100). Se calcula vela por vela, así que
sirve igual en 1 hora, 1 día, 1 semana o 1 mes: depende solo de las velas que se le den.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .indicators import (Out, P, _ichimoku, _psar, _supertrend, _safe_div, atr, ema, indicator, rma, rsi, sma,
                         stdev, true_range)

TREND, MOMENTUM, VOLUME = "Tendencia", "Momento", "Volumen"
# colores de los avisos: distintos del verde y rojo de las velas para no confundirse con ellas
WARN_DOWN, WARN_UP = "#ff9800", "#2196f3"

# (puntaje mínimo, veredicto, color)
VERDICTS = [(50, "Muy alcista", "#089981"), (10, "Alcista", "#26a69a"), (-10, "Neutral", "#787b86"),
            (-50, "Bajista", "#ef5350"), (-101, "Muy bajista", "#b71c1c")]


def verdict(score: float) -> tuple[str, str]:
    """Texto y color del veredicto para un puntaje de -100 a 100."""
    if score is None or not np.isfinite(score):
        return "Sin datos", "#787b86"
    for limit, text, color in VERDICTS:
        if score >= limit:
            return text, color
    return VERDICTS[-1][1:]


def _sign(cond_up: pd.Series, cond_dn: pd.Series, valid: pd.Series) -> pd.Series:
    v = pd.Series(np.where(cond_up, 1.0, np.where(cond_dn, -1.0, 0.0)), index=valid.index)
    return v.where(valid)


def _vs_ma(c, ma):
    return _sign(c > ma, c < ma, ma.notna())


def _rising_zero(x):
    """Por arriba de cero y subiendo: alcista · por debajo y bajando: bajista · si no, neutral."""
    up = x > x.shift()
    return _sign((x > 0) & up, (x < 0) & ~up, x.notna() & x.shift().notna())


def _fmt(v, digits=1, suffix=""):
    return "—" if v is None or not np.isfinite(v) else f"{v:,.{digits}f}{suffix}"


def _pct_from(c, ma):
    """«+3.2% sobre la media» para mostrar qué tan lejos está el precio."""
    if not np.isfinite(ma) or not ma:
        return "—"
    return f"{(c / ma - 1) * 100:+.1f}% vs media"


def _out_y(outs, name):
    return next(o.y for o in outs if o.name == name)


def _rules(df: pd.DataFrame):
    """Lista de (nombre, grupo, serie de votos, función que describe el último valor)."""
    c, h, l, v = df["Close"], df["High"], df["Low"], df["Volume"]
    idx = df.index
    rules = []

    # ---------------- tendencia
    for kind, n in (("SMA", 20), ("SMA", 50), ("SMA", 200), ("EMA", 20), ("EMA", 50)):
        ma = sma(c, n) if kind == "SMA" else ema(c, n)
        rules.append((f"Precio vs {kind} {n}", TREND, _vs_ma(c, ma),
                      lambda i, ma=ma: _pct_from(c.iloc[i], ma.iloc[i])))

    s50, s200 = sma(c, 50), sma(c, 200)
    rules.append(("Cruce SMA 50 / 200", TREND, _sign(s50 > s200, s50 < s200, s200.notna()),
                  lambda i: "cruce dorado (50 > 200)" if s50.iloc[i] > s200.iloc[i]
                  else "cruce de la muerte (50 < 200)" if s50.iloc[i] < s200.iloc[i] else "—"))

    ich = _ichimoku(df, 9, 26, 52, 26)
    tk, kj = pd.Series(_out_y(ich, "Tenkan"), idx), pd.Series(_out_y(ich, "Kijun"), idx)
    # la nube que corresponde a hoy es la calculada hace 25 velas
    sa, sb = pd.Series(_out_y(ich, "Senkou A"), idx).shift(25), pd.Series(_out_y(ich, "Senkou B"), idx).shift(25)
    top, bot = np.maximum(sa, sb), np.minimum(sa, sb)
    rules.append(("Ichimoku", TREND,
                  _sign((c > top) & (tk > kj), (c < bot) & (tk < kj), top.notna() & kj.notna()),
                  lambda i: "sobre la nube" if c.iloc[i] > top.iloc[i] else
                  "bajo la nube" if c.iloc[i] < bot.iloc[i] else "dentro de la nube"))

    st = _supertrend(df, 10, 3.0)
    st_up, st_dn = np.isfinite(_out_y(st, "Alcista")), np.isfinite(_out_y(st, "Bajista"))
    rules.append(("Supertrend (10, 3)", TREND, _sign(st_up, st_dn, pd.Series(st_up | st_dn, idx)),
                  lambda i: "tendencia alcista" if st_up[i] else "tendencia bajista" if st_dn[i] else "—"))

    ps = _psar(df, 0.02, 0.02, 0.2)
    ps_up = np.isfinite(_out_y(ps, "Alcista"))
    ps_dn = np.isfinite(_out_y(ps, "Bajista"))
    ps_ok = pd.Series(ps_up | ps_dn, idx)
    ps_ok.iloc[:5] = False  # las primeras velas no tienen dirección todavía
    rules.append(("Parabolic SAR", TREND, _sign(ps_up, ps_dn, ps_ok),
                  lambda i: "puntos bajo el precio" if ps_up[i] else "puntos sobre el precio"))

    up, dn = h.diff(), -l.diff()
    pdm, ndm = up.where((up > dn) & (up > 0), 0.0), dn.where((dn > up) & (dn > 0), 0.0)
    tr = rma(true_range(df), 14)
    pdi, ndi = 100 * _safe_div(rma(pdm, 14), tr), 100 * _safe_div(rma(ndm, 14), tr)
    adx = rma(100 * _safe_div((pdi - ndi).abs(), pdi + ndi), 14)
    strong = adx >= 20  # sin fuerza de tendencia, el DMI no dice nada
    rules.append(("ADX / DMI (14)", TREND, _sign(strong & (pdi > ndi), strong & (pdi < ndi), adx.notna()),
                  lambda i: f"ADX {_fmt(adx.iloc[i])} · +DI {_fmt(pdi.iloc[i])} / -DI {_fmt(ndi.iloc[i])}"))

    # ---------------- momento
    m = ema(c, 12) - ema(c, 26)
    sig = ema(m, 9)
    rules.append(("MACD (12, 26, 9)", MOMENTUM, _sign(m > sig, m < sig, sig.notna()),
                  lambda i: f"MACD {'sobre' if m.iloc[i] > sig.iloc[i] else 'bajo'} la señal"))

    r = rsi(c, 14)
    r_up = r > r.shift()
    rules.append(("RSI (14)", MOMENTUM,
                  _sign(((r < 30) & r_up) | ((r > 55) & (r <= 70)) | ((r > 70) & r_up),
                        ((r > 70) & ~r_up) | ((r < 45) & (r >= 30)) | ((r < 30) & ~r_up), r.notna()),
                  lambda i: _fmt(r.iloc[i]) + (" (sobrecompra)" if r.iloc[i] > 70 else
                                               " (sobreventa)" if r.iloc[i] < 30 else "")))

    ll, hh = l.rolling(14).min(), h.rolling(14).max()
    k = sma(100 * _safe_div(c - ll, hh - ll), 3)
    d = sma(k, 3)
    rules.append(("Estocástico (14, 3, 3)", MOMENTUM, _sign(k > d, k < d, d.notna()),
                  lambda i: f"%K {_fmt(k.iloc[i])} · %D {_fmt(d.iloc[i])}"))

    tp = (h + l + c) / 3
    mad = tp.rolling(20).apply(lambda x: np.mean(np.abs(x - x.mean())), raw=True)
    cci = _safe_div(tp - sma(tp, 20), 0.015 * mad)
    rules.append(("CCI (20)", MOMENTUM, _rising_zero(cci), lambda i: _fmt(cci.iloc[i])))

    wr = -100 * _safe_div(hh - c, hh - ll)
    wr_up = wr > wr.shift()
    rules.append(("Williams %R (14)", MOMENTUM,
                  _sign((wr > -50) & wr_up, (wr < -50) & ~wr_up, wr.notna() & wr.shift().notna()),
                  lambda i: _fmt(wr.iloc[i])))

    mom = c - c.shift(10)
    rules.append(("Momentum (10)", MOMENTUM, _rising_zero(mom), lambda i: _fmt(mom.iloc[i], 2)))

    hl2 = (h + l) / 2
    ao = sma(hl2, 5) - sma(hl2, 34)
    rules.append(("Awesome Oscillator", MOMENTUM, _rising_zero(ao), lambda i: _fmt(ao.iloc[i], 2)))

    mid = sma(c, 20)
    bw = 2 * stdev(c, 20)
    pb = _safe_div(c - (mid - bw), 2 * bw)
    rules.append(("Bandas de Bollinger (20, 2)", MOMENTUM, _vs_ma(c, mid),
                  lambda i: f"%B {_fmt(pb.iloc[i] * 100, 0)}%"))

    # ---------------- volumen (los índices y series macro no tienen: esos dos no votan)
    has_vol = (v.fillna(0) > 0).rolling(20, min_periods=1).mean() > 0.8
    obv = (np.sign(c.diff()).fillna(0) * v.fillna(0)).cumsum()
    obv_ma = sma(obv, 20)
    rules.append(("OBV vs su media (20)", VOLUME, _vs_ma(obv, obv_ma).where(has_vol),
                  lambda i: "acumulación" if obv.iloc[i] > obv_ma.iloc[i] else "distribución"))

    mf = tp * v.fillna(0)
    dtp = tp.diff()
    pos, neg = mf.where(dtp > 0, 0).rolling(14).sum(), mf.where(dtp < 0, 0).rolling(14).sum()
    mfi = 100 - 100 / (1 + _safe_div(pos, neg))
    mfi_up = mfi > mfi.shift()
    rules.append(("Money Flow Index (14)", VOLUME,
                  _sign(((mfi < 20) & mfi_up) | ((mfi > 50) & (mfi <= 80)),
                        ((mfi > 80) & ~mfi_up) | ((mfi < 50) & (mfi >= 20)), mfi.notna()).where(has_vol),
                  lambda i: _fmt(mfi.iloc[i])))
    return rules


def score_series(df: pd.DataFrame, rules=None) -> pd.Series:
    """Puntaje de -100 a 100 en cada vela: promedio de los votos de los indicadores con datos."""
    rules = rules or _rules(df)
    votes = pd.concat([r[2] for r in rules], axis=1)
    enough = votes.notna().sum(axis=1) >= 8  # con muy pocos indicadores el puntaje no es confiable
    return (votes.mean(axis=1) * 100).where(enough)


def group_series(rules, group: str) -> pd.Series:
    """Puntaje de -100 a 100 de un solo grupo (tendencia, momento o volumen)."""
    return pd.concat([r[2] for r in rules if r[1] == group], axis=1).mean(axis=1) * 100


# --------------------------------------------------------------------------- #
# Histéresis: el veredicto solo cambia si el puntaje cruza el límite con margen
# --------------------------------------------------------------------------- #
LEVEL_NAMES = {2: "Muy alcista", 1: "Alcista", 0: "Neutral", -1: "Bajista", -2: "Muy bajista"}
LEVEL_COLORS = {2: "#089981", 1: "#26a69a", 0: "#787b86", -1: "#ef5350", -2: "#b71c1c"}
BOUNDS = {1: 10, 2: 50, 0: -10, -1: -50}  # límite entre el nivel k-1 y k (clave k), sin margen
MARGIN = 10  # dos votos (cada voto mueve el puntaje 5 puntos)


def _plain_level(x: float) -> int:
    return 2 if x >= 50 else 1 if x >= 10 else 0 if x > -10 else -1 if x > -50 else -2


def levels(score: pd.Series, margin: float = MARGIN) -> pd.Series:
    """Nivel (-2 a 2) de cada vela con histéresis: para subir de nivel el puntaje debe pasar el límite
    más ``margin`` y para bajar, el límite menos ``margin``. Un puntaje que oscila alrededor de +10 no
    hace que el veredicto cambie en cada vela, y un cambio real no se retrasa (no hay promedios)."""
    out = np.full(len(score), np.nan)
    state = None
    for i, x in enumerate(score.to_numpy(dtype=float)):
        if not np.isfinite(x):
            state = None
            continue
        if state is None:
            state = _plain_level(x)
        while state < 2 and x >= BOUNDS[state + 1] + margin:
            state += 1
        while state > -2 and x <= BOUNDS[state] - margin:
            state -= 1
        out[i] = state
    return pd.Series(out, index=score.index)


def level_verdict(level) -> tuple[str, str]:
    if level is None or not np.isfinite(level):
        return "Sin datos", "#787b86"
    return LEVEL_NAMES[int(level)], LEVEL_COLORS[int(level)]


# --------------------------------------------------------------------------- #
# Aviso de giro: señales tempranas que no cambian el veredicto, solo advierten
# --------------------------------------------------------------------------- #
# Las reglas se eligieron probando 453 combinaciones en el 70 % más antiguo de la historia diaria de 16
# activos (8 volátiles: cripto y mineras; 8 estables) y se validaron en el 30 % restante y en 1 hora y
# 1 semana, que no se usaron para elegir. Acierto = de los avisos, cuántos vieron cambiar el veredicto en
# las 10 velas siguientes. Cobertura = de los cambios de veredicto, cuántos tuvieron aviso en las 10 previas.
SENSITIVITIES = ["Alta", "Equilibrada", "Moderada", "Estricta"]
OLD_SENSITIVITIES = {"Media": "Equilibrada", "Baja": "Estricta"}  # nombres de la versión anterior
_PRICE = " Ninguna sensibilidad predice el precio mejor que el azar."
SENSITIVITY_NOTES = {
    "Alta": "Avisa ~8 de cada 10 giros, pero ~1 de cada 3 avisos es falso (acierto ~67–71 %)." + _PRICE,
    "Equilibrada": "Acierto ~71–77 % y avisa ~7 de cada 10 giros: el mejor balance entre los dos." + _PRICE,
    "Moderada": "Acierto ~73–79 % y avisa ~5 de cada 10 giros." + _PRICE,
    "Estricta": "Pocos avisos y más certeros (acierto ~77–83 %), pero solo avisa ~3 de cada 10 giros." + _PRICE,
}
NEAR = {"Alta": 20, "Equilibrada": 15, "Moderada": 0}  # puntos del puntaje al límite donde cambia el veredicto
FAST_BARS, FAST_MOVE = 5, 40       # sensibilidad estricta: caída o subida fuerte del puntaje en 5 velas
PANEL_SENSITIVITY = "Equilibrada"  # la ventana la cambia con el selector del panel de consenso


def normalize_sensitivity(value: str) -> str:
    value = OLD_SENSITIVITIES.get(value, value)
    return value if value in SENSITIVITIES else "Equilibrada"


def warning_text(level: int, direction: int) -> str:
    """Cómo se lee un aviso según el veredicto vigente."""
    if level > 0:
        return "perdiendo fuerza"
    if level < 0:
        return "posible giro al alza"
    return "tomando fuerza al alza" if direction > 0 else "tomando fuerza a la baja"


def flip_threshold(level: int, direction: int, margin: float = MARGIN) -> float:
    """Puntaje en el que el veredicto deja su lado (con la histéresis) en la dirección del aviso."""
    if direction < 0:
        return BOUNDS[level] - margin if level > 0 else BOUNDS[0] - margin
    return BOUNDS[level + 1] + margin if level < 0 else BOUNDS[1] + margin


def warnings(score: pd.Series, lvl: pd.Series, momentum: pd.Series, sensitivity: str = "Equilibrada",
             margin: float = MARGIN) -> tuple[pd.Series, list[list[str]]]:
    """Dirección del aviso en cada vela (+1 hacia arriba, -1 hacia abajo, 0 sin aviso) y sus motivos.

    Solo hay aviso cuando la señal va contra el veredicto (o el veredicto es neutral): que el momento
    siga a la tendencia no es noticia.
    - Alta, Equilibrada y Moderada: el momento ya no acompaña (en cero o en contra) **o** el puntaje
      está a menos de 20, 15 o 0 puntos del límite donde cambia el veredicto.
    - Estricta: el momento ya no acompaña **y** el puntaje se movió 40 puntos o más en 5 velas.
    """
    sensitivity = normalize_sensitivity(sensitivity)
    move = score - score.shift(FAST_BARS)
    s, lv, mo, mv = (x.to_numpy(dtype=float) for x in (score, lvl, momentum, move))
    direction = np.zeros(len(s))
    reasons: list[list[str]] = [[] for _ in s]
    for i in range(len(s)):
        if not np.isfinite(lv[i]) or not np.isfinite(s[i]):
            continue
        level = int(lv[i])
        for d in (-1, 1):
            if not (level * d < 0 or (level == 0 and s[i] * d < 0)):
                continue  # el aviso solo va contra el veredicto
            why = []
            mom = np.isfinite(mo[i]) and mo[i] * d >= 0
            if mom:
                why.append(f"el momento ya no acompaña ({mo[i]:+.0f})")
            if sensitivity == "Estricta":
                fast = np.isfinite(mv[i]) and mv[i] * d >= FAST_MOVE
                if not (mom and fast):
                    continue
                why.append(f"el puntaje {'cayó' if d < 0 else 'subió'} {abs(mv[i]):.0f} en {FAST_BARS} velas")
            else:
                thr = flip_threshold(level, d, margin)
                near = (s[i] - thr) * -d <= NEAR[sensitivity]
                if near:
                    why.append(f"el puntaje ({s[i]:+.0f}) está a {abs(s[i] - thr):.0f} puntos de cambiar "
                               f"el veredicto (cambia en {thr:+.0f})")
                if not why:
                    continue
            direction[i], reasons[i] = d, why
            break
    return pd.Series(direction, index=score.index), reasons


def _sens(value: str) -> str:
    return PANEL_SENSITIVITY if value == "Igual que el panel" else normalize_sensitivity(value)


def _runs(x: np.ndarray) -> list[tuple[int, int, int]]:
    """(valor, inicio, fin) de cada tramo de valores iguales consecutivos."""
    b = np.flatnonzero(np.diff(x) != 0) + 1
    st, en = np.concatenate([[0], b]), np.concatenate([b, [len(x)]])
    return [(int(x[s]), int(s), int(e)) for s, e in zip(st, en)]


def trend_legs(lvl: pd.Series) -> dict | None:
    """Duración del lado actual del veredicto y cómo se compara con los tramos anteriores del símbolo.

    Un tramo alcista dura hasta que el veredicto pasa a bajista (y al revés): una pausa en neutral no
    lo corta, porque así se partiría una misma tendencia en pedazos. El primer tramo no se compara:
    empezó antes de la historia cargada.
    """
    v = lvl.to_numpy(dtype=float)
    ok = np.isfinite(v)
    if not ok.any() or not ok[-1]:
        return None
    first = int(np.flatnonzero(~ok)[-1] + 1) if (~ok).any() else 0
    side = np.sign(v[first:]).astype(int)
    leg = side.copy()
    for i in range(1, len(leg)):           # el neutral sigue el lado anterior
        if leg[i] == 0:
            leg[i] = leg[i - 1]
    legs = _runs(leg)
    cur_val, cur_s, cur_e = legs[-1]
    out = {"side": int(side[-1]), "offset": first}
    if side[-1] == 0:                       # neutral ahora: cuánto lleva y de dónde viene
        n0 = _runs(side)[-1]
        out.update(bars=n0[2] - n0[1], start=n0[1] + first, prev_side=cur_val or None,
                   prev_bars=(n0[1] - cur_s) if cur_val else None)
        return out
    past = [e - s for val, s, e in legs[1:-1] if val == cur_val]
    n = cur_e - cur_s
    reached = [p for p in past if p >= n]
    out.update(bars=n, start=cur_s + first, pauses=int((side[cur_s:cur_e] == 0).sum()),
               past=len(past), longer_than=float(np.mean(np.array(past) < n)) if past else None,
               reached=len(reached), more=float(np.median(np.array(reached) - n)) if reached else None)
    return out


def evaluate(df: pd.DataFrame, sensitivity: str = "Equilibrada") -> dict:
    """Lectura de la última vela: puntaje, veredicto con histéresis, avisos y el voto de cada indicador."""
    if df is None or len(df) < 30:
        raise ValueError("Hay muy pocas velas para calcular el consenso.")
    rules = _rules(df)
    score = score_series(df, rules)
    lvl = levels(score)
    warn, reasons = warnings(score, lvl, group_series(rules, MOMENTUM), sensitivity)
    i = len(df) - 1
    items, groups = [], {}
    for name, group, votes, describe in rules:
        vote = votes.iloc[i]
        ok = np.isfinite(vote)
        try:
            detail = describe(i) if ok else "sin datos suficientes"
        except Exception:  # noqa: BLE001 - un detalle que no se pudo escribir no invalida el voto
            detail = "—"
        items.append({"name": name, "group": group, "vote": int(vote) if ok else None, "detail": detail})
        if ok:
            groups.setdefault(group, []).append(vote)
    s = score.iloc[i]
    level = int(lvl.iloc[i]) if np.isfinite(lvl.iloc[i]) else None
    # cuántas velas lleva el aviso activo (para saber si es nuevo o ya viene de antes)
    legs = trend_legs(lvl)
    if legs:
        legs["since"] = df.index[legs["start"]]
    w = int(warn.iloc[i])
    streak = 0
    while w and streak <= i and int(warn.iloc[i - streak]) == w:
        streak += 1
    return {
        "score": float(s) if np.isfinite(s) else None,
        "prev": float(score.iloc[i - 1]) if i and np.isfinite(score.iloc[i - 1]) else None,
        "level": level,
        "warning": w,
        "warning_text": warning_text(level, w) if w and level is not None else "",
        "warning_reasons": reasons[i],
        "warning_bars": streak,
        "legs": legs,  # cuánto lleva la tendencia actual y cómo se compara con las anteriores
        "groups": {g: float(np.mean(vs) * 100) for g, vs in groups.items()},
        "items": items,
        "bull": sum(1 for it in items if it["vote"] == 1),
        "neutral": sum(1 for it in items if it["vote"] == 0),
        "bear": sum(1 for it in items if it["vote"] == -1),
        "time": df.index[i],
        "close": float(df["Close"].iloc[i]),
    }


@indicator("consensus", "Consenso técnico (20 indicadores)", "Consenso", "Tendencia", False,
           [P("margin", "Margen de histéresis", 10, 0, 30, in_label=False),
            P("warn", "Marcar avisos de giro", "Sí", options=["Sí", "No"], in_label=False),
            P("sens", "Sensibilidad de los avisos", "Igual que el panel",
              options=["Igual que el panel"] + SENSITIVITIES, in_label=False)],
           levels=[-50, -10, 10, 50], yrange=(-100, 100),
           description="Promedio de votos de 20 indicadores populares (medias, Ichimoku, Supertrend, SAR, ADX, "
                       "MACD, RSI, Estocástico, CCI, %R, Momentum, AO, Bollinger, OBV y MFI). "
                       "Sobre +10 alcista, sobre +50 muy alcista; bajo -10 bajista, bajo -50 muy bajista. "
                       "El color de las barras sigue el veredicto con histéresis (gris = neutral). "
                       "Avisos de giro: ▼ naranja arriba = la subida pierde fuerza, ▲ azul abajo = posible "
                       "giro al alza.")
def _consensus(df, margin=MARGIN, warn="Sí", sens="Igual que el panel", **_old):  # _old: parámetros de versiones anteriores
    rules = _rules(df)
    s = score_series(df, rules)
    lvl = levels(s, margin)
    outs = [
        Out("Consenso", s, kind="hist", mask=(lvl > 0).to_numpy(), color="#26a69ab0", color2="#ef5350b0"),
        # el neutral va encima, en gris, para que se vea cuándo el veredicto no es ni uno ni otro
        Out("Neutral", s.where(lvl == 0), kind="hist", color="#787b86", color2="#787b86", show_value=False),
    ]
    if warn == "Sí":
        w, _ = warnings(s, lvl, group_series(rules, MOMENTUM), _sens(sens), margin)
        outs.append(Out("Aviso bajista", np.where(w < 0, 95.0, np.nan), kind="dots", color=WARN_DOWN,
                        show_value=False, opts={"size": 7, "symbol": "t", "outline": True}))
        outs.append(Out("Aviso alcista", np.where(w > 0, -95.0, np.nan), kind="dots", color=WARN_UP,
                        show_value=False, opts={"size": 7, "symbol": "t1", "outline": True}))
    return outs


@indicator("consensus_warn", "Consenso técnico: avisos de giro (sobre el precio)", "Avisos", "Tendencia", True,
           [P("margin", "Margen de histéresis", MARGIN, 0, 30, in_label=False),
            P("mark", "Marcar", "Cada vela", options=["Cada vela", "Solo al empezar"], in_label=False),
            P("size", "Tamaño del triángulo", 10, 3, 30, in_label=False),
            P("sens", "Sensibilidad de los avisos", "Igual que el panel",
              options=["Igual que el panel"] + SENSITIVITIES, in_label=False)],
           description="Los avisos de giro del Consenso técnico dibujados sobre las velas: triángulo naranja (▼) arriba "
                       "cuando una subida pierde fuerza (o el neutral toma fuerza a la baja) y triángulo azul (▲) abajo "
                       "cuando hay posible giro al alza (o el neutral toma fuerza al alza). No cambian el veredicto: "
                       "advierten que el veredicto puede estar por cambiar. Sensibilidad alta: más avisos y más "
                       "falsos; baja: pocos avisos y más certeros.")
def _consensus_warn(df, margin=MARGIN, mark="Cada vela", size=10, sens="Igual que el panel", **_old):
    rules = _rules(df)
    s = score_series(df, rules)
    w, _ = warnings(s, levels(s, margin), group_series(rules, MOMENTUM), _sens(sens), margin)
    w = w.to_numpy()
    if mark == "Solo al empezar":
        prev = np.concatenate([[0.0], w[:-1]])
        w = np.where(w != prev, w, 0.0)
    gap = (atr(df, 14) * 0.6).to_numpy()  # separación de la vela, proporcional a su tamaño típico
    hi, lo = df["High"].to_numpy(dtype=float), df["Low"].to_numpy(dtype=float)
    # triángulos con borde que apuntan hacia donde advierten: ▼ naranja arriba, ▲ azul abajo
    return [
        Out("Aviso bajista", np.where(w < 0, hi + gap, np.nan), kind="dots", color=WARN_DOWN,
            show_value=False, autoscale=False, opts={"size": size, "symbol": "t", "outline": True}),
        Out("Aviso alcista", np.where(w > 0, lo - gap, np.nan), kind="dots", color=WARN_UP,
            show_value=False, autoscale=False, opts={"size": size, "symbol": "t1", "outline": True}),
    ]
