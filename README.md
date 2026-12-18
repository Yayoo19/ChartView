# ChartView

Aplicación de escritorio en Python para graficar acciones de México (BMV), EE.UU. y criptomonedas, con más de 70 indicadores técnicos, perfil de volumen, herramientas de dibujo, mapa de calor y temas claro y oscuro. Corre localmente; los datos se descargan de Yahoo Finance y, para cripto, de Binance.

## Ejecutar

Requiere Python 3.10 o más reciente. Desde la carpeta del proyecto, la primera vez:

```
python -m venv .venv
```

Windows:

```
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python src\main.py
```

Linux / macOS:

```
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python src/main.py
```

Las siguientes veces basta con la última línea.

## Símbolos

Hay un solo buscador (arriba a la izquierda, Ctrl+L) para todos los mercados. Escribe un símbolo o un nombre ("walmex", "apple", "bitcoin", "nikkei", "bono 10") y elige una sugerencia. Si presionas Enter sin elegir, se abre la mejor sugerencia. Si escribes un nombre que no es un símbolo, se busca por nombre.

| Región | Ejemplos |
|---|---|
| México (BMV) | `WALMEX.MX`, `AMXB.MX`, `GFNORTEO.MX` · IPC: `^MXX` · dólar: `MXN=X` |
| EE.UU. | `AAPL`, `SPY`, `^GSPC`, `GC=F` |
| Asia | `^N225` (Nikkei), `^HSI` (Hang Seng), `^KS11` (KOSPI), `000001.SS` (Shanghai) · acciones: `7203.T` Tokio, `0700.HK` Hong Kong, `600519.SS` China, `005930.KS` Corea |
| Macro EE.UU. | `MACRO:M2`, `MACRO:FED_BALANCE`, `MACRO:UST2Y`, `MACRO:UST10Y`, `MACRO:SPREAD_10Y2Y` (Reserva Federal vía DBnomics) · bonos en Yahoo: `2YY=F`, `^TNX`, `ZT=F`, `ZN=F`, `TLT` · con clave de FRED: `FRED:WALCL`, `FRED:M2SL`… |
| Cripto | `BTC-USD`, `ETH-USD`, `SOL-USD`, `BTC-EUR` |

**Archivo → Búsqueda avanzada** (Ctrl+F) muestra los resultados en una tabla con bolsa y tipo.

### Comparar, ratios y diferenciales

- **Comparar** (botón Comparar): agrega uno o más símbolos sobre la gráfica. El eje pasa a **% de cambio desde el inicio del periodo** (1A, 5A…, abajo de la gráfica), así todas las líneas arrancan en 0 %. La leyenda muestra el % y el precio de cada uno, y con ✕ (o clic derecho) quitas una comparación.
- **Ratio:** escribe `A/B` en el buscador, por ejemplo `AAPL/^GSPC` (fuerza relativa contra el S&P 500), `GC=F/SI=F` (oro/plata) o `BTC-USD/ETH-USD`.
- **Diferencial:** escribe `A - B` con espacios alrededor del guion, por ejemplo `MACRO:UST10Y - MACRO:UST2Y`. Los espacios hacen falta porque hay tickers con guion, como `BTC-USD`.
- Los ratios y diferenciales se comportan como cualquier símbolo: velas, indicadores, dibujos, alertas y lista de seguimiento. Si los mercados tienen horarios distintos (cripto contra acciones), se usa el último dato disponible de cada uno.

## Interfaz

