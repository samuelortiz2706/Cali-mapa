"""Une OSM + Overture (+ Foursquare si existe) + negocios_extra.csv -> data/negocios.json y data/negocios_descartados.json"""
import csv, collections, difflib, math, sys
import duckdb
from shapely import wkt, STRtree
from shapely.geometry import Point
from comun import *
UMBRAL = 0.5
# Vigencia: que respaldo minimo necesita un lugar para salir en el mapa
CONF_SOLA = 0.7          # ficha de Overture sin otra fuente que la respalde
FECHA_OSM = '2024-01-01'  # ultima edicion en OSM (aprox. 3 anos)
FECHA_OV = '2025-01-01'   # solo Microsoft y Foursquare; la fecha de Meta es la de publicacion, no de verificacion
ESTABLES = {'conjunto_residencial', 'parque', 'universidad', 'colegio', 'iglesia', 'centro_comercial'}
DUDOSOS = ('saludcoop',)  # entidades en liquidacion cuya sede puede haber cambiado de nombre
FEC = json.loads((RAW / 'osm_fechas.json').read_text(encoding='utf8'))
els = cargar(); Z = zona(els); C = collections.Counter
# ---------- categorias ----------
O = {}
def reg(cat, s):
    for k in s.split(): O[k] = cat
reg('restaurante', 'restaurant food_court'); reg('comida_rapida', 'fast_food'); reg('cafe', 'cafe ice_cream coffee tea'); reg('panaderia', 'bakery pastry confectionery'); reg('bar', 'bar pub biergarten'); reg('discoteca', 'nightclub')
reg('supermercado', 'supermarket wholesale'); reg('tienda', 'department_store convenience variety_store general kiosk greengrocer butcher deli yes gift toys farm seafood frozen_food dairy health_food nutrition_supplements tobacco'); reg('licores', 'alcohol wine beverages')
reg('ropa', 'clothes shoes jewelry fashion_accessories bag boutique fabric watches leather'); reg('belleza', 'hairdresser beauty massage cosmetics perfumery tattoo spa'); reg('drogueria', 'pharmacy chemist')
reg('clinica', 'hospital clinic'); reg('consultorio', 'doctors doctor physiotherapist laboratory physician psychotherapist centre medical_supply hearing_aids alternative rehabilitation'); reg('odontologia', 'dentist'); reg('optica', 'optician optometrist'); reg('mascotas', 'veterinary pet pet_grooming animal_boarding')
reg('banco', 'bank bureau_de_change money_transfer payment_centre'); reg('cajero', 'atm'); reg('gimnasio', 'fitness_centre dance'); reg('deporte', 'sports_centre stadium golf_course swimming_pool track pitch miniature_golf horse_riding')
reg('taller', 'car_repair tyres motorcycle_repair vehicle_inspection'); reg('vehiculos', 'car motorcycle car_parts bicycle car_rental truck'); reg('gasolinera', 'fuel charging_station'); reg('lavadero', 'car_wash')
reg('hotel', 'hotel motel hostel guest_house apartment chalet love_hotel'); reg('colegio', 'school kindergarten childcare'); reg('universidad', 'university college research_institute'); reg('educacion', 'language_school driving_school music_school training educational_institution tutoring prep_school dancing_school')
reg('iglesia', 'place_of_worship monastery'); reg('centro_comercial', 'mall'); reg('hogar', 'hardware furniture doityourself paint houseware interior_decoration garden_centre florist electrical trade lighting glaziery bathroom_furnishing kitchen curtain antiques bed flooring tiles building_materials')
reg('tecnologia', 'computer electronics mobile_phone video_games'); reg('papeleria', 'copyshop stationery books printing library photo'); reg('servicios', 'company insurance lawyer notary estate_agent travel_agency accountant it telecommunication logistics laundry dry_cleaning security foundation post_office courier financial architect association ngo consulting advertising_agency tax_advisor coworking diplomatic funeral_directors storage_rental tailor')
reg('gobierno', 'police fire_station townhall government courthouse community_centre social_facility'); reg('cultura', 'cinema theatre arts_centre museum gallery attraction events_venue artwork viewpoint casino gambling conference_centre exhibition_centre musical_instrument music art zoo theme_park'); reg('deporte', 'sports outdoor')
reg('parque', 'park garden playground')
OV = [  # sobre basic_category y la jerarquia de Overture; gana la primera coincidencia
 ('conjunto_residencial', 'apartment_or_condo|condominium|housing|residential_building'), ('centro_comercial', 'shopping_mall|shopping_center'), ('drogueria', 'pharmacy|drug_store'), ('panaderia', 'bakery'), ('cafe', 'coffee|cafe|tea_room|ice_cream|smoothie|dessert|donut'), ('comida_rapida', 'fast_food|food_truck|burger|pizza|casual_eatery|sandwich|hot_dog'),
 ('discoteca', 'dance_club|night_club|nightlife'), ('bar', r'\bbar\b|pub|brewery|lounge|beer|cocktail'), ('restaurante', 'restaurant|food_and_drink|diner|bistro|steakhouse'), ('licores', 'liquor|wine'), ('supermercado', 'supermarket|grocery|warehouse_club|department_store'), ('odontologia', 'dental|dentist|orthodont'), ('optica', 'eye_care|optic|optom'),
 ('mascotas', 'animal|pet_|veterin'), ('clinica', r'\bhospital\b|emergency'), ('belleza', 'beauty|hair|nail|barber|spa\\b|wellness|tattoo|massage|personal_care|cosmetic|skin'), ('consultorio', 'health|clinic|doctor|medic|surgery|laborator|lab_service|psycho|physical|outpatient|womens_care|counsel|therap'),
 ('cajero', r'\batms?\b'), ('banco', 'bank_or|\\bbanks?\\b|credit_union'), ('gimnasio', 'gym|fitness|yoga|pilates|martial|dance_school'), ('lavadero', 'car_wash'), ('gasolinera', 'gas_station|ev_charging'), ('taller', 'automotive_service|vehicle_service|auto_repair|tire|motorcycle_repair'), ('vehiculos', 'auto_dealer|vehicle|automotive|motorcycle|bicycle|car_rental|car_dealer'),
 ('hotel', 'hotel|lodging|bed_and_breakfast|hostel|motel'), ('colegio', 'preschool|elementary|high_school|middle_school|day_care|\\bschool\\b|primary_school'), ('universidad', 'college_university|campus'), ('educacion', 'education|learning|specialty_school|tutoring|language_school|driving'), ('iglesia', 'worship|religio|church'),
 ('deporte', 'sport|swimming|recreation|stadium|golf|playground|soccer|tennis'), ('ropa', 'fashion|apparel|cloth|shoe|jewel'), ('tecnologia', 'electronic|computer|mobile_phone|phone'), ('papeleria', 'book|printing|office_supply|stationery|library|arts_crafts'), ('hogar', 'hardware|home_and_garden|furniture|flowers|florist|building_or_construction|home_service|appliance|construction'),
 ('gobierno', 'government|police|fire_dep|civic|social_or_community|community|military|public_service|post_office'), ('cultura', 'arts_and_ent|museum|theater|theatre|cinema|gallery|music_venue|amusement|casino|arcade|cultural|event|entertainment|attraction|adult'), ('parque', '\\bpark\\b|nature_reserve'), ('tienda', 'store|shopping|market|food_and_beverage|retail|discount|convenience'),
 ('servicios', 'service|office|law|legal|real_estate|financial|travel|b2b|manufact|media|insurance|agent|corporate|supplier|distribut|rental|organization|parking|transport|design|research|storage|engineering|senior')]
