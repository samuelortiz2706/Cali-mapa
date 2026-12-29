# Fase 1: mapa y negocios

Datos: OpenStreetMap del 2026-12-29 y Overture Maps 2026-12-16.0. Generado por `tools/08_informe.py`.

## Zona

- Límites reales: sur 3.33398, oeste -76.54246, norte 3.40212, este -76.52063 (10.85 km², 7534 × 2425 m).
- El recuadro inicial cortaba unos 234 m por el norte.

## 15 intersecciones

El valor esperado se calcula con geodésica WGS84, sin usar la proyección del juego. Mide que el juego respeta los datos; no mide el error propio de OSM.

| # | Cruce | Lat, lon en OSM | X, Z en el juego (m) | Error (m) |
|--:|---|---|---|--:|
| 1 | Calle 18 × Carrera 125 | 3.3385006, -76.5313683 | -40.93, 3040.83 | 0.0007 |
| 2 | Calle 22 × Carrera 125 | 3.3386370, -76.5278734 | 347.46, 3025.75 | 0.0055 |
| 3 | Calle 18 × Carrera 122 | 3.3431608, -76.5308565 | 15.95, 2525.51 | 0.0055 |
| 4 | Calle 18 × Carrera 118 | 3.3505951, -76.5302708 | 81.04, 1703.44 | 0.0057 |
| 5 | Calle 18 × Carrera 115 | 3.3540779, -76.5302252 | 86.10, 1318.32 | 0.0047 |
| 6 | Calle 18 × Carrera 106A | 3.3611473, -76.5309686 | 3.49, 536.60 | 0.0024 |
| 7 | Calle 15B × Carrera 105 | 3.3640283, -76.5326986 | -188.76, 218.03 | 0.0049 |
| 8 | Avenida Carrera 100 × Calle 16 | 3.3671448, -76.5297575 | 138.08, -126.59 | 0.0027 |
| 9 | Avenida Carrera 100 × Calle 13 | 3.3706262, -76.5372164 | -690.82, -511.56 | 0.0030 |
| 10 | Calle 25 × Carrera 86 | 3.3793305, -76.5253529 | 627.55, -1474.06 | 0.0049 |
| 11 | Calle 13 × Carrera 83 | 3.3825052, -76.5380255 | -780.72, -1825.12 | 0.0036 |
| 12 | Autopista Simón Bolívar × Carrera 80 | 3.3875710, -76.5252838 | 635.22, -2385.28 | 0.0027 |
| 13 | Calle 16 × Carrera 70 | 3.3926574, -76.5280172 | 331.47, -2947.73 | 0.0058 |
| 14 | Calle 16 × Carrera 66 | 3.3974325, -76.5277200 | 364.49, -3475.75 | 0.0021 |
| 15 | Calle 13 × Carrera 66 | 3.3981954, -76.5377663 | -751.91, -3560.11 | 0.0044 |

- Error máximo en los 15: **0.0058 m** (límite: 2 m). En los 11384 nodos de vías: 0.0071 m.
- Orientación: Icesi al sur de La Hacienda y Simón Bolívar al este de la Calle 13, correcto; no hay espejo.

## Ruta La Hacienda – Icesi

Respeta sentidos y giros prohibidos. Cada tramo existe en OSM con nodos consecutivos: 0 huecos.

| Ruta | Juego (m) | Datos (m) | Diferencia (m) | Recorrido |
|---|--:|--:|--:|---|
| La Hacienda → Icesi | 6126.7 | 6126.7 | 0.01 | Calle 15 (127 m), Carrera 69 (240 m), Calle 16 (3387 m), Avenida Cañasgordas (2319 m) |
| Icesi → La Hacienda | 6116.0 | 6116.0 | 0.01 | Avenida Cañasgordas (2322 m), Calle 16 (3265 m), Carrera 70 (235 m), Calle 15 (287 m) |

31 tramos quedan sueltos en el borde porque su conexión está fuera de la zona; en OSM completo sí están conectados.

## Edificios y alturas

Total: 8627 (OSM: 854, Google: 2085, Microsoft: 5688).

| Origen de la altura | Edificios | % |
|---|--:|--:|
| Altura en OSM | 2 | 0.0 |
| Pisos en OSM × 3 m | 117 | 1.4 |
| Modelo satelital de Google (2023) | 6813 | 79.0 |
| **Estimada por tipo y tamaño** | 1695 | 19.6 |

