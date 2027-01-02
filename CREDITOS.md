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

Personaje principal, peatones, conductores y policías. Persona de base, esqueleto y pesos: [MakeHuman](https://github.com/makehumancommunity/makehuman), datos publicados como **CC0 1.0**. El rostro del personaje principal se ajustó a fotos aportadas por la propia persona; las fotos originales no se incluyen. Los puntos de la cara se midieron con [MediaPipe](https://github.com/google-ai-edge/mediapipe) (Apache 2.0), que no forma parte del juego.

Relieve de los cerros: [Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) (Mapzen/AWS). Incluye datos de SRTM y NASADEM (cortesía de USGS y NASA), y ETOPO1 (NOAA).

Motor: [Three.js](https://threejs.org), licencia MIT. Reducción y compresión de mallas de los vehículos: [meshoptimizer](https://github.com/zeux/meshoptimizer), licencia MIT. Árboles, postes, letreros y shaders: hechos para este proyecto por código.

## Vehículos

Modelos de Sketchfab con licencia [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), obtenidos del catálogo público [Objaverse 1.0](https://huggingface.co/datasets/allenai/objaverse).

| En el juego | Modelo original | Autoría | Archivo en Objaverse |
|---|---|---|---|
| Suzuki Swift | [Suzuki Swift](https://sketchfab.com/3d-models/218c3c0c6afd4d0eb343bd50d8868fd0) | Casacade Models (CasacadeOperations) | `glbs/000-007/218c3c0c6afd4d0eb343bd50d8868fd0.glb` |
| Toyota Prado y patrulla | [land-cruiser](https://sketchfab.com/3d-models/e229be3bc327491fa4d1ef1a3103b21f) | Andrew.Sardone | `glbs/000-133/e229be3bc327491fa4d1ef1a3103b21f.glb` |
| AKT NKD 125: motor, chasis, horquilla, manubrio y cadena | [125cc Naked Motorcycle](https://sketchfab.com/3d-models/c8c2a4c00c464c99969b1fc7503b14d2) (basada en la Yamaha YBR 125) | drydoctoregg | `glbs/000-064/c8c2a4c00c464c99969b1fc7503b14d2.glb` |
| Yamaha Crypton FI: carrocería, motor y ruedas | [Super Cub 125](https://sketchfab.com/3d-models/e7e3055585874a0bb87b45870df2801f) | harish58 | `glbs/000-047/e7e3055585874a0bb87b45870df2801f.glb` |
| Renault Logan | [Renault Logan 2004](https://sketchfab.com/3d-models/e4f9463f6e004b90bb977d12f6375b9c) | Denis Petrushin (goooddenis) | `e4f9463f6e004b90bb977d12f6375b9c.glb` |
| Chevrolet Aveo | [2009_Chevrolet_Aveo](https://sketchfab.com/3d-models/0b2cf39c664043ccbdb5fa0261ae5644) | creativelion | `0b2cf39c664043ccbdb5fa0261ae5644.glb` |
| Duster (emblema Dacia, como el modelo) | [2011 Dacia (Renault) Duster](https://sketchfab.com/3d-models/30bc2e09de66426bb67be72c95fa2476) | razor24 | `30bc2e09de66426bb67be72c95fa2476.glb` |
| Mazda CX-5 | [Mazda CX-5](https://sketchfab.com/3d-models/0ca0354c7b2a41bbb84c835ff046e8e5) | tnnv | `0ca0354c7b2a41bbb84c835ff046e8e5.glb` |
| Kia Sportage | [Kia Sportage (SL 2011-2014)](https://sketchfab.com/3d-models/f15205a444fb42f7a2ebf6765a36026a) | farhad.Guli | `f15205a444fb42f7a2ebf6765a36026a.glb` |
| Hyundai Tucson | [2015 Hyundai Tucson](https://sketchfab.com/3d-models/7674a3bd168a451daf73fc0a33d39589) | razor24 | `7674a3bd168a451daf73fc0a33d39589.glb` |
| Bajaj Pulsar 135 LS | [pulsar 135 ls](https://sketchfab.com/3d-models/36d04d99171e4d59b540c25d8650dbd5) | EmanuelRestrepoVelez (e-restrepo1114) | `36d04d99171e4d59b540c25d8650dbd5.glb` |

**Cambios hechos:** se llevaron a medida real, se separaron en piezas, se redujeron, se recolorearon y se les cambiaron las placas de origen por placas inventadas. Conservan sus emblemas: las marcas son de sus dueños y aquí no indican respaldo ni relación. El Aveo se ajustó a su altura real y la CX-5, cuyo modelo no trae interior, lleva vidrios oscuros. A la Super Cub se le corrigió la proporción a lo largo y se le cambió el sillín. El tanque, el sillín, las ruedas, el exhosto, la farola, los espejos, la pantalla y la placa de la NKD son propios, hechos por código a partir de fotos de la moto real. Los autores no respaldan este proyecto. Los archivos originales no se incluyen en el repositorio: se guardan como `data/raw/modelos/<nombre>/<nombre>.glb` (swift, prado, ybr, cub, logan, aveo, duster, cx5, sportage, tucson, pulsar) y se convierten con `node tools/19_vehiculos.mjs`.

## Fotos de referencia de fachadas

Fotos de Wikimedia Commons con licencia abierta. Se usaron para mirar formas, materiales y colores; ninguna foto va dentro del juego. No se usó Google Maps.

El estilo general de los barrios (colores, tejas, rejas, setos, zócalos, garajes) está inspirado en recorridos a ojo por Google Street View, imágenes de 2019 en su mayoría. No se guardó, copió ni calcó ninguna imagen, y no se anotaron datos de ningún edificio, salvo los dos sitios que siguen. El espacio de cada antejardín sale del mapa abierto; la reja, el color y el garaje de cada casa son aproximados y no corresponden a la casa real.

La unidad El Parque y el edificio de Smart Fit y Dollarcity se modelaron por código a partir de dos capturas de Google Street View que aportó el autor del proyecto, usadas como referencia de formas, medidas aproximadas, colores y textos. Las capturas no se incluyen en el repositorio ni en el juego, y ninguna textura sale de ellas. Los nombres se escribieron con letra común, sin copiar los logotipos; las marcas son de sus dueños.

La cuadrícula 0,0 (Calle 16 a Cañaverales, Carrera 66 a Carrera 68) se modeló por código mirando las vistas de calle más recientes de Google Street View como inspiración: Calle 18, Carrera 66 y Carrera 68 de julio de 2019; Calle 16 entre diciembre de 2018 y diciembre de 2022; y algunas vistas de usuarios de 2026. No se descargó ni se incluyó ninguna imagen, y ninguna textura sale de ellas. Los estilos y medidas a ojo están escritos en `tools/18_cuadra_00.py`.

| Edificio | Foto | Autoría | Licencia |
|---|---|---|---|
| Coliseo Alberto León Betancur | [Coliseo UV 3.JPG](https://commons.wikimedia.org/wiki/File%3AColiseo_UV_3.JPG) | Sahaquiel9102 | CC BY-SA 3.0 |
| Coliseo Alberto León Betancur | [Coliseo UV 6.JPG](https://commons.wikimedia.org/wiki/File%3AColiseo_UV_6.JPG) | Sahaquiel9102 | CC BY-SA 3.0 |
| Biblioteca Mario Carvajal | [Biblioteca Mario Carvajal.jpg](https://commons.wikimedia.org/wiki/File%3ABiblioteca_Mario_Carvajal.jpg) | Sahaquiel9102 | CC BY-SA 4.0 |
| Herbario CUVC | [CUVC 1.jpg](https://commons.wikimedia.org/wiki/File%3ACUVC_1.jpg) | Sahaquiel9102 | CC BY-SA 3.0 |
| Herbario CUVC | [CUVC 2.jpg](https://commons.wikimedia.org/wiki/File%3ACUVC_2.jpg) | Sahaquiel9102 | CC BY-SA 3.0 |
| Auditorio 5 | [Auditorio 5.jpg](https://commons.wikimedia.org/wiki/File%3AAuditorio_5.jpg) | Johano Kintero Sanktakruc | CC BY-SA 3.0 |
| Centro Deportivo Universitario | [Sede CDU 02.JPG](https://commons.wikimedia.org/wiki/File%3ASede_CDU_02.JPG) | Akire gatuna | CC BY-SA 4.0 |
| Bloques de apartamentos en ladrillo (vigas de concreto a la vista) | [Conjunto Residencias Asturias.jpg](https://commons.wikimedia.org/wiki/File:Conjunto_Residencias_Asturias.jpg) | Mfrancoavellaneda | CC BY-SA 4.0 |

## Qué es dato real y qué es aproximado

- **Real:** trazado de vías, huella y altura de edificios, nombre y ubicación de negocios, zonas verdes, canchas y su deporte, parqueaderos, porterías, talanqueras, reductores y torres eléctricas.
- **Aproximado:** los datos no traen fachadas, colores, balcones, ventanas ni interiores. El juego los genera por código según el uso, el tamaño y la altura de cada edificio, salvo los edificios de la tabla anterior, que siguen una foto real. También son genéricos los puestos de cada parqueadero, el color de las canchas duras, las canecas y los cables entre postes. Un local sin letrero es un edificio comercial del que no hay un negocio confirmado.
- **El Parque y Smart Fit:** el frente sigue las capturas de referencia; las medidas se estimaron a ojo. Los costados y la parte de atrás no se ven en ellas y son aproximados. Los ocho bloques de El Parque se unificaron en cuatro pisos, como los que se ven.
- **Cuadrícula 0,0:** la planta de los edificios sale de los datos abiertos; pisos, colores, balcones, cerramientos, portones y letreros son aproximados, hechos a ojo. Dos torres de ladrillo de la Calle 18 y el salón comunal de Prados de Mallorca no están en los datos abiertos: su ubicación y su planta se estimaron cruzando vistas. Tampoco están la torre y la portería de Portales del Viento (Calle 18 # 66-67), la hilera de bloques sobre la Calle 16, el ala occidental de Prados de Mallorca ni la portería de Cañaverales: su planta se estimó mirando la vista aérea actual de Google, con un error de alrededor de un metro. De ahí salen también, a ojo, las piscinas, los parqueaderos cubiertos, los techos de teja, las canchas y la posición aproximada del arbolado (cada árbol en particular es supuesto). Las torres de ladrillo son El Parque II (Calle 18 # 66-55): el nombre y la dirección se leen en su portería. Su parqueadero elevado mide unos 45 × 39,5 m, medidos a ojo en la vista aérea actual; la altura de la placa (1,65 m), la rampa, la escalera y el sitio exacto de los juegos del parque son estimados. Los datos abiertos ponían la portería sobre el callejón peatonal que une la Calle 18 con Smart Fit; en la calle está al norte de la entrada de carros, y ahí se dejó. Las fachadas que no dan a la calle son supuestas. Se quitaron algunos volúmenes de los datos que en realidad son cobertizos o una piscina, y las casetas de menos de 3 m que los datos ponían sobre el andén de la Carrera 66, donde solo hay reja.
- **Rejas de la cuadrícula 0,0:** el tipo de cerramiento de cada frente (reja negra, seto con reja, ladrillo con reja, muro azul, muro blanco, reja café, lámina) se hizo mirando Street View; la línea exacta y las alturas son a ojo. Los linderos que no se ven desde la calle (entre Portón de Asturias, Prados de Mallorca y Prados de Zaragoza; entre Bosques de la Hacienda y Torremolinos; el fondo de El Parque, Portales del Viento, las casas blancas y Cañaverales) son **estimados** y están marcados con `est=1` en `tools/18_cuadra_00.py`. Torremolinos (norte), Cañaverales y las casas blancas (oriente) siguen fuera de la cuadrícula: ese tramo queda abierto hasta hacer la vecina.
- **Hacienda Real y la clínica sobre la Calle 25:** la tercera torre y su piso de locales no están en los datos abiertos; su planta se estimó en la vista aérea de Google y su fachada en vistas de calle de octubre de 2026, sin guardar ni incluir imágenes. Los nombres StartFit, Kuty e IPUC se leyeron en los letreros de esas vistas; los demás locales van sin nombre. La obra junto a la clínica se ve solo en parte desde la calle: su posición, tamaño y cuatro pisos son **aproximados**. Las casetas y contenedores siguen la vista aérea. Los árboles siguen la zona arbolada, no cada árbol real.
- **Vehículos estacionados:** los parqueaderos son reales; qué vehículo hay en cada puesto, su color y su placa son inventados. La aceleración, el frenado y el agarre son valores de juego, no de ficha técnica.
- **Puentes:** los datos dicen qué vías son puente, pero no su altura. La altura se calcula: 5,4 m libres donde cruzan otra vía. Las columnas y escaleras se ponen por código.
- **Objetos corridos:** los semáforos, paraderos y torres eléctricas que el dato dejaba sobre la calzada se corren al sitio libre más cercano. Tres paraderos sin espacio libre no se dibujan.
- **Yamaha Crypton FI:** parte de la malla de una Honda Super Cub 125, de la misma clase; no es la forma exacta de la Crypton.
- **Pistola y pintura de la patrulla:** diseño propio, sin copiar una marca.

## Animaciones

Caminar y correr se animaron por código en `juego/src/pasos.ts`. Los ángulos de cada pose se midieron a ojo sobre dos videos de referencia; no se descargó ni se incluyó ningún cuadro ni archivo de animación de ellos:

- Correr: "Best Run Cycle Reference for Animation", de Önay Günkut (YouTube).
- Caminar: "Walk Cycle Animation Reference | Athletic Male", de Endless Reference (YouTube).