PAL = [('hogar', r'\b(homecenter|tugo|easy)\b'), ('comida_rapida', r'\bmcdonald ?s\b'), ('vehiculos', r'^(bmw|audi|porsche|toyota|renault|chevrolet|mazda|kia|ford)\b'), ('educacion', r'^learn english'),
 ('conjunto_residencial', r'^(conjunto|unidad|condominio|edificio|urbanizacion|multifamiliar\w*|parcelacion|apartamentos|cjto|conj)\b|conjunto (residencial|cerrado)|unidad residencial|\bapartamentos\b'), ('drogueria', r'\b(drogueria|farmacia|farmatodo|drogas|cruz verde|locatel)\b'), ('panaderia', r'\b(panaderia|pasteleria|reposteria)\b'), ('gimnasio', r'\b(gimnasio|gym|crossfit|bodytech|smart fit|smartfit)\b'),
 ('belleza', r'\b(peluqueria|barberia|barber\w*|spa|estetica|nails|unas|salon de belleza|belleza)\b'), ('odontologia', r'\b(odonto\w*|dental|ortodoncia)\b'), ('mascotas', r'\b(veterinari\w*|mascotas|pet shop)\b'), ('taller', r'\b(taller|serviteca|autoservicio automotriz|mecanica|llantas)\b'), ('colegio', r'^(colegio|jardin infantil|gimnasio infantil|liceo|preescolar)\b'), ('iglesia', r'\b(iglesia|parroquia|capilla|templo)\b'),
 ('restaurante', r'\b(restaurante|asadero|parrilla|sushi|comidas)\b'), ('comida_rapida', r'\b(hamburgues\w*|pizz\w*|burger|empanadas)\b'), ('cafe', r'\b(cafe|heladeria|coffee)\b'), ('supermercado', r'\b(supermercado|minimercado|pricesmart|supertiendas?|la 14|exito|alkosto|carulla|olimpica|jumbo|makro|super ?inter|merkamios|mercaplaza)\b'), ('licores', r'\b(licor\w*|estanco|liquors?)\b'), ('hotel', r'\b(hotel|hostal|apartaestudios?|aparta hotel|motel)\b'), ('consultorio', r'^(dra?|doctora?)\b|\b(ips|eps|consultorio|laboratorio clinico)\b'), ('clinica', r'\b(clinica|hospital)\b')]
