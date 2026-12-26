# Convierte reports/tablero.json (Celda 16) y los mapas oficiales de Neuquén en los dos archivos que lee la página.
# uso: python preparar_datos.py tablero.json concesiones.json ventanas_de_fluido.json carpeta_salida
import json, re, sys, math
J, CON, FLU, SAL = json.load(open(sys.argv[1], encoding='utf-8')), json.load(open(sys.argv[2], encoding='utf-8')), json.load(open(sys.argv[3], encoding='utf-8')), sys.argv[4]
OP = [('YPF', 'YPF'), ('VISTA', 'Vista'), ('SHELL', 'Shell'), ('PAN AMERICAN', 'Pan American Energy'), ('PAMPA', 'Pampa Energía'), ('CHEVRON', 'Chevron'), ('PLUSPETROL', 'Pluspetrol'), ('KILWER', 'Kilwer'),
      ('EXXON', 'ExxonMobil'), ('TECPETROL', 'Tecpetrol'), ('O&G', 'O&G Developments'), ('TREBOL', 'Petrolera El Trébol'), ('WINTERSHALL', 'Wintershall'), ('TOTAL', 'Total Austral'), ('PHOENIX', 'Phoenix'), ('GEOPARK', 'GeoPark'), ('AMERICAS', 'Americas Petrogas'), ('CAPEX', 'Capex')]
oper = lambda s: next((n for k, n in OP if k in s.upper()), s)
def nombre(s):
    s = ' '.join(w if w in ('LLL', 'NC', 'I', 'II', 'RIGI') else (w.lower() if w in ('DE', 'DEL', 'LA', 'EL', 'LOS', 'LAS') and i else w.capitalize()) for i, w in enumerate(s.replace('-', ' - ').split()))
    for a, b in (('Rincon', 'Rincón'), ('Bajada del Añelo', 'Bajada de Añelo'), (' - LLL', ' (LLL)'), (' - RIGI', ' (RIGI)'), ('Coiron', 'Coirón'), ('Medano', 'Médano')): s = s.replace(a, b)
    return s
W = J['pozos']
for w in W: w['o'], w['a'] = oper(w['o']), nombre(w['a'])
caja = [min(w['x'] for w in W) - .25, min(w['y'] for w in W) - .15, max(w['x'] for w in W) + .25, max(w['y'] for w in W) + .15]
def simple(p, tol):                                      # Douglas-Peucker
    if len(p) < 3: return p
    pila, ok = [(0, len(p) - 1)], {0, len(p) - 1}
    while pila:
        a, b = pila.pop(); (x0, y0), (x1, y1) = p[a], p[b]; L = math.hypot(x1 - x0, y1 - y0) or 1e-12; m, k = 0, None
        for i in range(a + 1, b):
            d = abs((x1 - x0) * (y0 - p[i][1]) - (x0 - p[i][0]) * (y1 - y0)) / L if (x0, y0) != (x1, y1) else math.hypot(p[i][0] - x0, p[i][1] - y0)
            if d > m: m, k = d, i
        if m > tol: ok.add(k); pila += [(a, k), (k, b)]
    return [p[i] for i in sorted(ok)]
def aros(f, tol, minimo):
    g = f['geometry']; out = []
    for pol in (g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]):
        r = [(c[0], c[1]) for c in pol[0]]; xs, ys = [c[0] for c in r], [c[1] for c in r]
        if max(xs) < caja[0] or min(xs) > caja[2] or max(ys) < caja[1] or min(ys) > caja[3] or (max(xs) - min(xs)) < minimo: continue
        s = simple(r, tol)
        if len(s) > 3: out.append([[round(x, 4), round(y, 4)] for x, y in s])
    return out
V = [{'n': f['properties']['Nombre'], 'p': aros(f, .002, .02)} for f in FLU['features']]
C = [{'n': nombre(f['properties']['NOMBRE'].strip()), 'o': oper(f['properties']['OPERADOR'] or ''), 'p': aros(f, .0015, .005)} for f in CON['features']]
C = [c for c in C if c['p']]
def lineas(a): return '[\n' + ',\n'.join(json.dumps(x, ensure_ascii=False, separators=(',', ':')) for x in a) + '\n]\n'
open(f'{SAL}/pozos.json', 'w', encoding='utf-8', newline='\n').write(lineas(W))
open(f'{SAL}/mapa.json', 'w', encoding='utf-8', newline='\n').write(lineas([{'tipo': 'ventana', **v} for v in V] + [{'tipo': 'concesion', **c} for c in C]))
open(f'{SAL}/examen.json', 'w', encoding='utf-8', newline='\n').write(lineas([{**e, 'a': nombre(e['a'])} for e in J['examen']]))
print(len(W), 'pozos |', len(C), 'concesiones |', [(v['n'], sum(map(len, v['p']))) for v in V]); print(sorted({w['a'] for w in W})); print(sorted({w['o'] for w in W}))
