"""Genera el panel de Power BI de Telecom X como código.

Escribe las 3 páginas del informe en formato PBIR (TelecomX_Churn.Report/definition/pages)
y reescribe las medidas DAX del modelo (_Medidas.tmdl), conservando los lineageTag que
Power BI asigna a las medidas existentes.

Uso (con Power BI Desktop CERRADO, o al guardar sobrescribirá estos cambios):

    python powerbi/scripts/generar_informe.py

Después: abrir TelecomX_Churn.pbip, Home > Refresh.

Atención: las páginas se regeneran desde cero. Cualquier cambio de diseño hecho a mano
en Power BI Desktop se pierde al volver a ejecutar el script; el diseño vive aquí.

Notas de implementación (comportamiento de Power BI que condiciona el diseño):
- El formato condicional de color no se aplica en gráficos con más de una serie. Por eso
  la tasa se parte en dos medidas (sobre / bajo la tasa base) con colores de serie fijos.
- Las etiquetas por serie no caben en columnas pequeñas: se usan etiquetas de total.
- El botón "Filter (n)" de las matrices no tiene opción para apagarse: se tapa con un
  cuadro blanco (tapa_filtro_*).
"""
import json, os, re, shutil, sys

# carpeta powerbi/ (la del .pbip); se puede pasar otra como argumento
ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REP = os.path.join(ROOT, 'TelecomX_Churn.Report', 'definition')
SM = os.path.join(ROOT, 'TelecomX_Churn.SemanticModel', 'definition', 'tables', '_Medidas.tmdl')

VC_SCHEMA = 'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.15.0/schema.json'
PAGE_SCHEMA = 'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json'
PAGES_SCHEMA = 'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.1.0/schema.json'

AZUL, ROJO, GRIS, TEXTO, NAVY = '#2F6DB5', '#C8423B', '#7A8794', '#1F2A36', '#1F3A5F'
SUAVE = '#C9D6E5'
BASE_TXT = '26,5%'