def por_nombre(n): 
    n = norm(n); return next((c for c, r in PAL if re.search(r, n)), None)
def cat_overture(bc, tax, n):
    hier = [bc or ''] + ([tax['primary'] or ''] + (tax['hierarchy'] or [])[::-1] if tax else [])
    pn = por_nombre(n)
    if bc == 'shopping_mall' and not ES_CC(n): return pn or ('servicios' if 'coworking' in norm(n) else 'tienda' if 'falabella' in norm(n) else 'centro_comercial')
    if pn in ('conjunto_residencial', 'gimnasio', 'drogueria') and (bc not in ('attorney_or_law_firm',)): return pn
    if bc not in (None, 'historic_site', 'shopping', 'professional_service', 'health_care', 'college_university', 'landmark'):
        for h in hier:
            for c, r in OV:
                if h and re.search(r, h.replace('_or_', '_or_')): return pn if pn and c in ('tienda', 'servicios') else c
    if pn: return pn
    if bc and bc != 'historic_site':
        for h in hier:
            for c, r in OV:
                if h and re.search(r, h): return c
    return 'otro'
ES_CC = lambda n: bool(re.search(r'\b(centro comercial|mall|plaza|trade center|outlet|zona comercial|shopping|campestre|c c)\b', norm(n)))
NO_NEGOCIO = {'river', 'lake', 'mountain', 'beach', 'body_of_water', 'island', 'forest', 'locality', 'neighborhood', 'bridge', 'road'}
# ---------- direccion: coherencia entre la calle que dice la ficha y el punto ----------
calles = collections.defaultdict(list)
for e in els:
    t = e.get('tags', {})
    if e['type'] == 'way' and t.get('highway') in PRINCIPAL:
        for nom in (t.get('name'), t.get('alt_name')):
            m = re.search(r'(calle|carrera|diagonal|transversal) (\d+) ?([a-z]?)\b', norm(nom))
            if m: calles[m[1], m[2] + m[3]].append(LineString(linea(e)))
calles = {k: unary_union(v) for k, v in calles.items()}
AB = {'cl': 'calle', 'cll': 'calle', 'calle': 'calle', 'c': 'calle', 'cra': 'carrera', 'cr': 'carrera', 'kr': 'carrera', 'kra': 'carrera', 'k': 'carrera', 'carrera': 'carrera', 'crr': 'carrera', 'carr': 'carrera', 'dg': 'diagonal', 'diagonal': 'diagonal', 'tv': 'transversal', 'transversal': 'transversal', 'trans': 'transversal'}
def dist_calle(dir_, p):
    m = re.search(r'\b(calle|cll|cl|carrera|carr|crr|cra|cr|kra|kr|k|c|dg|diagonal|tv|transversal|trans) ?(\d+) ?([a-z]?)\b', norm(dir_))
    if not m: return None
    g = calles.get((AB[m[1]], m[2] + m[3])) or calles.get((AB[m[1]], m[2]))
    return None if g is None else g.distance(p)