- **Barra superior:** menú (☰), lápiz (herramientas de dibujo), buscador, intervalos rápidos (5m, 15m, 1h, 4h, D, Sem, Mes: cuánto dura cada vela) y la lista con todos los intervalos; luego el tipo de gráfica, Indicadores, Comparar, el diseño de gráficas y ⟳ (actualizar todas las gráficas, F5). Los iconos se dibujan con el color del tema.
- **Encabezado:** el símbolo, el precio y los datos de la vela van dentro de la gráfica, arriba a la izquierda, sobre un fondo translúcido, y dejan pasar el mouse. La gráfica de precio deja libre arriba la altura del encabezado para que las velas no pasen por debajo del texto.
- **Al cargar:** mientras se descarga otro símbolo o intervalo, la gráfica anterior se atenúa y dice «Cargando…», para que nunca parezca que esas velas son del símbolo nuevo. Si algo no carga, aparece un aviso sobre la gráfica con **Reintentar**; se cierra con ✕ o al abrir otro símbolo.
- **Columna de iconos a la derecha:** listas de seguimiento, análisis y alertas (la campana lleva el número de alertas activas). Las listas y el análisis abren un panel a la vez; otro clic lo cierra. La app recuerda cuál dejaste abierto.
- **Panel inferior:** un clic en una pestaña lo abre, otro clic en la misma lo pliega (también Ctrl+J; la flecha ▴/▾ de la pestaña dice cuál de las dos hará), y su borde superior cambia la altura.
  - **Movimientos:** los símbolos de la lista activa, de mayor a menor cambio. Un clic abre el símbolo.
  - **Alertas:** las últimas alertas disparadas. Un clic abre el símbolo. Las que llegan con la pestaña cerrada se cuentan en ella («Alertas ● 2») hasta que la abras.
  - **Notas:** texto libre por símbolo, que se guarda solo. «Notas ●» indica que el símbolo abierto tiene notas.
  - **Mapa de calor** (también Ver → Mapa de calor de la lista o Ctrl+M): un cuadro por símbolo de la lista activa, agrupados por sección y ordenados de mayor a menor cambio del día. Verde si sube y rojo si baja, más intenso cuanto mayor es el cambio; el selector de la derecha (± 1 % a ± 10 %) fija con qué cambio se llega al color más fuerte. Un clic abre el símbolo. Todos los cuadros miden lo mismo. Usa las mismas cotizaciones que la lista, así que se actualiza con ella; para ver otra lista, cámbiala en el panel de listas.
- **Debajo de la gráfica:** cuánta historia ver (rango: 1D, 5D, 1M, 3M, 6M, YTD, 1A, 2A, 5A, 10A, Todo), escala Log, %, Invertir, actualización Auto, Ver todo y Recientes. Lo elegido o encendido se marca en azul. En intervalos intradía se desactivan los rangos que Yahoo no ofrece.
- **Panel de análisis** (icono de barras a la derecha, Ver → Panel de análisis o Ctrl+E), para acciones con cobertura de analistas:
  - Market cap de la empresa, en su moneda de cotización. También aparece en acciones sin cobertura de analistas.
  - Próximo reporte trimestral con su fecha, la utilidad por acción y los ingresos estimados.
  - Historial de reportes: estimado contra real y sorpresa en %.
  - Estimaciones del trimestre y año actual y siguiente.
  - Recomendaciones de analistas (consenso y su cambio en 3 meses) y precio objetivo a 12 meses (bajo, promedio, alto) con el potencial contra el precio actual.
  - Últimos cambios de calificación (EE.UU.) y la próxima fecha de dividendo.
  - Datos de Yahoo Finance. Cripto, índices, materias primas y series macro no tienen esta información.