# =============================================================== medidas
MEDIDAS = [
 # nombre, expresión, formato, carpeta
 ('Clientes', 'COUNTROWS ( Clientes )', '#,0', 'Base'),
 ('Clientes perdidos', 'CALCULATE ( [Clientes], Clientes[churn] = "Yes" )', '#,0', 'Base'),
 ('Clientes con internet', 'CALCULATE ( [Clientes], Clientes[Con internet] = "Sí" )', '#,0', 'Base'),
 # +0: un segmento sin bajas muestra 0,0% en lugar de quedar vacío
 ('Tasa de evasión', 'DIVIDE ( [Clientes perdidos] + 0, [Clientes] )', '0.0%', 'Tasas'),
 ('Tasa base', 'CALCULATE ( [Tasa de evasión], ALL ( Clientes ) )', '0.0%', 'Tasas'),
 ('Diferencia vs base (pp)', '( [Tasa de evasión] - [Tasa base] ) * 100', '+0.0;-0.0;0.0', 'Tasas'),
 ('Tasa de evasión (con internet)', 'CALCULATE ( [Tasa de evasión], Clientes[Con internet] = "Sí" )', '0.0%', 'Tasas'),
 ('Ingreso mensual perdido', 'CALCULATE ( SUM ( Clientes[monthly_charges] ), Clientes[churn] = "Yes" )', '#,0', 'Ingresos'),
 ('% ingreso mensual perdido', 'DIVIDE ( [Ingreso mensual perdido], SUM ( Clientes[monthly_charges] ) )', '0.0%', 'Ingresos'),
 ('Etiqueta n', '"n=" & FORMAT ( [Clientes], "#,0", "es-ES" )', None, 'Etiquetas'),
 # Gráficos: la tasa partida en dos series para colorear sin formato condicional
 ('Tasa sobre base', 'VAR t = [Tasa de evasión]\nRETURN IF ( t > [Tasa base], t )', '0.0%', 'Gráficos'),
 ('Tasa bajo base', 'VAR t = [Tasa de evasión]\nRETURN IF ( t <= [Tasa base], t )', '0.0%', 'Gráficos'),
 ('Tasa sobre base (con internet)', 'VAR t = [Tasa de evasión (con internet)]\nRETURN IF ( t > [Tasa base], t )', '0.0%', 'Gráficos'),
 ('Tasa bajo base (con internet)', 'VAR t = [Tasa de evasión (con internet)]\nRETURN IF ( t <= [Tasa base], t )', '0.0%', 'Gráficos'),
 ('Tasa del factor', '''SWITCH (
    SELECTEDVALUE ( Factores[Orden] ),
    1, CALCULATE ( [Tasa de evasión], Clientes[Con internet] = "Sí", Clientes[service_count] = 0 ),
    2, CALCULATE ( [Tasa de evasión], Clientes[tenure_grupo] = "0-11" ),
    3, CALCULATE ( [Tasa de evasión], Clientes[payment_method] = "Electronic check" ),
    4, CALCULATE ( [Tasa de evasión], Clientes[contract] = "Month-to-month" ),
    5, CALCULATE ( [Tasa de evasión], Clientes[internet_service] = "Fiber optic" )
)''', '0.0%', 'Gráficos'),
 ('Clientes del factor', '''SWITCH (
    SELECTEDVALUE ( Factores[Orden] ),
    1, CALCULATE ( [Clientes], Clientes[Con internet] = "Sí", Clientes[service_count] = 0 ),
    2, CALCULATE ( [Clientes], Clientes[tenure_grupo] = "0-11" ),
    3, CALCULATE ( [Clientes], Clientes[payment_method] = "Electronic check" ),
    4, CALCULATE ( [Clientes], Clientes[contract] = "Month-to-month" ),
    5, CALCULATE ( [Clientes], Clientes[internet_service] = "Fiber optic" )
)''', '#,0', 'Gráficos'),
 ('Tasa del factor (sobre base)', 'VAR t = [Tasa del factor]\nRETURN IF ( t > [Tasa base], t )', '0.0%', 'Gráficos'),
 ('Tasa del factor (bajo base)', 'VAR t = [Tasa del factor]\nRETURN IF ( t <= [Tasa base], t )', '0.0%', 'Gráficos'),
 ('% de la fila', 'DIVIDE ( [Clientes], CALCULATE ( [Clientes], ALLSELECTED ( Clientes[Método de pago] ) ) )', '0.0%', 'Solapamiento'),
 # Colores de fondo de las matrices (formato condicional por valor de campo)
 ('Color calor', '''VAR t = [Tasa de evasión]
RETURN
    SWITCH (
        TRUE (),
        ISBLANK ( t ), BLANK (),
        t >= 0.45, "#D9534F",
        t >= 0.30, "#EE9A95",
        t > [Tasa base], "#F8D3D0",
        t >= 0.10, "#E3ECF7",
        "#C3D6EE"
    )''', None, 'Formato'),
 ('Color texto calor', 'IF ( [Tasa de evasión] >= 0.45, "#FFFFFF", "#1F2A36" )', None, 'Formato'),
 ('Color solapamiento', '''VAR p = [% de la fila]
RETURN
    SWITCH (
        TRUE (),
        ISBLANK ( p ), BLANK (),
        p >= 0.40, "#2F6DB5",
        p >= 0.30, "#7FA3D1",
        p >= 0.20, "#C3D6EE",
        "#EEF3F9"
    )''', None, 'Formato'),
 ('Color texto solapamiento', 'IF ( [% de la fila] >= 0.40, "#FFFFFF", "#1F2A36" )', None, 'Formato'),
]

def q(n):
    return n if re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', n) else "'" + n.replace("'", "''") + "'"

def escribir_medidas():
    old = open(SM, encoding='utf-8').read()
    tags = {}
    for m in re.finditer(r"^\tmeasure (.+?) =.*?^\t\tlineageTag: (\S+)", old, re.M | re.S):
        tags[m.group(1).strip("'").replace("''", "'")] = m.group(2)
    head = old[:old.index('\n\tmeasure')] if '\n\tmeasure' in old else old[:old.index('\n\tcolumn')]
    tail = old[old.index('\tcolumn Column1'):]
    out = [head.rstrip('\n'), '']
    for n, e, fmt, folder in MEDIDAS:
        lines = e.split('\n')
        if len(lines) == 1:
            out.append(f'\tmeasure {q(n)} = {e}')
        else:
            out.append(f'\tmeasure {q(n)} =')
            out += ['\t\t\t' + l for l in lines]
        if fmt:
            out.append(f'\t\tformatString: {fmt}')
        out.append(f'\t\tdisplayFolder: {folder}')
        if n in tags:
            out.append(f'\t\tlineageTag: {tags[n]}')
        out.append('')
    with open(SM, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(out) + '\n' + tail)

