# Generador de planos desde KMZ

Página web que convierte un polígono KMZ/KML en un plano topográfico a escala, sobre la plantilla de la empresa (marco, leyenda y cuadro de título).

- **PDF** vectorial a tamaño real (A0, A1, A2, A3 o personalizado), con grilla UTM de 10 cm y grosores de impresión de la plantilla original.
- **Script de AutoCAD** (.scr): dibuja en el Model el polígono, la grilla y las coordenadas en UTM reales, en las capas de la plantilla, y arma el layout "Layout1" con todas las láminas, cada una con su plantilla y su ventana bloqueada a la escala elegida.
- Si el polígono no entra en una hoja, lo divide en láminas que siguen su forma y no se superponen.

Distrito, provincia y departamento se completan solos con los límites distritales del INEI (tomados de [juaneladio/peru-geojson](https://github.com/juaneladio/peru-geojson) y compactados con `fuente/ubigeo.py`); siguen siendo editables.

Todo se calcula en el navegador: el KMZ no se sube a ningún servidor.

## Uso

Abre `index.html` (o la página de GitHub Pages del repositorio), sube el KMZ, elige escala y hoja, completa el cuadro de título y descarga. Imprime el PDF al 100 %, sin "ajustar a la página".

## Fuente

`index.html` se genera desde `fuente/src.html` reemplazando `__TPL__` por `fuente/template.json` y `__HERSHEY__` por `fuente/hershey.json` (JSON minificado, con `<` escrito como `<`). `fuente/build.py` extrae la plantilla del PDF original.

La fuente de trazo es Hershey Sans 1-stroke. The Hershey Fonts were originally created by Dr. A. V. Hershey while working at the U. S. National Bureau of Standards.