- **Consenso técnico** (icono de balanza a la derecha, Ver → Consenso técnico o Ctrl+K): dice si el símbolo está alcista o bajista según 20 indicadores populares, en 1 hora, 4 horas, 1 día, 1 semana, 2 semanas y 1 mes, más el intervalo de la gráfica si es otro. Cada indicador vota alcista (+1), neutral (0) o bajista (-1); el puntaje es el promedio × 100: sobre +10 alcista, sobre +50 muy alcista, bajo -10 bajista y bajo -50 muy bajista. Un clic en un periodo muestra el voto y la lectura de cada indicador, y el resumen por grupo (tendencia, momento, volumen). **Alineación entre periodos:** una franja con un color por periodo (de 1 hora a 1 mes) y su lectura: alineada al alza o a la baja, mayormente alcista o bajista (con la excepción), retroceso dentro de una tendencia alcista (semana, 2 semanas y mes alcistas, algún periodo menor ya baja), rebote dentro de una tendencia bajista, o mixta. **Duración del tramo:** en el detalle de cada periodo, cuántas velas lleva la tendencia actual y desde qué fecha (una pausa en neutral no la corta), qué tan larga es comparada con los tramos anteriores del mismo lado en ese símbolo y, de los que llegaron a durar lo mismo, en cuántas velas más terminó la mitad. Si el veredicto está en neutral, dice cuánto lleva así y de qué tramo viene. Los indicadores son: precio contra SMA 20, 50 y 200 y EMA 20 y 50, cruce SMA 50/200, Ichimoku, Supertrend, Parabolic SAR, ADX/DMI, MACD, RSI, Estocástico, CCI, Williams %R, Momentum, Awesome Oscillator, Bollinger, OBV y MFI (los dos de volumen no votan en índices ni series sin volumen). Para no cambiar con cada vela, el veredicto tiene histéresis: solo cambia si el puntaje pasa el límite con 10 puntos de margen (pasa a alcista en +20 y deja de serlo en 0; a muy alcista en +60 y deja de serlo en +40; igual del lado bajista). El margen se ajusta en la configuración del indicador. El **aviso de giro** (⚠) no cambia el veredicto, solo advierte que puede estar por cambiar. Su **sensibilidad** se elige arriba del panel. Hay cuatro niveles, de más avisos a más certeros: **Alta** (el momento ya no acompaña o el puntaje está a menos de 20 puntos de cambiar el veredicto; acierta ~67–71 %, avisa ~8 de cada 10 giros), **Equilibrada**, la inicial (igual, a menos de 15 puntos; acierta ~71–77 %, avisa ~7 de cada 10), **Moderada** (el momento ya no acompaña; acierta ~73–79 %, avisa ~5 de cada 10) y **Estricta** (el momento ya no acompaña y el puntaje se movió 40 puntos o más en 5 velas; acierta ~77–83 %, avisa ~3 de cada 10). Las reglas se eligieron con la historia de 16 activos y se validaron con datos que no se usaron para elegirlas y con 24 acciones populares. Acierto = de los avisos, cuántos vieron cambiar el veredicto en las 10 velas siguientes; cobertura = de los cambios de veredicto, cuántos tuvieron aviso antes. Ninguna sensibilidad predice el precio mejor que el azar: el aviso dice que los indicadores se están volteando, no hacia dónde irá el precio. En Alta y Equilibrada también avisa cuando el periodo menor de la tabla ya tiene el veredicto contrario. Los indicadores siguen la sensibilidad del panel, salvo que en su configuración se elija otra. En el detalle se ve el motivo y desde hace cuántas velas está activo. El botón «Mostrar avisos en la gráfica» del panel dibuja los avisos sobre las velas de la gráfica activa: triángulo naranja (▼) arriba cuando la subida pierde fuerza y triángulo azul (▲) abajo cuando hay posible giro al alza; tienen borde y colores distintos de las velas para no confundirse con ellas (indicador «Consenso técnico: avisos de giro»; en su configuración se elige el tamaño del triángulo y si se marca cada vela o solo la primera de cada aviso). La última vela puede estar en curso. Es una lectura técnica, no una recomendación.
- **Paneles inferiores (RSI, MACD, volumen…):** arrastra el borde entre dos paneles para cambiar su altura; la app la recuerda. Arrastra el eje de valores de un panel o usa la rueda sobre él para estirar la escala, y después arrastra dentro del panel para moverla en vertical. Doble clic dentro de un panel lo oculta y deja solo una franja con su nombre; otro doble clic en la franja lo vuelve a mostrar. Doble clic en el eje vuelve a la escala automática, doble clic en un borde a las alturas originales, y Ver → Restablecer paneles inferiores deshace todo, incluidos los paneles ocultos. La escala a mano se mantiene al actualizar y se reinicia al cambiar de símbolo o intervalo.
- **Cuenta regresiva:** en todos los intervalos, la etiqueta del último precio muestra cuánto falta para que cierre la vela actual, según el horario de cada mercado (cripto opera todo el día y cierra a la medianoche UTC). Las velas de semana, mes o más cierran con la última sesión hábil de su periodo. Si la vela ya cerró (mercado cerrado) no se muestra.
- **Cuadrícula de fondo:** Ver → Cuadrícula (sin cuadrícula, suave, media o fuerte); Ctrl+G la enciende y apaga.
- **Tema:** Ver → Tema (oscuro o claro); Ctrl+T cambia entre los dos sin reiniciar. En el tema claro, las líneas blancas (como la SMA 200 inicial) se dibujan en negro.
- **Colores de las velas:** Ver → Colores de las velas elige el color alcista y el bajista. Aplica a velas, barras, Heikin Ashi, Renko, Kagi, Point & Figure, línea base y al perfil de volumen. «Restablecer» vuelve al verde y rojo originales.
- **Menú ☰:** Archivo (buscar, importar CSV, guardar imagen), Ver (paneles, escala, cuadrícula, actualización, pantalla completa), Herramientas (indicadores, alertas, clave de FRED) y Ayuda (atajos de teclado: F1, y consejos para empezar, que también se muestran solos la primera vez).

