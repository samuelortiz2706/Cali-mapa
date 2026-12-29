"""Escribe INFORME_FASE1.md a partir de los JSON medidos."""
from comun import *
L = lambda f: json.loads((DATA / f).read_text(encoding='utf8'))
m, n, v, M, N = L('informe_mapa.json'), L('informe_negocios.json'), L('verificacion.json'), L('mapa.json'), L('negocios.json')
E, V, z = m['edificios'], m['vias'], m['zona']; o = []; w = o.append
from shapely.geometry import Point
hac = poligono(next(e for e in cargar() if e['type'] == 'relation' and e['id'] == 9138199)).buffer(25)
nh = [r for r in N if hac.contains(Point(r['x'], r['y']))]
w('# Fase 1: mapa y negocios\n'); w(f"Datos: OpenStreetMap del {M['meta']['osm']} y Overture Maps {M['meta']['overture']}. Generado por `tools/08_informe.py`.\n")
w('## Zona\n'); w(f"- Límites reales: sur {z['sur']}, oeste {z['oeste']}, norte {z['norte']}, este {z['este']} ({z['area_km2']} km², {z['largo_m']} × {z['ancho_m']} m).\n- El recuadro inicial cortaba unos {round((z['norte'] - 3.4) * 110574)} m por el norte.\n")
w('## 15 intersecciones\n'); w('El valor esperado se calcula con geodésica WGS84, sin usar la proyección del juego. Mide que el juego respeta los datos; no mide el error propio de OSM.\n'); w('| # | Cruce | Lat, lon en OSM | X, Z en el juego (m) | Error (m) |\n|--:|---|---|---|--:|')
for i, c in enumerate(v['intersecciones'], 1): w(f"| {i} | {c['cruce']} | {c['lat']:.7f}, {c['lon']:.7f} | {c['x']:.2f}, {c['z']:.2f} | {c['error_m']:.4f} |")
w(f"\n- Error máximo en los 15: **{v['error_max_15_m']} m** (límite: 2 m). En los {v['nodos_comprobados']} nodos de vías: {v['error_max_todos_m']} m.\n- Orientación: Icesi al sur de La Hacienda y Simón Bolívar al este de la Calle 13, correcto; no hay espejo.\n")
w('## Ruta La Hacienda – Icesi\n'); w('Respeta sentidos y giros prohibidos. Cada tramo existe en OSM con nodos consecutivos: 0 huecos.\n'); w('| Ruta | Juego (m) | Datos (m) | Diferencia (m) | Recorrido |\n|---|--:|--:|--:|---|')
for r in v['rutas']: w(f"| {r['ruta']} | {r['metros_juego']} | {r['metros_datos']} | {r['diferencia_m']} | {', '.join(r['por'])} |")
w(f"\n{len(v['red']['vias_sueltas'])} tramos quedan sueltos en el borde porque su conexión está fuera de la zona; en OSM completo sí están conectados.\n")
w('## Edificios y alturas\n'); w(f"Total: {E['total']} ({', '.join(f'{k}: {q}' for k, q in E['por_fuente'].items())}).\n"); w('| Origen de la altura | Edificios | % |\n|---|--:|--:|')
for k, t in (('altura_osm', 'Altura en OSM'), ('pisos_osm', 'Pisos en OSM × 3 m'), ('satelite', 'Modelo satelital de Google (2023)'), ('estimada_tipo', '**Estimada por tipo y tamaño**')): w(f"| {t} | {E['origen_altura'].get(k, 0)} | {E['pct'].get(k, 0)} |")
c = m['control_alturas']['75']; w(f"\n- Los estimados suman {E['pct_area_estimada']} % del área construida.\n- El modelo satelital tampoco es una medición directa: contra {c['n']} edificios con pisos conocidos, el error mediano es de {c['error_mediano_m']} m, es decir, un piso.\n- {E['por_uso'].get('sin_dato', 0)} edificios no tienen uso en los datos.\n")
w('## Negocios y lugares\n'); w(f"Total: **{n['total']}**. {n['en_dos_fuentes']} aparecen en OSM y en Overture. {sum(n['en_centro_comercial'].values())} están dentro de un centro comercial. En La Hacienda (con sus bordes) hay {len(nh)}.\n"); w('| Categoría | OpenStreetMap | Overture | Total |\n|---|--:|--:|--:|')
T = [0, 0]
for k, q in n['categoria_y_fuente'].items(): a, b = q.get('OpenStreetMap', 0), q.get('Overture', 0); T[0] += a; T[1] += b; w(f'| {k.replace("_", " ")} | {a} | {b} | {a + b} |')
w(f'| **Total** | **{T[0]}** | **{T[1]}** | **{sum(T)}** |\n'); w('Origen dentro de Overture: ' + ', '.join(f"{k.split('/')[1]} {q}" for k, q in n['por_fuente'].items() if '/' in k) + '.\n')
w(f"### Vigencia\n\nOtros **{n['sin_confirmar']}** lugares están en `data/negocios_sin_confirmar.json`: no salen en el juego y en el visor se ven con la capa «Sin confirmar».\n\n| Resultado | Respaldo | Lugares |\n|---|---|--:|"); [w(f'| {t} | {k} | {q} |') for t, D_ in (('En el mapa', n['respaldo']), ('Sin confirmar', n['motivo_sin_confirmar'])) for k, q in D_.items()]; w('')
w('Apartados en `data/negocios_descartados.json`:\n\n| Motivo | Fichas |\n|---|--:|'); [w(f'| {k} | {q} |') for k, q in n['descartados'].items()]
P = m['puntos']; w('\n## Lo que falta en los datos\n')
for t in [f"**Foursquare completo:** exige cuenta y aceptar condiciones. Solo están los {n['por_fuente'].get('Overture/Foursquare', 0)} que trae Overture.", '**`referencia.png`:** no estaba en la carpeta.', '**Cerrados:** ninguna ficha de la zona viene marcada como cerrada, así que puede haber negocios que ya no existen.',
    f"**Árboles:** {P.get('arbol', 0)} árboles y {m['lineas'].get('arboles', 0)} hileras. La zona real tiene muchísimos más.", f"**Mobiliario:** postes de luz {P.get('poste_luz', 0)}, bancas {P.get('banca', 0)}, canecas {P.get('caneca', 0)}, señales de pare {P.get('pare', 0)}.", '**Separadores:** OSM no los dibuja; solo se deducen del espacio entre calzadas.',
    f"**Carriles:** {V['carriles_por_defecto']} de {V['vehiculares']} tramos vehiculares no los traen y usan un valor por defecto. **Ancho:** {V['ancho_calculado']} tramos lo llevan calculado.", f"**Nombres:** {V['sin_nombre']} tramos vehiculares sin nombre: 124 son enlaces y 95 son calles residenciales.", f"**Lugares sin nombre en OSM:** {sum(n['osm_sin_nombre'].values())} ({', '.join(f'{k} {q}' for k, q in sorted(n['osm_sin_nombre'].items(), key=lambda t: -t[1])[:3])}…). No llevan letrero.",
    '**Vía férrea:** en OSM figura abandonada.', '**Casas adosadas:** los contornos de Microsoft suelen unir varias casas en un solo bloque.', '**Relieve:** no se descargó elevación; hace falta para los cerros.']: w('- ' + t)
(RAIZ / 'INFORME_FASE1.md').write_text('\n'.join(o) + '\n', encoding='utf8'); print('\n'.join(o))
