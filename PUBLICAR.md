# Cómo poner karlkrispin.com en línea

## 1. Crear el repositorio en GitHub
1. Entra en https://github.com/new
2. Nombre: `karlkrispin` · Público · **sin** README, sin .gitignore, sin licencia (vacío).
3. Pulsa «Create repository».
4. Dale acceso a Claude: https://github.com/apps/claude/installations/select_target → tu cuenta → añade `karlkrispin` a los repositorios permitidos. Así Claude sube el sitio y lo mantiene.
   (Alternativa manual: en el repositorio vacío, «uploading an existing file», arrastra todo el contenido del zip descomprimido, incluida la carpeta `.github`, y «Commit changes».)

## 2. Activar GitHub Pages
1. En el repositorio: Settings → Pages.
2. En «Build and deployment» → Source: **GitHub Actions**.
3. En «Custom domain» escribe `karlkrispin.com` y pulsa Save.
4. Cuando el DNS ya funcione (paso 3), marca **Enforce HTTPS**.

## 3. DNS en Namecheap
Domain List → karlkrispin.com → Manage → Advanced DNS. Borra los registros que trae por defecto (el «URL Redirect» y el CNAME de `www` a parkingpage) y crea:

| Tipo | Host | Valor |
|---|---|---|
| A Record | @ | 185.199.108.153 |
| A Record | @ | 185.199.109.153 |
| A Record | @ | 185.199.110.153 |
| A Record | @ | 185.199.111.153 |
| CNAME Record | www | luisc393.github.io. |

TTL: Automatic. Los cambios tardan de minutos a unas horas.

## 4. Comprobar
- https://karlkrispin.com (español), /en/ (inglés), /de/ (alemán).
- En Settings → Pages debe aparecer «Your site is live at https://karlkrispin.com».