# ---------- lectura ----------
cand, desc = [], []
def fuera(c, motivo): desc.append(dict(nombre=c['nombre'], categoria=c.get('categoria'), lat=c['lat'], lon=c['lon'], direccion=c.get('direccion', ''), fuente=c['fuente'], confianza=c['confianza'], motivo=motivo))
ex = DATA / 'negocios_extra.csv'
if not ex.exists(): ex.write_text('nombre,categoria,lat,lon\n', encoding='utf8')
for r in csv.DictReader(ex.open(encoding='utf-8-sig')):
    if not (r.get('nombre') or '').strip(): continue
    la, lo = float(r['lat'].replace(',', '.')), float(r['lon'].replace(',', '.'))
    cand.append(dict(nombre=r['nombre'].strip(), categoria=norm(r['categoria']).replace(' ', '_') or por_nombre(r['nombre']) or 'otro', lat=la, lon=lo, direccion='', fuente='manual', confianza=1.0, g=Point(xy(lo, la)), pr=3))
NOAM = {'parking', 'parking_space', 'parking_entrance', 'bicycle_parking', 'motorcycle_parking', 'toilets', 'bench', 'waste_basket', 'fountain', 'drinking_water', 'shelter', 'recycling', 'waste_disposal', 'bus_station', 'taxi', 'bicycle_rental', 'clock', 'telephone', 'vending_machine', 'grave_yard', 'loading_dock'}
EXC = {norm(r['nombre']): r['motivo'] for r in csv.DictReader((DATA / 'negocios_excluir.csv').open(encoding='utf-8-sig'))}
sin_nombre = C()
for e in els:
    t = e.get('tags', {}); cat = None
    if t.get('landuse') == 'residential' and t.get('name'): cat = 'conjunto_residencial'
    for k in ('shop', 'amenity', 'healthcare', 'tourism', 'office', 'leisure', 'craft'):
        v = t.get(k)
        if cat or not v or v in NOAM or v in ('no', 'vacant', 'information', 'picnic_site', 'common', 'fitness_station', 'slipway', 'outdoor_seating', 'dog_park'): continue
        cat = O.get(v.split(';')[0]) or ('servicios' if k in ('office', 'craft') else 'tienda' if k == 'shop' else 'consultorio' if k == 'healthcare' else None if k == 'leisure' else 'otro')
    if not cat and t.get('building') in ('apartments', 'residential') and t.get('name') and not re.fullmatch(r'(torre|bloque|edificio|etapa|t|b)? ?[\w]{1,2}', norm(t['name'])): cat = 'conjunto_residencial'
    if not cat and t.get('landuse') in ('retail', 'commercial') and t.get('name'): cat = por_nombre(t['name']) or ('centro_comercial' if ES_CC(t['name']) else 'tienda')
    if not cat: continue
    if e['type'] == 'node': g = Point(xy(e['lon'], e['lat']))
    else:
        g = poligono(e)
        if g is None:
            if e['type'] != 'way': continue
            g = LineString(linea(e))
    c = g.representative_point()
    if not Z.contains(c): continue
    nom = t.get('name') or t.get('brand') or t.get('operator')
    if not nom: sin_nombre[cat] += 1; continue
    if cat == 'parque' and g.geom_type != 'Point': pass
    if cat in ('centro_comercial', 'tienda', 'otro'): cat = por_nombre(nom) if por_nombre(nom) in ('supermercado', 'drogueria', 'panaderia', 'hogar', 'comida_rapida', 'vehiculos', 'educacion') else cat
    lo, la = lonlat(c.x, c.y)
    di = ' '.join(filter(None, [t.get('addr:street'), ('# ' + t['addr:housenumber']) if t.get('addr:housenumber') else '']))
    q = dict(nombre=nom.strip(), categoria=cat, lat=round(la, 7), lon=round(lo, 7), direccion=di, fuente='OpenStreetMap', confianza=None, g=g, pr=2, id=e['type'][0] + str(e['id']))
    if t.get('opening_hours') in ('closed', 'off') or any(k.startswith(('disused:', 'abandoned:', 'was:')) for k in t) and not t.get('shop') and not t.get('amenity'): fuera(q, 'marcado como cerrado'); continue
    cand.append(q)