### Varias gráficas

- **Diseño:** el botón de cuadrícula arriba a la derecha (o Ver → Diseño de gráficas) acomoda de 1 a 8 gráficas en columnas, filas o cuadrícula. Arrastra el borde entre dos gráficas para cambiar su tamaño. La app recuerda el diseño, los tamaños y cada gráfica.
- **Gráfica activa:** la del borde azul; se elige con un clic. La barra superior, los rangos, Indicadores, Comparar, el panel de análisis y la lista de seguimiento actúan sobre ella. El símbolo, el intervalo, el periodo, el tipo, la escala log, los indicadores y las comparaciones son propios de cada gráfica.
- **Al agregar gráficas:** una nueva empieza como copia de la activa. Si reduces el diseño, las que sobran se guardan y regresan al volver a ampliarlo.
- **Diseños guardados** (en el mismo botón): «Guardar el diseño actual…» guarda con nombre el acomodo y lo que muestra cada gráfica (símbolo, intervalo, tipo, indicadores, comparaciones). Al elegir uno guardado se abre tal cual; «Eliminar» lo borra.
- **Sincronizar** (en el mismo botón): símbolo, intervalo, cursor (encendido por omisión) y rango de tiempo. Sincronizar el rango también lleva a todas el periodo que elijas abajo de la gráfica. Un símbolo solo pasa a las demás cuando ya cargó, así que uno mal escrito no las afecta.
- **Cursor y rango entre mercados:** en intradía se alinean por el instante real, aunque cada gráfica muestre la hora de su mercado: las 15:30 de Nueva York coinciden con las 19:30 o 20:30 UTC de Binance, según el horario de verano. Si alguna de las gráficas es diaria o mayor, se alinean por la fecha de calendario. Las series sin zona horaria conocida, como las macro o los CSV, se alinean por la fecha que muestran.
- **Dibujos:** son del símbolo, así que aparecen en todas las gráficas que lo muestren. La barra de dibujo es una sola: elige la herramienta y dibuja en la gráfica que quieras.
- **Actualización:** ⟳ y Auto actualizan todas las gráficas; las que muestran lo mismo comparten una sola descarga. Con muchas gráficas distintas y Auto muy frecuente, Yahoo podría limitar las peticiones.

### Datos macro