# =============================================================== helpers
def lit(v):
    if isinstance(v, bool):
        s = 'true' if v else 'false'
    elif isinstance(v, int):
        s = f'{v}L'
    elif isinstance(v, float):
        s = f'{v}D'
    else:
        s = "'" + str(v).replace("'", "''") + "'"
    return {'expr': {'Literal': {'Value': s}}}

def color(c):
    return {'solid': {'color': lit(c)}}

def color_medida(m):
    return {'solid': {'color': {'expr': mea(m)}}}

def col(t, c):
    return {'Column': {'Expression': {'SourceRef': {'Entity': t}}, 'Property': c}}

def mea(m, t='_Medidas'):
    return {'Measure': {'Expression': {'SourceRef': {'Entity': t}}, 'Property': m}}

def qref(field):
    k = 'Column' if 'Column' in field else 'Measure'
    return f"{field[k]['Expression']['SourceRef']['Entity']}.{field[k]['Property']}"

def proj(field, display=None):
    k = 'Column' if 'Column' in field else 'Measure'
    r = {'field': field, 'queryRef': qref(field), 'nativeQueryRef': field[k]['Property']}
    if display:
        r['displayName'] = display
    return r

def P(**kw):
    """Un bloque de propiedades sin selector. Acepta literales o dicts ya armados."""
    return {'properties': {k: (v if isinstance(v, dict) else lit(v)) for k, v in kw.items()}}

def container(title=None, subtitle=None, bg='#FFFFFF', accent=None):
    o = {'background': [P(show=True, color=color(bg), transparency=0.0)],
         'border': [P(show=False)],
         'dropShadow': [P(show=False)],
         'visualHeader': [P(show=False, showFilterRestatementButton=False)],
         'padding': [P(top=14.0, bottom=14.0, left=18.0, right=18.0)]}
    if accent:  # borde de color que funciona como acento
        o['border'] = [P(show=True, color=color(accent), radius=6.0, width=1.0)]
    else:
        o['border'] = [P(show=True, color=color('#E4E8EE'), radius=6.0, width=1.0)]
    if title:
        o['title'] = [P(show=True, text=title, fontSize=14.0, bold=True, fontColor=color(TEXTO))]
    else:
        o['title'] = [P(show=False)]
    if subtitle:
        o['subTitle'] = [P(show=True, text=subtitle, fontSize=10.0, fontColor=color(GRIS))]
    return o

def visual(name, x, y, w, h, vtype, query=None, objects=None, vco=None, sort=None, z=0):
    v = {'visualType': vtype}
    if query:
        v['query'] = {'queryState': {role: {'projections': ps} for role, ps in query.items()}}
        if sort:
            v['query']['sortDefinition'] = {'sort': [{'field': f, 'direction': d} for f, d in sort],
                                            'isDefaultSort': False}
    if objects:
        v['objects'] = objects
    if vco:
        v['visualContainerObjects'] = vco
    v['drillFilterOtherVisuals'] = True
    return {'$schema': VC_SCHEMA, 'name': name,
            'position': {'x': x, 'y': y, 'z': z, 'width': w, 'height': h, 'tabOrder': z},
            'visual': v}

def run(text, size=11, bold=False, color_=TEXTO):
    st = {'fontSize': f'{size}pt', 'color': color_}
    if bold:
        st['fontWeight'] = 'bold'
    return {'value': text, 'textStyle': st}

def textbox(name, x, y, w, h, paragraphs, z=0, bg=None, border=False, pad=16.0):
    vco = {'background': [P(show=bg is not None)], 'border': [P(show=False)],
           'title': [P(show=False)], 'dropShadow': [P(show=False)], 'visualHeader': [P(show=False)],
           'padding': [P(top=pad, bottom=pad, left=pad + 8, right=pad + 8)]}
    if bg:
        vco['background'] = [P(show=True, color=color(bg), transparency=0.0)]
    if border:
        vco['border'] = [P(show=True, color=color('#E4E8EE'), radius=6.0, width=1.0)]
    return visual(name, x, y, w, h, 'textbox',
                  objects={'general': [{'properties': {'paragraphs': paragraphs}}]}, vco=vco, z=z)

def header(title, sub, extra_w=0):
    """Banda azul oscuro a todo el ancho de la página."""
    return textbox('banda', 0, 0, 1920, 120, [
        {'textRuns': [run(title, 26, True, '#FFFFFF')]},
        {'textRuns': [run(sub, 12, False, SUAVE)]}], z=0, bg=NAVY, pad=18.0)

