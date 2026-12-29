"""Descarga Overture (place | building) de la zona a data/raw. Uso: python tools/02_descargar_overture.py place|building"""
import sys, pathlib, duckdb
REL = '2026-12-16.0'
S, W, N, E = 3.318, -76.560, 3.405, -76.510
RAW = pathlib.Path(__file__).resolve().parent.parent / 'data' / 'raw'
tipo = sys.argv[1]
tema = {'place': 'places', 'building': 'buildings'}[tipo]
c = duckdb.connect()
c.execute("install httpfs; load httpfs; install spatial; load spatial; set s3_region='us-west-2'; set threads=16; set enable_progress_bar=false")
try:  # indice STAC: solo los archivos cuya caja toca la zona
    idx = c.execute(f"""select assets.aws.alternate.s3.href from read_parquet('https://stac.overturemaps.org/{REL}/collections.parquet')
      where collection='{tipo}' and bbox.xmin<={E} and bbox.xmax>={W} and bbox.ymin<={N} and bbox.ymax>={S}""").fetchall()
    archivos = [r[0] for r in idx]; assert archivos
except Exception as e:
    print('STAC no disponible, uso todos los archivos:', str(e)[:300])
    archivos = [f's3://overturemaps-us-west-2/release/{REL}/theme={tema}/type={tipo}/*']
print(len(archivos), 'archivo(s)')
geo = "* exclude(geometry), ST_AsText(geometry) as wkt"
out = (RAW / f'overture_{tipo}.parquet').as_posix()
c.execute(f"""copy (select {geo} from read_parquet({archivos}, hive_partitioning=0)
  where bbox.xmin<={E} and bbox.xmax>={W} and bbox.ymin<={N} and bbox.ymax>={S}) to '{out}' (format parquet, compression zstd)""")
print(tipo, c.execute(f"select count(*) from '{out}'").fetchone())
print([d[0] for d in c.execute(f"select * from '{out}' limit 1").description])