nov = 0
for id_, n, bc, tax, conf, ad, src, st, w in duckdb.sql(f"select id,names.primary,basic_category,taxonomy,confidence,addresses,sources,operating_status,wkt from '{(RAW / 'overture_place.parquet').as_posix()}'").fetchall():
    p = wkt.loads(w); g = Point(xy(p.x, p.y))
    if not n or not Z.contains(g): continue
    nov += 1; ds = src[0]['dataset']
    c = dict(nombre=n.strip(), categoria=cat_overture(bc, tax, n), lat=round(p.y, 7), lon=round(p.x, 7), direccion=((ad or [{}])[0] or {}).get('freeform') or '', fuente='Overture/' + {'meta': 'Meta'}.get(ds, ds), confianza=round(conf or 0, 3), g=g, pr=1, id=id_, fecha=(src[0]['update_time'] or '')[:10] if ds != 'meta' else '')
    c['direccion'] = c['direccion'].strip()
    if st and st not in ('open',): fuera(c, 'marcado como cerrado')
    elif bc in NO_NEGOCIO: fuera(c, 'no es un negocio')
    elif (conf or 0) < UMBRAL: fuera(c, f'confianza menor a {UMBRAL}')
    elif norm(n) in ('cali', 'cali colombia', 'santiago de cali', 'colombia', 'cali valle') or not norm(n): fuera(c, 'nombre no valido')
    else: cand.append(c)
fsq = RAW / 'foursquare.parquet'
if fsq.exists():
    FO = [(c, r) for c, r in OV]
    for id_, n, la, lo, ad, fr, fc, lab in duckdb.sql(f"select * from '{fsq.as_posix()}'").fetchall():
        if not n or la is None: continue
        g = Point(xy(lo, la))
        if not Z.contains(g): continue
        l = norm(' '.join((lab or [''])[0].split('>')[::-1])).replace(' ', '_')
        # Foursquare no da confianza: se deriva de la antiguedad de la ultima verificacion
        a = 2026 - int(str(fr)[:4]) if fr else 9; conf = .9 if a <= 1 else .7 if a <= 3 else .4
        c = dict(nombre=n.strip(), categoria=por_nombre(n) or next((k for k, r in FO if re.search(r, l)), 'otro'), lat=la, lon=lo, direccion=ad or '', fuente='Foursquare', confianza=conf, g=g, pr=1, id=id_)
        if fc: fuera(c, 'marcado como cerrado')
        elif conf < UMBRAL: fuera(c, f'confianza menor a {UMBRAL}')
        else: cand.append(c)
# ---------- ubicacion dudosa ----------
malls = [(c['g'], c['nombre']) for c in cand if c['categoria'] == 'centro_comercial' and c['g'].geom_type != 'Point']
pila = C((round(c['lat'], 5), round(c['lon'], 5)) for c in cand if c['pr'] == 1); ok = []
for c in cand:
    if c['pr'] < 3 and norm(c['nombre']) in EXC: fuera(c, 'excluido a mano: ' + EXC[norm(c['nombre'])]); continue
    if c['pr'] == 1:
        d = dist_calle(c['direccion'], c['g']); k = pila[round(c['lat'], 5), round(c['lon'], 5)]
        en = any(m[0].distance(c['g']) < 15 for m in malls)
        if d is not None and d > 400: fuera(c, f'la direccion no coincide con el punto (a {d:.0f} m de esa calle)'); continue
        if k >= 5 and not en and (d is None or d > 150): fuera(c, f'coordenada generica compartida por {k} fichas'); continue
    ok.append(c)
# ---------- duplicados ----------
GEN = set('restaurante cali colombia sede sur sas s a ltda el la los las de del y e i centro comercial tienda almacen conjunto residencial unidad edificio condominio urbanizacion club oficina sucursal cc bar cafe drogueria farmacia panaderia supermercado hotel gimnasio gym colegio iglesia parroquia banco dr dra doctor clinica local store oficial valle'.split())
LUG = set('ciudad jardin ingenio limonar pance hacienda canasgordas canas gordas unicentro plaza pasoancho holguines trade center caney lili'.split())
ROM = dict(zip('i ii iii iv v vi vii viii ix x'.split(), '1 2 3 4 5 6 7 8 9 10'.split()))
AREA = {'centro_comercial', 'universidad', 'parque', 'conjunto_residencial', 'clinica', 'colegio'}
def nucleo(n):
    t = norm(re.sub(r"['’`´]", '', n)).split()
    if len(t) > 1 and t[-1] in ROM: t[-1] = ROM[t[-1]]
    u = [x for x in t if x not in GEN]; v = [x for x in u if x not in LUG]
    return (v if any(not x.isdigit() for x in v) else u) or t
