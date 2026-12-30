# Créditos

| Datos | Uso | Licencia |
|---|---|---|
| © OpenStreetMap contributors | Vías, edificios, zonas, lugares | ODbL 1.0 |
| Overture Maps Foundation, versión 2026-12-16.0 (edificios) | Contornos de Google Open Buildings y Microsoft ML Buildings | ODbL 1.0 |
| Overture Maps Foundation, versión 2026-12-16.0 (lugares) | Negocios de Meta, Microsoft, Uberall, DAC y PinMeTo | CDLA Permissive 2.0 |
| Foursquare OS Places, por medio de Overture | Negocios | Apache 2.0 |
| AllThePlaces, por medio de Overture | Negocios | CC0 1.0 |
| Google Open Buildings 2.5D Temporal (2023) | Alturas de edificios | CC BY 4.0 |

`data/mapa.json` deriva de OpenStreetMap: si se distribuye la base de datos, debe ir bajo ODbL.

.

## Modelos y texturas

Texturas PBR de [Poly Haven](https://polyhaven.com), licencia **CC0 1.0**, reducidas a 1024 px:

| Textura | Autoría |
|---|---|
| [asphalt_04](https://polyhaven.com/a/asphalt_04) | Jenelle van Heerden, Sergej Majboroda |
| [concrete_floor_worn_001](https://polyhaven.com/a/concrete_floor_worn_001) | Dimitrios Savva, Rico Cilliers |
| [concrete_pavement](https://polyhaven.com/a/concrete_pavement) | Charlotte Baglioni |
| [leafy_grass](https://polyhaven.com/a/leafy_grass) | Charlotte Baglioni |
| [forrest_ground_01](https://polyhaven.com/a/forrest_ground_01) | Rob Tuytel |
| [dry_ground_01](https://polyhaven.com/a/dry_ground_01) | Rob Tuytel |
| [pavement_06](https://polyhaven.com/a/pavement_06) | Jan Martens |
| [brick_wall_003](https://polyhaven.com/a/brick_wall_003) | Rob Tuytel, Dimitrios Savva |
| [painted_plaster_wall](https://polyhaven.com/a/painted_plaster_wall) | Amal Kumar |
| [clay_roof_tiles_02](https://polyhaven.com/a/clay_roof_tiles_02) | Amal Kumar |
| [corrugated_iron_02](https://polyhaven.com/a/corrugated_iron_02) | Jenelle van Heerden, Sergej Majboroda |
| [brushed_concrete](https://polyhaven.com/a/brushed_concrete) | Dario Barresi, Dimitrios Savva |
| [bark_brown_02](https://polyhaven.com/a/bark_brown_02) | Rob Tuytel |

Persona de base, esqueleto y pesos: [MakeHuman](https://github.com/makehumancommunity/makehuman), datos publicados como **CC0 1.0**. El rostro del personaje principal se ajustó a fotos aportadas por la propia persona; las fotos originales no se incluyen. Los puntos de la cara se midieron con [MediaPipe](https://github.com/google-ai-edge/mediapipe) (Apache 2.0), que no forma parte del juego.

Relieve de los cerros: [Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) (Mapzen/AWS). Incluye datos de SRTM y NASADEM (cortesía de USGS y NASA), y ETOPO1 (NOAA).

Motor: [Three.js](https://threejs.org), licencia MIT. Reducción de mallas de las motos lejanas: [meshoptimizer](https://github.com/zeux/meshoptimizer), licencia MIT. Árboles, postes, vehículos, letreros y shaders: hechos para este proyecto por código.

## Qué es dato real y qué es aproximado

- **Real:** trazado de vías, huella y altura de edificios, nombre y ubicación de negocios, zonas verdes, canchas y su deporte, parqueaderos, porterías, talanqueras, reductores y torres eléctricas.
- **Aproximado:** los datos no traen fachadas, colores, balcones, ventanas ni interiores. El juego los genera por código según el uso, el tamaño y la altura de cada edificio. También son genéricos los puestos de cada parqueadero, el color de las canchas duras, las canecas y los cables entre postes. Un local sin letrero es un edificio comercial del que no hay un negocio confirmado.
- **Vehículos estacionados:** los parqueaderos son reales; qué vehículo hay en cada puesto, su color y su placa son inventados. La aceleración, el frenado y el agarre son valores de juego, no de ficha técnica.
