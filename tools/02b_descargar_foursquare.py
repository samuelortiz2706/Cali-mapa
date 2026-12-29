"""Foursquare OS Places (requiere cuenta de Hugging Face con las condiciones aceptadas y la variable HF_TOKEN).
Guarda data/raw/foursquare.parquet; 05_negocios.py lo usa solo si existe."""
import os, pathlib, re, json, urllib.request, duckdb
tok = os.environ.get('HF_TOKEN') or exit('Falta la variable HF_TOKEN')
out = (pathlib.Path(__file__).resolve().parent.parent / 'data/raw/foursquare.parquet').as_posix()
d = json.loads(urllib.request.urlopen('https://huggingface.co/api/datasets/foursquare/fsq-os-places', timeout=60).read())
rel = next(c['data_files'] for c in d['cardData']['configs'] if c['config_name'] == 'places')
c = duckdb.connect(); c.execute('install httpfs; load httpfs'); c.execute("create secret (type huggingface, token '%s')" % re.sub(r"[^\w-]", '', tok))
c.execute(f"""copy (select fsq_place_id, name, latitude, longitude, address, date_refreshed, date_closed, fsq_category_labels
  from read_parquet('hf://datasets/foursquare/fsq-os-places/{rel}')
  where latitude between 3.318 and 3.405 and longitude between -76.560 and -76.510) to '{out}' (format parquet)""")
print(c.execute(f"select count(*), count(date_closed) from '{out}'").fetchone(), 'lugares (total, cerrados)')
