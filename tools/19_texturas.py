"""Saca las texturas de color y de metal/rugosidad de un GLB como bytes sin comprimir, y el nombre del nodo padre. Lo llama 19_vehiculos.mjs."""
import io, json, struct, sys
from pathlib import Path
from PIL import Image
d = open(sys.argv[1], 'rb').read(); s = Path(sys.argv[2]); n = struct.unpack('<I', d[12:16])[0]; J = json.loads(d[20:20 + n]); B = 28 + n
def tex(i, f):
    v = J['bufferViews'][J['images'][J['textures'][i]['source']]['bufferView']]; o = B + v.get('byteOffset', 0); (s / f).write_bytes(Image.open(io.BytesIO(d[o:o + v['byteLength']])).convert('RGB').resize((1024, 1024)).tobytes())
if len(sys.argv) > 3:  # solo los colores de cada material: <prefijo>_<material>.raw
    for m in J['materials']:
        t = m.get('pbrMetallicRoughness', {}).get('baseColorTexture')
        if t: tex(t['index'], f"{sys.argv[3]}_{m['name']}.raw")
    sys.exit()
p = J['materials'][0]['pbrMetallicRoughness']; tex(p['baseColorTexture']['index'], 'base.raw'); tex(p['metallicRoughnessTexture']['index'], 'mr.raw')
(s / 'nodos.json').write_text(json.dumps({c: x.get('name') for x in J['nodes'] for c in x.get('children', [])}))