def footer(y=1036, linea=True):
    t = ('Fuente: dataset Telecom X, 7.043 clientes con evasión registrada. Análisis exploratorio: '
         'las cifras describen asociaciones, no causas.')
    if linea:
        t += ' Línea gris punteada = tasa base de toda la cartera (' + BASE_TXT + ').'
    return textbox('pie', 40, y, 1840, 40, [{'textRuns': [run(t, 9, False, GRIS)]}], z=99, pad=6.0)

def card(name, x, y, w, h, measure, label, value_color, z=0):
    obj = {'labels': [P(fontSize=34.0, labelDisplayUnits=1.0, color=color(value_color),
                        fontFamily="'Segoe UI Semibold', wf_segoe-ui_semibold, helvetica, arial, sans-serif")],
           'categoryLabels': [P(show=True, fontSize=12.0, color=color(GRIS))]}
    return visual(name, x, y, w, h, 'card', query={'Values': [proj(mea(measure), label)]},
                  objects=obj, vco=container(accent=value_color if value_color == ROJO else None), z=z)

def barras(name, x, y, w, h, category, title, subtitle=None, sort=None, internet=False,
           single=None, tooltip=None, z=0):
    """Columnas apiladas (sobre/bajo la base) + línea de tasa base. Sin formato condicional."""
    base = mea('Tasa base')
    if single:
        series = [(mea(single + ' (sobre base)'), 'Por encima de la tasa base', ROJO),
                  (mea(single + ' (bajo base)'), 'Por debajo de la tasa base', AZUL)]
    else:
        suf = ' (con internet)' if internet else ''
        series = [(mea('Tasa sobre base' + suf), 'Por encima de la tasa base', ROJO),
                  (mea('Tasa bajo base' + suf), 'Por debajo de la tasa base', AZUL)]
    q_ = {'Category': [proj(category)],
          'Y': [proj(f, d) for f, d, _ in series],
          'Y2': [proj(base, 'Tasa base de la cartera (' + BASE_TXT + ')')]}
    if tooltip:
        q_['Tooltips'] = [proj(tooltip, 'Clientes')]
    # la tasa completa en el tooltip (y permite ordenar por ella)
    tasa = mea(single if single else ('Tasa de evasión (con internet)' if internet else 'Tasa de evasión'))
    if True:
        q_.setdefault('Tooltips', []).append(proj(tasa, 'Tasa de evasión'))
    obj = {
        'dataPoint': [{'properties': {'fill': color(c)}, 'selector': {'metadata': qref(f)}} for f, _, c in series]
                     + [{'properties': {'fill': color('#5B6B7A')}, 'selector': {'metadata': qref(base)}}],
        'labels': [P(show=False)],
        'totals': [P(show=True, fontSize=12.0, color=color(TEXTO), labelDisplayUnits=1.0, labelPrecision=1,
                     fontFamily="'Segoe UI Semibold', wf_segoe-ui_semibold, helvetica, arial, sans-serif")],
        'lineStyles': [P(lineStyle='dashed', strokeWidth=2, showMarker=False)],
        'legend': [P(show=True, position='TopRight', fontSize=10.0, labelColor=color(GRIS))],
        'valueAxis': [P(show=False, start=0.0, end=0.62, secShow=False, secStart=0.0, secEnd=0.62,
                        gridlineShow=False)],
        'categoryAxis': [P(show=True, fontSize=11.0, axisType='Categorical', showAxisTitle=False,
                           labelColor=color(TEXTO), innerPadding=35.0)],
    }
    return visual(name, x, y, w, h, 'lineStackedColumnComboChart', query=q_, objects=obj,
                  vco=container(title, subtitle), sort=sort, z=z)

def slicer(name, x, y, w, h, field, z=0):
    obj = {'data': [P(mode='Dropdown')],
           'header': [P(show=True, fontSize=11.0, fontColor=color(TEXTO))],
           'items': [P(fontSize=11.0)]}
    return visual(name, x, y, w, h, 'slicer', query={'Values': [proj(field)]}, objects=obj,
                  vco=container(), z=z)