- **Catálogo de la Fed** (sin registro): M2 y M1 (H.6, mensual desde 1959), balance de la Fed (H.4.1, semanal desde 2002), tasas del Tesoro y fondos federales (H.15, diario) y los diferenciales de la curva.
- **FRED**: en Herramientas → *Clave API de FRED* escribes una clave gratuita (https://fredaccount.stlouisfed.org/apikeys). Con ella abres cualquier serie de FRED escribiendo `FRED:` y su ID, por ejemplo `FRED:WALCL`.
- **Series propias / ISM PMI**: el ISM PMI no se publica en ninguna fuente gratuita (FRED lo retiró en 2016). Guarda el histórico en un CSV con dos columnas, fecha y valor, e impórtalo en Archivo → *Importar serie desde CSV*. Queda como `CSV:<NOMBRE>`. Para actualizarlo, vuelve a importar el CSV con el mismo nombre.
- Las series con un solo valor por fecha se dibujan como línea. Con un intervalo más amplio que la serie (p. ej. tasas diarias en 1 semana) se arman velas.
- Para ver el crecimiento anual de M2, agrega el indicador ROC con periodo 12 en intervalo mensual.

## Uso

- Rueda del mouse: zoom en el tiempo · arrastrar: desplazar · el eje Y se ajusta solo.
- **Indicadores** (Ctrl+I): catálogo por categorías, parámetros editables, color y orden. La flecha del botón agrega un indicador directo con valores por defecto.
- **Plantillas de indicadores** (flecha del botón Indicadores → Plantillas): guarda con nombre los indicadores de la gráfica activa, con sus parámetros y colores, y aplícalos después a cualquier símbolo o gráfica. Aplicar una plantilla sustituye los indicadores que hubiera.
- **Leyenda de la gráfica:** al pasar el mouse sobre un indicador (por ejemplo "EMA 20") aparecen ⚙ configurar, 👁 ocultar/mostrar y ✕ quitar; con clic derecho, el mismo menú. Los ocultos quedan en gris para volver a mostrarlos; si hay dos o más, se juntan en un renglón («2 ocultos: …») que se despliega al pasar el mouse. La leyenda escribe el primer parámetro y, después, solo hasta el último que cambiaste («RSI 14», «MACD 12», «MACD 12 26 5»). En Renko, Kagi, Point & Figure y Line Break, los datos del cursor muestran la barra («Ladrillo 24,650 → 23,800») en lugar de un cambio que se confundiría con el del día.
- Tipos de gráfica: velas, velas huecas, Heikin Ashi, barras OHLC, línea, área, línea base, Renko, Kagi, Point & Figure y Line Break.
  - **Línea base:** verde arriba y rojo abajo de la mitad del rango visible.
  - **Renko, Kagi, Point & Figure y Line Break** no siguen el tiempo: los indicadores y dibujos se calculan sobre sus barras, la etiqueta de precio muestra el último precio real y no hay cuenta regresiva. Comparar no aplica en estos tipos. El botón ⚙ junto al tipo ajusta el tamaño del ladrillo o cuadro, la reversa o las líneas; en 0, el tamaño sale del ATR de 14 velas.
- **%** (abajo de la gráfica o Alt+P): etiqueta el eje en % desde la primera vela visible. Se excluye con Log.
- **Invertir** (abajo de la gráfica, Ver → Invertir escala o Alt+I): voltea la gráfica de precio de cabeza, con los precios altos abajo, para ver el movimiento al revés y revisar si un patrón se sostiene sin el sesgo alcista o bajista. Se guarda por gráfica y se combina con Log o %. Los indicadores de los paneles inferiores no se voltean.
- **Log** (abajo de la gráfica o Alt+L): escala logarítmica en la gráfica de precio, incluidos los indicadores dibujados sobre ella.
- Intervalos de 1 minuto a 12 meses. Las velas de 4 horas se arman con datos de 1 hora, las de 2 y 3 días con velas diarias, y las de 2 semanas con velas semanales (siempre empiezan en lunes). Las de 2 y 3 días cuentan días hábiles, salvo en cripto, que cuenta días de calendario; un festivo acorta la vela que le toca. Las de 3 días de BTC y ETH coinciden con las de Binance; en otros pares los bloques pueden empezar en otro día, porque Binance los cuenta desde que listó cada par. Las de 2, 3, 6 y 12 meses se arman con velas mensuales, alineadas a bimestres, trimestres, semestres y años del calendario.
- El panel de listas se abre y se cierra con su icono a la derecha, con la ✕ o con Ctrl+B.
- **Teclado en la lista:** las flechas ↑ ↓ (y Re Pág, Av Pág, Inicio, Fin) recorren la lista y abren cada símbolo; Supr quita el seleccionado.
- **Deshacer:** al quitar un símbolo, la barra de estado muestra «Deshacer» unos segundos y lo regresa a su lugar.
- El precio de un símbolo que está abierto en una gráfica es el mismo en la lista. Al pasar el mouse por el precio se ve de qué hora es.
- Varias listas de seguimiento: el menú ⋯ crea, duplica, renombra y elimina listas. Cada símbolo muestra debajo el nombre de la empresa o serie. Con clic derecho copias un símbolo a otra lista o creas una alerta.
- Orden y secciones a tu gusto:
  - **Ordenar:** arrastra un símbolo para cambiarlo de lugar o pasarlo a otra sección. También puedes arrastrar una sección completa.
  - **Secciones:** crea secciones con el nombre que quieras desde el menú ⋯ o con clic derecho. Con clic derecho sobre una sección la renombras, la ordenas de la A a la Z o la eliminas.
  - **Mover sin arrastrar:** clic derecho sobre el símbolo → «Mover a sección».
  - **Agregar actual:** pone el símbolo en la sección seleccionada. Si no hay ninguna seleccionada, va a la de su mercado. El orden nunca cambia solo.
- **Dibujo** (barra vertical a la izquierda de la gráfica; se oculta y se muestra con el **lápiz** de la barra superior, Ver → Herramientas de dibujo o Ctrl+D):
  - Herramientas agrupadas: cursor; líneas (horizontal, rayo horizontal, vertical, tendencia, rayo, flecha); canales (canal paralelo, tridente de Andrews, canal de regresión); formas (rectángulo, círculo/elipse, dibujo libre); texto e imagen (texto, nota, globo de texto, imagen PNG/JPG…); Fibonacci y Gann (retroceso, extensión por tendencia, abanico, zonas de tiempo, caja de Gann); patrones (onda de impulso de Elliott, corrección ABC, XABCD); trading (medir, rango de fecha y precio, posición larga, posición corta, VWAP anclado, perfil de volumen de rango fijo); borrador. La flechita de cada grupo abre sus herramientas y el botón recuerda la última que usaste.
  - **Medir:** Shift+clic (o Shift+arrastrar) en cualquier momento, o la herramienta de la regla (grupo Trading). Muestra el cambio de precio, el %, las velas y el tiempo. Otro clic o Esc la quita; no se guarda.
  - **Posición larga o corta:** clic o arrastra hasta el objetivo. Las asas ajustan objetivo, stop y ancho, y la caja muestra el riesgo/beneficio.
  - **VWAP anclado:** clic en la vela de inicio. Arrastra el asa para cambiarla. Las series sin volumen no lo tienen.
  - **Canal, tridente y extensión de Fibonacci** se trazan con 3 clics.
  - **Patrones:** la onda de Elliott se traza con 6 clics (inicio y ondas 1 a 5), la corrección ABC con 4 y el XABCD con 5. Cada punto lleva su número o letra. El XABCD muestra sobre las líneas punteadas la proporción de cada tramo: AB/XA, BC/AB, CD/BC y AD/XA.
  - **Abanico de Fibonacci:** arrastra de inicio a fin; cada rayo sale del inicio y pasa por un nivel del retroceso. **Zonas de tiempo:** arrastra el ancho de una unidad y aparecen líneas verticales a 0, 1, 2, 3, 5, 8, 13… unidades. **Caja de Gann:** arrastra de esquina a esquina; divide el precio y el tiempo en 25 %, 38.2 %, 50 %, 61.8 % y 75 %.
  - **Canal de regresión:** arrastra sobre las velas; traza la recta de regresión de los cierres de ese tramo y dos paralelas a 2 desviaciones estándar. Solo en la gráfica de precio.
  - **Rango de fecha y precio:** como Medir, pero se queda en la gráfica: cambio de precio, %, velas y tiempo.
  - **Nota y globo de texto:** la nota es un texto en un recuadro; el globo se arrastra desde lo que señalas hasta donde va el texto. Clic derecho → «Editar texto…» en ambos.
  - **Perfil de volumen de rango fijo:** arrastra sobre las velas a medir. Muestra el volumen de ese tramo por nivel de precio, con el área de valor (70 %) más marcada y el POC como línea punteada. Clic derecho → «Filas del perfil» (12, 24, 48 o 96). Solo en la gráfica de precio.
  - **Sobre indicadores:** todas las herramientas funcionan también en los paneles inferiores (RSI, MACD, volumen…) para marcar tendencias o formaciones: dibuja en el panel que quieras. Cada dibujo queda ligado a ese indicador y a su valor, y reaparece si lo quitas y lo vuelves a agregar. Las líneas verticales cruzan siempre todos los paneles.
  - **Imán** (el icono de herradura): al dibujar, el punto se pega a la apertura, máximo, mínimo o cierre de la vela. En un panel se pega a las líneas del indicador. En modo débil solo si estás cerca; en modo fuerte, siempre. Un clic en el imán lo enciende o apaga y la flechita elige el modo. No aplica al dibujo libre.
  - Con el cursor (la flecha de arriba) puedes mover y redimensionar lo dibujado. Clic derecho sobre un dibujo cambia el color o el grosor, lo duplica, lo bloquea o lo elimina. Uno bloqueado no se mueve ni se borra con el borrador.
  - Esc cancela la herramienta, Ctrl+Z deshace y Ctrl+Y rehace (crear, mover, cambiar de estilo y borrar, por símbolo y mientras la app siga abierta), el ojo oculta los dibujos y la papelera los borra todos. Cada herramienta tiene su propio icono, que también aparece junto a su nombre en el menú del grupo.
  - Se guardan por símbolo, anclados a fecha y precio, así que siguen en su lugar al cambiar el intervalo, el periodo o la escala log.
  - Las imágenes se copian a `%USERPROFILE%\.chartview\images`.
- **Alertas** (campana a la derecha o Ctrl+Alt+A):
  - Condiciones: el precio cruza un nivel o queda por encima/debajo de él; el cambio del día sube o cae más de X %; el RSI cruza un umbral; el precio cruza una SMA/EMA en el intervalo que elijas.
  - Funcionan con acciones, índices, cripto y series macro.
  - Avisan con una notificación de escritorio, un sonido y parpadeo en la barra de tareas. Al hacer clic en la notificación se abre la gráfica.
  - Se revisan cada 30 s a 15 min. "Una vez" desactiva la alerta al dispararse; "Cada vez" la vuelve a armar cuando la condición deja de cumplirse.
  - Las de cruce solo avisan cuando el cruce ocurre. Las de nivel avisan también si ya se cumplen al crearlas.
  - Las alertas de precio del símbolo abierto se ven como líneas naranjas 🔔. Con clic derecho sobre una línea horizontal dibujada eliges "Crear alerta en este precio".
  - Opcional: al cerrar la ventana, ChartView sigue vigilando desde la bandeja del sistema. Se cierra del todo con clic derecho en su icono → Salir.
  - Las alertas solo se revisan mientras ChartView está abierto (o en la bandeja).
- Actualización automática, lista de seguimiento con precios y captura PNG (Ctrl+S).
- Todos los atajos de teclado están en Ayuda → Atajos de teclado (F1).

La configuración se guarda en `%USERPROFILE%\.chartview\config.json`.

## Indicadores

- **Medias móviles:** SMA, EMA, WMA, HMA, DEMA, TEMA, VWMA, KAMA, ALMA, LSMA, McGinley, cinta de EMAs.
- **Bandas y canales:** Bollinger, Keltner, Donchian, Envolventes, Ichimoku, Pivotes.
- **Tendencia:** Consenso técnico (histograma de -100 a +100 con el puntaje de los 20 indicadores en cada vela, coloreado según el veredicto con histéresis, gris si es neutral; triángulos naranja (▼) arriba cuando una subida pierde fuerza y azules (▲) abajo cuando hay posible giro al alza), Consenso técnico: avisos de giro (los mismos triángulos, dibujados sobre las velas), Parabolic SAR, Supertrend, Chandelier Exit, ZigZag, Fractales, ADX/DMI, Aroon, Oscilador Aroon, Vortex.
- **Osciladores:** RSI, MACD, Estocástico, StochRSI, CCI, Williams %R, ROC, Momentum, TRIX, Awesome, Ultimate, PPO, TSI, Elder Ray, DPO, Coppock, Fisher, KST, CMO, RVGI, BOP, Squeeze Momentum, Schaff Trend Cycle, Connors RSI.
- **Volumen:** Volumen, VWAP, Perfil de volumen (rango visible), OBV, MFI, CMF, A/D, Chaikin Oscillator, Force Index, EOM, PVT, Klinger.
- **Fibonacci y Gann:** Retroceso de Fibonacci automático (con extensiones), Zonas de tiempo de Fibonacci, Bandas de Fibonacci, Abanico de Gann, Cuadrado de 9 de Gann, Gann HiLo Activator. Se calculan sobre el máximo y el mínimo de las últimas N velas (parámetro «Velas a analizar»). El Retroceso de Fibonacci también puede medir solo el movimiento más reciente: en su configuración elige Tramo → «Último swing» y ajusta «Desviación %», la reversa mínima para que cuente un giro.
- **Volatilidad:** ATR, NATR, Desviación estándar, Volatilidad histórica, %B, Ancho de Bollinger, Choppiness, Mass Index, Ulcer Index.

### Perfil de volumen

- **Rango visible (VPVR):** se agrega como indicador (Volumen → Perfil de volumen). Dibuja barras horizontales con el volumen negociado en cada nivel de precio de las velas que se ven, y se recalcula al mover o acercar la gráfica. Parámetros: filas, % del área de valor, ancho y lado (derecha o izquierda).
- **Rango fijo:** es una herramienta de dibujo (grupo Trading) y mide solo el tramo que marques.
- En ambos, cada barra se divide en volumen de velas alcistas y bajistas. Las barras fuertes son el área de valor y la línea punteada amarilla es el POC, el nivel con más volumen.
- El volumen de cada vela se reparte parejo entre su mínimo y su máximo: es una aproximación, porque Yahoo y Binance no dan el volumen por precio. Con velas más chicas (menor intervalo) el perfil es más fino.
- Las series sin volumen (índices, tasas, macro) cuentan cada vela como 1: el perfil muestra cuánto tiempo pasó el precio en cada nivel.

Para agregar uno nuevo, decora una función en `src/indicators.py` con `@indicator(...)`. Aparece solo en los menús.

## Notas

- Yahoo limita la historia intradía: 1 min ≈ 7 días, 2–30 min ≈ 60 días, 1 hora ≈ 2 años. La app ajusta el periodo automáticamente.
- Los datos de la BMV en Yahoo pueden tener un retraso de unos 15–20 minutos.
- La cripto se descarga de Binance, sin registro; el encabezado de la gráfica indica la fuente. Los símbolos `-USD` usan el par en USDT, así que el precio y el volumen no coinciden exactamente con los de Yahoo. Se usa Yahoo en el intervalo de 2 minutos, en los periodos anteriores a que Binance listara el par (BTC: 2017), en «Máximo» y en las monedas que Binance no tiene o retiró; también si Binance no responde.
