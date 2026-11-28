# ventax — snapshots versionados por serie Odoo

Repo privado con los **snapshots de los despliegues de VentaX** en `EliAgentLabServer`.
Cada rama que no es `main` es un snapshot **completo e independiente** de un despliegue concreto
(historias no relacionadas a propósito: así cada versión se puede clonar y construir sola).

| Rama | Serie Odoo | Origen en el servidor | Módulos propios | Imagen |
|---|---|---|---|---|
| `29` | 19.0 | `/opt/ventax29/ventax29-server` | 79 | `ghcr.io/joserond0n/ventax:29` |
| `28` | 18.0 | `/opt/ventax28/ventax28-server` | 106 | `ghcr.io/joserond0n/ventax:28` |
| `27` | 17.0 | `/opt/ventax27/ventax27-server` | 361 | `ghcr.io/joserond0n/ventax:27` |
| `26` | 16.0 | `/opt/ventax26/ventax26-server` | 280 | `ghcr.io/joserond0n/ventax:26` |

## Clonar una versión

```bash
git clone -b 29 https://github.com/joserond0n/ventax.git ventax-29
```

## Construir y ejecutar la imagen

```bash
cd ventax-29
docker build -f docker/Dockerfile -t ghcr.io/joserond0n/ventax:29 .
cp docker/.env.example docker/.env          # definir DB_PASSWORD
docker compose -f docker/docker-compose.yml up -d --build
curl -fsS http://127.0.0.1:8069/web/login >/dev/null && echo OK
```

## Qué contiene cada rama

| Ruta | Contenido |
|---|---|
| `addons_custom/` | Módulos propios del proyecto, tal como están en producción |
| `patches/core-vs-upstream.patch` | Diferencia del core de Odoo respecto al commit upstream del `MANIFEST.json` |
| `patches/untracked-core-files.txt` | Archivos del core añadidos a mano |
| `config/odoo.conf.template` | Configuración con los secretos como variables de entorno |
| `docker/` | `Dockerfile`, `docker-compose.yml`, `.env.example`, `requirements.txt` |
| `docs/SNAPSHOT.md` | Alcance, fecha y límites del snapshot |
| `docs/BUILD.md` | Cómo construir y ejecutar la imagen |
| `docs/SECURITY_FINDINGS.md` | Hallazgos de secretos y cómo se neutralizaron |
| `MANIFEST.json` | Serie, commit upstream, huella del parche, tamaño y huecos conocidos |

## Verificación

- **gitleaks** sobre cada árbol: 0 hallazgos antes del commit (los falsos positivos de librerías
  minificadas quedan registrados en `.gitleaksignore`).
- La imagen se construye a partir de la imagen **oficial** `odoo:<serie>` más `addons_custom/`.
- Cada snapshot conserva el parche de core para reproducción byte a byte; la imagen no lo aplica
  (ver el límite conocido en `docs/BUILD.md`).

## Índice general de `/opt`

Este repositorio es una pieza del inventario total: <https://github.com/joserond0n/opt-inventory>.