def matrix(name, x, y, w, h, rows, cols, value, title, subtitle, bg_measure, fg_measure, z=0):
    q_ = {'Rows': [proj(rows)], 'Columns': [proj(cols)], 'Values': [proj(value)]}
    sel = {'data': [{'dataViewWildcard': {'matchingOption': 1}}], 'metadata': qref(value)}
    obj = {'values': [P(fontSize=17.0, fontColor=color(TEXTO)),
                      {'properties': {'backColor': color_medida(bg_measure),
                                      'fontColor': color_medida(fg_measure)}, 'selector': sel}],
           'columnHeaders': [P(fontSize=13.0, bold=True, fontColor=color(TEXTO), alignment='Center',
                               wordWrap=True, columnAdjustment='growToFit')],
           'rowHeaders': [P(fontSize=14.0, bold=True, fontColor=color(TEXTO))],
           'subTotals': [P(rowSubtotals=False, columnSubtotals=False)],
           'grid': [P(rowPadding=18.0, gridVertical=True, gridVerticalColor=color('#FFFFFF'),
                      gridVerticalWeight=4, gridHorizontal=True, gridHorizontalColor=color('#FFFFFF'),
                      gridHorizontalWeight=4, outlineColor=color('#FFFFFF'))],
           'columnFormatting': [{'properties': {'alignment': lit('Center')}, 'selector': {'metadata': qref(value)}}],
           'layout': [P(stepped=False)]}
    return visual(name, x, y, w, h, 'pivotTable', query=q_, objects=obj,
                  vco=container(title, subtitle), z=z)

def dump(p, o):
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(o, f, ensure_ascii=False, indent=2)

def page(name, display, visuals):
    d = os.path.join(REP, 'pages', name)
    os.makedirs(os.path.join(d, 'visuals'), exist_ok=True)
    dump(os.path.join(d, 'page.json'), {'$schema': PAGE_SCHEMA, 'name': name, 'displayName': display,
                                        'displayOption': 'FitToPage', 'height': 1080, 'width': 1920})
    for v in visuals:
        vd = os.path.join(d, 'visuals', v['name'])
        os.makedirs(vd, exist_ok=True)
        dump(os.path.join(vd, 'visual.json'), v)

# =============================================================== páginas
C = 'Clientes'
pages_out = []

# 1. Resumen ------------------------------------------------------------------
W, G = 352, 20
v1 = [header('Telecom X perdió a uno de cada cuatro clientes',
             '1.869 de 7.043 clientes abandonaron (26,5%). Como pagaban más que el promedio, '
             'se llevaron el 30,5% de la facturación mensual.')]
cards = [('Clientes', 'Clientes analizados', NAVY),
         ('Clientes perdidos', 'Clientes que abandonaron', ROJO),
         ('Tasa de evasión', 'Tasa de evasión', ROJO),
         ('Ingreso mensual perdido', 'Facturación mensual perdida', ROJO),
         ('% ingreso mensual perdido', '% de la facturación mensual', ROJO)]
for i, (m, lab, c) in enumerate(cards):
    v1.append(card(f'kpi_{i+1}', 40 + i * (W + G), 144, W, 150, m, lab, c, z=i + 1))
v1.append(barras('factores', 40, 314, 1840, 706, col('Factores', 'Factor'),
                 'Los cinco segmentos con más evasión',
                 'Porcentaje de cada segmento que abandonó. Todos duplican o casi duplican al resto de la cartera.',
                 sort=[(col('Factores', 'Orden'), 'Ascending')], single='Tasa del factor',
                 tooltip=mea('Clientes del factor'), z=10))
v1.append(footer())
pages_out.append(('resumen', 'Resumen', v1))

# 2. Factores -----------------------------------------------------------------
v2 = [header('Qué se asocia al abandono',
             'Rojo: segmentos por encima de la tasa base. Azul: por debajo. Los filtros cambian las barras; '
             'la línea de referencia es siempre la cartera completa.')]
for i, fld in enumerate(['Género', 'Mayor de 65', 'Tiene pareja']):
    v2.append(slicer(f'filtro_{i+1}', 40 + i * 320, 140, 300, 76, col(C, fld), z=i + 1))
cw = (1840 - 2 * G) // 3
v2.append(barras('contrato', 40, 232, cw, 384, col(C, 'Contrato'), 'Tipo de contrato',
                 'Mes a mes 42,7% frente a dos años 2,8%',
                 sort=[(col(C, 'Contrato'), 'Ascending')], tooltip=mea('Clientes'), z=10))
v2.append(barras('antiguedad', 40 + cw + G, 232, cw, 384, col(C, 'Antigüedad'), 'Antigüedad del cliente',
                 'La evasión cae de forma sostenida con los meses',
                 sort=[(col(C, 'Antigüedad'), 'Ascending')], tooltip=mea('Clientes'), z=11))