- Los estimados suman 4.5 % del área construida.
- El modelo satelital tampoco es una medición directa: contra 118 edificios con pisos conocidos, el error mediano es de 3.0 m, es decir, un piso.
- 6021 edificios no tienen uso en los datos.

## Negocios y lugares

Total: **2244**. 162 aparecen en OSM y en Overture. 467 están dentro de un centro comercial. En La Hacienda (con sus bordes) hay 86.

| Categoría | OpenStreetMap | Overture | Total |
|---|--:|--:|--:|
| restaurante | 44 | 231 | 275 |
| belleza | 3 | 182 | 185 |
| servicios | 14 | 171 | 185 |
| ropa | 1 | 122 | 123 |
| conjunto residencial | 75 | 40 | 115 |
| comida rapida | 12 | 77 | 89 |
| odontologia | 3 | 81 | 84 |
| consultorio | 1 | 71 | 72 |
| otro | 0 | 72 | 72 |
| hotel | 6 | 62 | 68 |
| deporte | 12 | 55 | 67 |
| tienda | 11 | 56 | 67 |
| hogar | 10 | 53 | 63 |
| cultura | 9 | 52 | 61 |
| gimnasio | 8 | 45 | 53 |
| vehiculos | 10 | 42 | 52 |
| bar | 5 | 45 | 50 |
| educacion | 3 | 47 | 50 |
| cafe | 9 | 36 | 45 |
| universidad | 5 | 37 | 42 |
| iglesia | 8 | 28 | 36 |
| mascotas | 6 | 29 | 35 |
| drogueria | 20 | 14 | 34 |
| parque | 22 | 11 | 33 |
| taller | 5 | 28 | 33 |
| clinica | 16 | 14 | 30 |
| gobierno | 4 | 26 | 30 |
| centro comercial | 12 | 17 | 29 |
| tecnologia | 1 | 28 | 29 |
| supermercado | 18 | 9 | 27 |
| banco | 19 | 5 | 24 |
| colegio | 5 | 11 | 16 |
| papeleria | 3 | 12 | 15 |
| panaderia | 13 | 1 | 14 |
| discoteca | 0 | 11 | 11 |
| gasolinera | 8 | 1 | 9 |
| optica | 0 | 9 | 9 |
| licores | 3 | 5 | 8 |
| cajero | 1 | 2 | 3 |
| lavadero | 1 | 0 | 1 |
| **Total** | **406** | **1838** | **2244** |

Origen dentro de Overture: Meta 1692, Foursquare 58, Microsoft 57, AllThePlaces 19, Uberall 7, DAC 3, PinMeTo 2.

Apartados en `data/negocios_descartados.json`:

| Motivo | Fichas |
|---|--:|
| confianza menor a 0.5 | 1854 |
| duplicado de | 267 |
| la direccion no coincide con el punto | 100 |
| no es un negocio | 6 |
| excluido a mano: no esta en la zona | 5 |
| coordenada generica compartida | 4 |
| excluido a mano: es un barrio y no un negocio | 2 |
| nombre no valido | 1 |
| excluido a mano: duplicado de Centro Comercial Sanandresito del Sur | 1 |
| excluido a mano: es una via y no un negocio | 1 |
| excluido a mano: es una estacion | 1 |

## Lo que falta en los datos

- **Foursquare completo:** exige cuenta y aceptar condiciones. Solo están los 58 que trae Overture.
- **`referencia.png`:** no estaba en la carpeta.
- **Cerrados:** ninguna ficha de la zona viene marcada como cerrada, así que puede haber negocios que ya no existen.
- **Árboles:** 33 árboles y 21 hileras. La zona real tiene muchísimos más.
- **Mobiliario:** postes de luz 0, bancas 1, canecas 0, señales de pare 3.
- **Separadores:** OSM no los dibuja; solo se deducen del espacio entre calzadas.
- **Carriles:** 678 de 1622 tramos vehiculares no los traen y usan un valor por defecto. **Ancho:** 1619 tramos lo llevan calculado.
- **Nombres:** 227 tramos vehiculares sin nombre: 124 son enlaces y 95 son calles residenciales.
- **Lugares sin nombre en OSM:** 221 (deporte 121, parque 46, vehiculos 7…). No llevan letrero.
- **Vía férrea:** en OSM figura abandonada.
- **Casas adosadas:** los contornos de Microsoft suelen unir varias casas en un solo bloque.
- **Relieve:** no se descargó elevación; hace falta para los cerros.
