# karlkrispin.com

Sitio oficial de Karl Krispin, en español, inglés y alemán. Se publica solo con GitHub Pages cada vez que se guarda un cambio en la rama `main` (tarda uno o dos minutos).

## Dónde está cada cosa

| Quiero cambiar… | Archivo |
|---|---|
| Biografía, presentación, cita, cronología, redes, correo de contacto | `data/autor.yml` |
| Libros (añadir uno, sinopsis, portada) | `data/libros.yml` |
| Artículos y ensayos (lista con enlaces) | `data/articulos.yml` |
| Entrevistas, reseñas, videos sobre Karl | `data/prensa.yml` |
| Fotos | `data/fotos.yml` + imagen en `static/img/fotos/` |
| Portadas de libros | imagen en `static/img/portadas/` + `portada:` en `data/libros.yml` |
| Texto completo de un artículo y sus traducciones | `textos/` (ver `textos/_plantilla/LEEME.md`) |
| Menú y textos fijos de la interfaz | `data/sitio.yml` |
| Colores y tipografía | `static/css/estilo.css` (variables al principio) |

Cada archivo `.yml` explica sus campos en las primeras líneas. Todo texto visible lleva sus tres versiones: `es`, `en`, `de`. Si falta una, se muestra la española.

Desde la web de GitHub basta con abrir el archivo, pulsar el lápiz (Edit), cambiar y pulsar «Commit changes». Ojo con la sangría: en YAML los espacios al inicio de la línea importan. Si un texto lleva dos puntos seguidos de espacio (`: `), ponlo entre comillas.

## Probarlo en tu computadora (opcional)

```
pip install pyyaml
python3 build.py
cd _site && python3 -m http.server 8000   # abre http://localhost:8000
```

## Dominio

El archivo `static/CNAME` contiene `karlkrispin.com`. Los pasos de DNS en Namecheap están en `PUBLICAR.md`.