v2.append(barras('servicios', 40 + 2 * (cw + G), 232, cw, 384, col(C, 'service_count'),
                 'Servicios adicionales contratados',
                 'Solo clientes con internet (n=5.517): sin internet no se pueden contratar',
                 sort=[(col(C, 'service_count'), 'Ascending')], internet=True,
                 tooltip=mea('Clientes con internet'), z=12))
v2.append(barras('pago', 40, 636, 1100, 384, col(C, 'Método de pago'), 'Método de pago',
                 'El cheque electrónico destaca; el cheque por correo, también manual, no',
                 sort=[(mea('Tasa de evasión'), 'Descending')], tooltip=mea('Clientes'), z=13))
v2.append(barras('internet', 1160, 636, 720, 384, col(C, 'Internet'), 'Servicio de internet (hallazgo abierto)',
                 'La fibra óptica evade más; el dataset no permite explicar por qué',
                 sort=[(mea('Tasa de evasión'), 'Descending')], tooltip=mea('Clientes'), z=14))
v2.append(footer())
pages_out.append(('factores', 'Factores de evasión', v2))

# 3. Dónde intervenir ---------------------------------------------------------
v3 = [header('Dónde intervenir',
             'El riesgo se concentra en clientes nuevos con contrato mes a mes. Contrato y método de pago '
             'se solapan, por lo que sus efectos no se pueden separar.')]
v3.append(matrix('calor', 40, 140, 1100, 430, col(C, 'Contrato'), col(C, 'Antigüedad'), mea('Tasa de evasión'),
                 'Tasa de evasión por contrato y antigüedad',
                 'Mes a mes en el primer año: 51,9% de evasión sobre 1.908 clientes. Rojo = sobre la tasa base.',
                 'Color calor', 'Color texto calor', z=1))
v3.append(matrix('solapamiento', 40, 590, 1100, 430, col(C, 'Contrato'), col(C, 'Método de pago'),
                 mea('% de la fila'), 'Cómo paga cada tipo de contrato (% de cada fila)',
                 'El 47,7% de los clientes mes a mes paga con cheque electrónico, frente al 9,9% de los de dos años',
                 'Color solapamiento', 'Color texto solapamiento', z=2))
# Tapas blancas sobre el botón "Filter (n)" de las matrices: Power BI no ofrece opción para apagarlo
for i, y in enumerate((152, 600)):
    v3.append(textbox(f'tapa_filtro_{i+1}', 1000, y, 132, 50, [{'textRuns': [run(' ', 8)]}],
                      z=50 + i, bg='#FFFFFF', pad=0.0))
v3.append(textbox('rec_titulo', 1160, 140, 720, 70,
                  [{'textRuns': [run('Recomendaciones', 18, True, NAVY)]}], z=3, pad=10.0))
rec = [
    ('Intervenir en los primeros meses', '2.069 clientes en su primer año, con 48,3% de evasión: el mayor alcance.'),
    ('Impulsar servicios adicionales', 'Los 693 clientes con internet y ningún adicional evaden un 52,2%.'),
    ('Migrar contratos mes a mes', 'Incentivo de permanencia para quienes ya superaron los 12 meses.'),
    ('Revisar el cheque electrónico', 'Comparar el perfil de sus 2.365 clientes antes de actuar.'),
    ('Investigar la fibra óptica', 'Sin datos de incidencias técnicas no hay diagnóstico posible.'),
]
rh, rg, ry = 150, 12, 218
for i, (t, b) in enumerate(rec):
    v3.append(textbox(f'rec_{i+1}', 1160, ry + i * (rh + rg), 720, rh, [
        {'textRuns': [run(f'{i+1}   ', 22, True, ROJO), run(t, 15, True, TEXTO)]},
        {'textRuns': [run(b, 12, False, '#3E4C5A')]}], z=4 + i, bg='#FFFFFF', border=True))
v3.append(footer(linea=False))
pages_out.append(('intervenir', 'Dónde intervenir', v3))

# =============================================================== escribir
pages_dir = os.path.join(REP, 'pages')
for d in os.listdir(pages_dir):
    p = os.path.join(pages_dir, d)
    if os.path.isdir(p):
        shutil.rmtree(p)
for name, display, vs in pages_out:
    page(name, display, vs)
dump(os.path.join(pages_dir, 'pages.json'), {'$schema': PAGES_SCHEMA,
                                             'pageOrder': [p[0] for p in pages_out],
                                             'activePageName': 'resumen'})
escribir_medidas()
print('páginas:', [p[0] for p in pages_out], '| visuales:', sum(len(p[2]) for p in pages_out),
      '| medidas:', len(MEDIDAS))
