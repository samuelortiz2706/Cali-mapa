"""Lista las piezas de un GLB: python -I tools/ver_glb.py archivo.glb"""
import json, struct, sys
d = open(sys.argv[1], 'rb').read(); assert d[:4] == b'glTF'; n = struct.unpack('<I', d[12:16])[0]; J = json.loads(d[20:20 + n])
print({k: len(v) for k, v in J.items() if isinstance(v, list)}, J['asset'].get('extras'), J.get('extensionsRequired'))
for i, m in enumerate(J['materials']): p = m.get('pbrMetallicRoughness', {}); print('mat', i, m.get('name'), [round(c, 2) for c in p.get('baseColorFactor', [1, 1, 1, 1])], p.get('metallicFactor', 1), p.get('roughnessFactor', 1), 'tex' if 'baseColorTexture' in p else '', m.get('alphaMode', ''))
A = J['accessors']; par = {c: i for i, x in enumerate(J['nodes']) for c in x.get('children', [])}
for i, x in enumerate(J['nodes']):
    if 'mesh' in x:
        for p in J['meshes'][x['mesh']]['primitives']: a = A[p['attributes']['POSITION']]; print(i, x.get('name'), '<', J['nodes'][par[i]].get('name') if i in par else '', 'm', p.get('material'), 'tri', A[p['indices']]['count'] // 3 if 'indices' in p else a['count'] // 3, [round(v, 2) for v in a['min'] + a['max']])