def parecido(a, b):
    A, B = a['k'], b['k']; sa, sb = ''.join(A), ''.join(B); cj = 'conjunto_residencial' in (a['categoria'], b['categoria'])
    da, db = {x for x in A if x.isdigit()}, {x for x in B if x.isdigit()}
    if da != db and (cj or da and db): return .6  # etapa 1 / etapa 2, manzana 7 / 10
    if sa == sb: return 1.0
    r = difflib.SequenceMatcher(None, sa, sb).ratio()
    ch, gr = sorted((set(A), set(B)), key=len)
    # un nombre contenido en otro: vale entre locales, no entre un local y el centro comercial, campus o conjunto donde esta
    if cj and gr - ch & {'portal', 'altos', 'alto', 'torres', 'villas', 'villa', 'parques', 'balcones', 'mirador', 'jardines'}: return min(r, .7)
    if ch <= gr and sum(map(len, ch)) >= 5 and (a['categoria'] == b['categoria'] or not {a['categoria'], b['categoria']} & AREA): r = max(r, .85)
    return r
def misma_dir(a, b):
    f = lambda c: re.findall(r'\d+[a-z]?', norm(c['direccion']))[:3]
    return len(f(a)) >= 3 and f(a) == f(b)
ok.sort(key=lambda c: (-c['pr'], -(c['confianza'] or 0), c['g'].geom_type == 'Point', c['nombre']))
fin, rej, dup = [], collections.defaultdict(list), []
for c in ok:
    c['k'] = nucleo(c['nombre']); p = c['g'].representative_point(); i, j = int(p.x // 200), int(p.y // 200); hit = None
    cel = {(i + a, j + b) for a in (-1, 0, 1) for b in (-1, 0, 1)}
    for f in {id(f): f for q in cel for f in rej[q]}.values():
        d = f['g'].distance(c['g'])
        if d > 200: continue
        if d == 0 and f['categoria'] == c['categoria'] == 'centro_comercial': hit = f; break  # alias del mismo centro comercial
        s = parecido(f, c); mc = f['categoria'] == c['categoria'] or 'otro' in (f['categoria'], c['categoria'])
        if hit is None and {f['categoria'], c['categoria']} & AREA and not mc and s < 1: continue
        if s >= .92 and d < 200 and (mc or not {f['categoria'], c['categoria']} & {'centro_comercial', 'conjunto_residencial', 'universidad'} or norm(f['nombre']) == norm(c['nombre'])) or s >= .84 and d < (100 if mc else 40) or s >= .75 and d < 30 and mc: hit = f; break
    if not hit:  # mismo nombre y misma direccion con el punto corrido
        hit = next((f for f in fin if f['k'] == c['k'] and misma_dir(f, c)), None)
    if hit:
        hit.setdefault('tambien', []).append(c['fuente']); hit['fecha'] = max(hit.get('fecha') or '', c.get('fecha') or '')
        if not hit['direccion']: hit['direccion'] = c['direccion']
        if hit['categoria'] == 'otro': hit['categoria'] = c['categoria']
        if hit['confianza'] is None and c['confianza']: hit['confianza_overture'] = c['confianza']
        dup.append((c['nombre'], hit['nombre'], round(hit['g'].distance(c['g'])))); fuera(c, 'duplicado de "' + hit['nombre'] + '"'); continue
    fin.append(c); a, b, u, v = c['g'].bounds
    for x in range(int(a // 200), int(u // 200) + 1):
        for y in range(int(b // 200), int(v // 200) + 1): rej[x, y].append(c)
def vigencia(c):
    if c['pr'] == 3: return 'confirmado', 'agregado a mano'
    if any(d in norm(c['nombre']) for d in DUDOSOS): return 'sin_confirmar', 'entidad en liquidacion'
    if len({c['fuente'], *c.get('tambien', [])}) > 1: return 'confirmado', 'dos fuentes'
    if c['pr'] == 2:
        f = FEC.get(c['id'], '')
        if f >= FECHA_OSM: return 'confirmado', 'editado en OSM el ' + f
        if c['categoria'] in ESTABLES: return 'confirmado', 'lugar estable en OSM'
        return 'sin_confirmar', 'sin cambios en OSM desde ' + (f or 'fecha desconocida')
    if c.get('fecha') and c['fecha'] < FECHA_OV: return 'sin_confirmar', 'ficha sin actualizar desde ' + c['fecha'][:7]
    return ('confirmado', 'confianza alta') if c['confianza'] >= CONF_SOLA else ('sin_confirmar', f'una sola ficha con confianza menor a {CONF_SOLA}')
sal = []
for n, c in enumerate(fin):
    r = {k: c[k] for k in ('nombre', 'categoria', 'lat', 'lon', 'direccion', 'fuente', 'confianza')}
    if c.get('tambien'): r['tambien_en'] = sorted(set(c['tambien']))
    if c.get('confianza_overture'): r['confianza_overture'] = c['confianza_overture']
    p = c['g'].representative_point(); m = next((n for g, n in malls if g.buffer(5).contains(p) and n != c['nombre']), None)
    if m: r['centro_comercial'] = m
    r['vigencia'], r['respaldo'] = vigencia(c)
    r['id'] = c.get('id', f'manual{n}'); r['x'], r['y'] = round(p.x, 2), round(p.y, 2); sal.append(r)
sal.sort(key=lambda r: (r['categoria'], norm(r['nombre'])))
todos, dud = len(sal), [r for r in sal if r['vigencia'] != 'confirmado']; sal = [r for r in sal if r['vigencia'] == 'confirmado']
(DATA / 'negocios_sin_confirmar.json').write_text(json.dumps(dud, ensure_ascii=False, indent=0), encoding='utf8')
(DATA / 'negocios.json').write_text(json.dumps(sal, ensure_ascii=False, indent=0), encoding='utf8')
(DATA / 'negocios_descartados.json').write_text(json.dumps(sorted(desc, key=lambda r: (r['motivo'][:12], norm(r['nombre']))), ensure_ascii=False, indent=0), encoding='utf8')
F = lambda r: r['fuente'].split('/')[0]
fu = sorted({F(r) for r in sal})
G = lambda V: dict(C(re.sub(r' (el |desde |de )?\d{4}.*| desde fecha.*', '', r['respaldo']) for r in V).most_common())
inf = dict(total=len(sal), sin_confirmar=len(dud), respaldo=G(sal), motivo_sin_confirmar=G(dud), por_fuente=dict(C(r['fuente'] for r in sal).most_common()), en_dos_fuentes=sum('tambien_en' in r and any(F(r) != t.split('/')[0] for t in r['tambien_en']) for r in sal), en_centro_comercial=dict(C(r['centro_comercial'] for r in sal if 'centro_comercial' in r).most_common()),
    categoria_y_fuente={c: {f: sum(r['categoria'] == c and F(r) == f for r in sal) for f in fu} for c, _ in C(r['categoria'] for r in sal).most_common()}, sin_direccion=sum(not r['direccion'] for r in sal),
    descartados=dict(C(re.sub(r'\(.*|".*|por \d+.*', '', d['motivo']).strip() for d in desc).most_common()), osm_sin_nombre=dict(sin_nombre), overture_en_zona=nov, foursquare_directo=fsq.exists(), umbral=UMBRAL)
(DATA / 'informe_negocios.json').write_text(json.dumps(inf, ensure_ascii=False, indent=1), encoding='utf8')
print(json.dumps(inf, ensure_ascii=False)); 
if '-v' in sys.argv:
    import random; random.seed(3)
    print('\nDUP', random.sample(dup, min(90, len(dup)))); 
    for c in sorted({r['categoria'] for r in sal}): z = [r['nombre'] for r in sal if r['categoria'] == c]; print('\n' + c, random.sample(z, min(5, len(z))))
    print('\nCC', [(r['nombre'], r['fuente'][:12]) for r in sal if r['categoria'] == 'centro_comercial'])
    print('\nDIR', [(d['nombre'], d['direccion'], d['motivo']) for d in desc if 'direccion' in d['motivo']][:12])
