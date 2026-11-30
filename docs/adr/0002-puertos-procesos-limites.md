# ADR-0002 — Puertos, multiproceso y límites del `.conf` del propietario

- **Estado:** aceptado
- **Fecha:** 2026-11-29

## Decisión

El `.conf` de la imagen es el del propietario, literal. Solo se añadieron tres claves
imprescindibles dentro del contenedor: `[options]` (cabecera INI), `addons_path`, `data_dir`.

| Clave | Valor | Efecto verificado |
|---|---|---|
| `http_interface` | `0.0.0.0` | escucha en todas las interfaces del contenedor |
| `http_port` | `9800` | healthcheck y mapeo de puertos usan 9800 |
| `gevent_port` | `8078` | websocket/longpolling, publicado en el compose |
| `workers` | `4` | 4 procesos HTTP + cron |
| `limit_memory_hard` | 2684354560 (2,5 GiB) | techo por proceso |
| `limit_time_cpu` / `real` | 60 / 120 s | corte de peticiones lentas |
| `dbfilter` | `^%h` | selección de BD por hostname (modo reseller) |
| `proxy_mode` | `True` | respeta `X-Forwarded-*` detrás de proxy |
| `admin_passwd` | fijo del propietario | contraseña maestra de gestión de BD |
| `db_maxcon` | `1` | **clave no reconocida** (la válida es `db_maxconn`): queda inerte, sin aviso en el log |

## Consecuencias y riesgos (declarados, no silenciados)

1. **`dbfilter = ^%h` exige Host válido.** Si se entra por IP, el filtro no casa con ninguna BD y
   Odoo responde «base de datos no encontrada». Para pruebas hay que usar un nombre de BD igual al
   Host (`curl -H "Host: localhost"`), que es exactamente el modelo reseller pedido.
2. **`db_maxcon` es un typo y Odoo 18 no avisa.** Medido dentro del contenedor:
   `config['db_maxcon'] = 1` (inerte) y `config['db_maxconn'] = 64` (valor efectivo por defecto).
   No aparece ningún `Unknown configuration key` en el log de arranque ni de instalación: el fallo
   es **silencioso**. Se deja tal cual porque es la configuración del propietario; la corrección
   (`db_maxconn`) es de una línea y se aplica cuando él lo autorice.
3. **`workers = 4` + `limit_memory_hard` 2,5 GiB** no caben en los 2 GiB que traía el compose
   anterior: el contenedor necesita ~3,5–4 GiB o el OOM killer de cgroup mata procesos antes de que
   Odoo aplique su propio límite. Por eso `mem_limit: 4g` y `cpus: "2.0"`.
4. **`admin_passwd` dentro de la imagen = credencial versionada.** Con `list_db` sin definir
   (comentado en el `.conf`, luego **True** por defecto), `/web/database/manager` permite listar,
   crear, respaldar y **borrar** bases con esa contraseña. Mitigaciones listas, pendientes de su
   autorización: `list_db = False` en el `.conf` (recomendado) y rotar `admin_passwd` a un valor
   inyectado por entorno en lugar de fijarlo en el repositorio.
5. `limit_time_real_cron = -1` y `max_cron_threads = 2`: los crons no se cortan por tiempo. Vigilar
   procesos de importación largos en el runbook.
