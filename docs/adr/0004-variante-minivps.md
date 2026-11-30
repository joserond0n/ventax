# ADR-0004 — Variante «mini-VPS» (sshd + ufw + nginx) sobre la imagen 28

- **Estado:** experimental, en rama `feat/minivps-ssh`. **No** se publica como imagen de producción.
- **Fecha:** 2026-11-30
- **Contexto:** el propietario quiere poder entrar por SSH al contenedor, manejar reglas con un
  `ufw` interno, publicar nginx en 80/443 e instalar paquetes en el futuro (opción A de tres).

## Decisión

Imagen derivada `FROM ghcr.io/joserond0n/ventax:28` (`docker/Dockerfile.minivps`) que añade
`openssh-server`, `nginx`, `ufw` + `iptables`/`nftables`, `openssl` y `supervisor` como init.
Un solo contenedor con tres programas supervisados: `sshd`, `nginx` (proxy a Odoo 9800 y websocket
8078) y `odoo` (uid 999, con el entrypoint original de la imagen base).

Publicación: **2222→22**, **80→80**, **443→443**. Odoo (9800) y el websocket (8078) **no se
publican**: solo se alcanzan desde dentro del contenedor y la red de compose.

**SSH root directo (`PermitRootLogin yes`) por decisión del propietario**, con entrada por clave
pública **y por contraseña**. Publicado en el **host como 9809 → 22 interno**.

La contraseña de root **no se versiona**: vive en el `.env` (modo 600, ignorado por git) como
`ROOT_PASSWORD`, y solo se aplica si `SSH_ALLOW_PASSWORD=1`; en ese caso el entrypoint ejecuta
`chpasswd` y escribe `/etc/ssh/sshd_config.d/05-runtime.conf`, que sshd evalúa **antes** que
`10-minivps.conf` (sshd usa el primer valor que encuentra). Con `SSH_ALLOW_PASSWORD=0`
—el valor por defecto— la contraseña queda inerte y solo entra la clave.

**Riesgo declarado:** con contraseña activa y el puerto en `0.0.0.0`, sshd queda expuesto a fuerza
bruta. Mitigación pendiente si se mantiene: `fail2ban` en el contenedor, puerto no estándar (ya:
9809), y restringir el origen en el host. La contraseña solo se cambia en el `.env` + `docker compose
up -d --force-recreate`.

Imagen publicada aparte como **`ghcr.io/joserond0n/ventax:28-minivps`** (workflow `minivps`),
construida `FROM ghcr.io/joserond0n/ventax:28` — nunca reconstruye la de producción.

## Coste de seguridad asumido (excepción registrada)

| Control de la imagen de producción | En esta variante |
|---|---|
| `cap_drop: [ALL]` | **eliminado**; se necesitan `NET_ADMIN` y `NET_RAW` para ufw/nftables |
| usuario no root (`uid 999`) | PID 1 y supervisord corren como **root** (los programas bajan privilegios: Odoo sigue como 999) |
| superficie expuesta | se añade **sshd en 2222** (solo clave pública, sin contraseñas, sin root interactivo) |
| inmutabilidad | **se pierde**: lo instalado por SSH vive en la capa escribible y desaparece al recrear |

## Medido en el laboratorio (2026-11-30)

| Prueba | Resultado |
|---|---|
| Build de la variante sobre la imagen publicada | **47 s** · 3,81 GB (base 3,73 GB) |
| Programas supervisados | `sshd`, `nginx`, `odoo` **RUNNING** |
| SSH con clave (`-p 2222 root@…`) | **OK** · `uid=0` · `nginx 1.22.1` · `apt 2.6.2` · Debian 12 |
| `ufw` interno | **active** · `22,80,443 ALLOW IN` · 33 reglas nftables cargadas |
| **Enforcement de ufw** | con `443` en DENY: `https /web/health -> 000` (bloqueado) y `http -> 200`; restaurado → `200` |
| nginx 80 | `301` → `https://…` |
| nginx 443 (autofirmado) | `/web/login` **200** · `<title>VentaX</title>` · `/web/health` **200** |
| Cabeceras añadidas | `content-security-policy`, `x-frame-options`, `x-content-type-options`, `referrer-policy` |
| `dbfilter = ^%h` a través de nginx | `Host: localhost` → 200 · `Host: 127.0.0.1` → 303 |
| Instalar paquete por SSH | `apt-get install htop` → `htop 3.2.2` en `/usr/bin/htop` (1 fichero en la capa del contenedor) |
| Reinicio del contenedor | los 3 programas vuelven solos, ufw reactivado, HTTPS **200** |
| Consumo | Odoo **308 MB**/4 GiB · PostgreSQL **63 MB**/1 GiB · CPU ~0 % |
| `sshd -T` con la configuración por defecto | `permitrootlogin yes` · `passwordauthentication no` · `pubkeyauthentication yes` · `authorizedkeysfile /etc/ssh/authorized_keys/%u` |
| Entrada como root con clave | `root` · `total_control_ok` |
| Con `SSH_ALLOW_PASSWORD=1` + `ROOT_PASSWORD` | `passwordauthentication yes` y log `SSH con contraseña ACTIVADO` |
| Login root **por contraseña** en el host `9809` | `password_login_ok` · `id -un` = `root` |
| Contraseña incorrecta | `Permission denied (publickey,password,keyboard-interactive)` |
| Clave pública tras activar contraseña | sigue entrando: `key_login_ok: root` |
| Trampa medida: rotar `DB_PASSWORD` con volumen existente | Odoo entra en bucle (`STARTING`) porque el volumen conserva la clave vieja → `ALTER USER odoo WITH PASSWORD …` en el contenedor de BD |

## Qué controla y qué NO controla el `ufw` interno

- **Sí**: filtra el tráfico que entra al netns del contenedor (medido con la prueba del 443).
- **No**: decide qué publica Docker en el host. El `DNAT` se aplica en el host antes de las reglas
  internas, y Docker se salta `ufw` del host salvo que se use la cadena `DOCKER-USER`. La exposición
  real se gobierna en el `compose` (qué puertos se publican) y en el host.

## Trampas encontradas al probarlo

- **Instalar módulos en el contenedor en marcha**: `--stop-after-init` intenta bindear el 9800 que ya
  ocupa el servidor supervisado → `OSError: [Errno 98] Address already in use`. Hay que pasar
  `--http-port=19899` (o el que esté libre).
- **`ufw insert 1 deny …` no cambia el orden** si ya existe una regla con ese puerto: responde
  `Skipping inserting existing rule`. Para probar el bloqueo hay que quitar el `allow` y añadir el `deny`.
- **Sin claves en `/etc/ssh/authorized_keys`** el contenedor arranca igual y sshd escucha, pero nadie
  entra: el entrypoint lo avisa en el log en lugar de fallar.
- **Certificado autofirmado** generado en el arranque (`TLS_CN`); para producción se monta uno real en
  `/etc/nginx/tls/`.

## Consecuencias

- Esta variante **no debe publicarse en GHCR como `:28`**: la etiqueta de producción sigue siendo la
  imagen inmutable sin sshd ni root. Si se adopta, se publicaría como `:28-minivps`.
- Para producción real, las mitigaciones mínimas serían: usuario con `sudo` en vez de root directo,
  `fail2ban`, `PermitRootLogin no`, `read_only` con volúmenes explícitos y `no-new-privileges` (ya está).
- Alternativa recomendada si solo se busca TLS + cabeceras: ADR pendiente de la opción B (sidecars),
  que consigue lo mismo sin abrir un sshd ni perder `cap_drop: ALL`.
