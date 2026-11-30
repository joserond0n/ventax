# ADR-0006 — fail2ban en los puertos con contraseña (9809 SSH, 10000 Webmin)

- **Estado:** aceptado e implementado en la variante `:28-systemd`
- **Fecha:** 2026-11-30
- **Decisión del propietario:** bloquear tras **más de 5 intentos** con contraseña incorrecta en los
  puertos que tienen autenticación por contraseña.

## Configuración

`/etc/fail2ban/jail.local` → `maxretry = 5`, `findtime = 600`, `bantime = 3600`,
`ignoreip = 127.0.0.1/8 ::1`.

| Jaula | Puerto interno | Fuente de logs | Filtro |
|---|---|---|---|
| `sshd` | 22 (publicado como **9809**) | journal de systemd (`backend = systemd`) | de serie |
| `webmin-auth` | **10000** | `/var/webmin/miniserv.log` | propio: `webmin-401` |

Acción de baneo: **`nftables`** (valor por defecto de fail2ban en Ubuntu 24.04).

## Cuatro fallos reales encontrados hasta que funcionó

1. **`fail2ban-client -t` no puede validar en el build**: la jaula `sshd` usa el journal de systemd,
   que no existe durante la construcción. Se sustituye por `fail2ban-regex` contra una línea de log
   real (valida el filtro, no el daemon).
2. **Faltaba `python3-systemd`**: sin el binding, el backend `systemd` no lee el journal (y el paquete
   no lo instala por ser *Recommends*). Añadido a la lista de apt.
3. **`Have not found any log file for webmin-auth jail`**: Webmin crea `miniserv.log` después de
   fail2ban. El entrypoint hace `touch` del fichero antes de ceder el PID 1.
4. **El ban se registraba pero NO se aplicaba** (`nft: not found`): la acción `nftables` necesita el
   binario `nft`, que no estaba instalado. Con él, el bloqueo es real.

Además, el primer regex del filtro **no coincidía** (`0 matched`): anclar el formato de fecha entre
corchetes tras `<HOST>` fallaba. El filtro actual, validado con `fail2ban-regex`:

```
failregex = ^<HOST> .*"POST /session_login\.cgi[^"]*" (401|403)\b
            ^<HOST> .*POST /session_login\.cgi\?[^ ]* (401|403)\b
```

**Por qué incluye 403 y no solo 401:** Webmin responde 401 a credenciales incorrectas, pero tras
varios fallos empieza a devolver **403** (su propio freno). Con el filtro limitado a 401, la jaula se
quedaba en 4 fallos y nunca alcanzaba los 5 (medido). Contando ambos, el umbral se cumple.

## Evidencia (EliAgentLabServer, imagen `:28-systemd`)

Script reproducible: `docker/systemd/test-fail2ban.sh`.

| Prueba | Resultado |
|---|---|
| Jaulas activas | `sshd`, `webmin-auth` |
| SSH: 6 contraseñas incorrectas en 9809 | `Currently banned: 1` · `Banned IP list: 172.21.0.1` |
| SSH: conexión posterior **con clave válida** | **rechazada** (`Connection closed`) → el ban se aplica |
| Webmin: 6 contraseñas incorrectas en 10000 | `Currently banned: 1` · `Banned IP list: 172.21.0.1` |
| Webmin: petición posterior | **000** (bloqueada) / 403 (freno propio de Webmin) |
| Desbloqueo manual | `fail2ban-client set <jail> unbanip <ip>` → `Currently banned: 0` |

## Consecuencias y límites

- El `bantime` es de 1 hora: suficiente contra bots, insuficiente contra un atacante paciente. El
  foco es que no puedan pasar de 5 intentos seguidos.
- `ignoreip` excluye localhost: **las pruebas desde el propio host cuentan como IP externa**
  (`172.21.0.1`, el gateway del bridge), por eso el script debe desbanear al terminar.
- fail2ban vive en el mismo contenedor que los servicios: si el contenedor se recrea, los baneos en
  curso se pierden (no hay persistencia en `fail2ban.sqlite3`). Es aceptable para un panel de
  administración; si se quiere persistir, montar un volumen en `/var/lib/fail2ban`.
- Esta protección **no sustituye** a la mitigación de exposición: el 10000 y el 9809 en `0.0.0.0`
  siguen siendo superficie pública.
