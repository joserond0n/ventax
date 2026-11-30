# ADR-0005 — Variante Ubuntu 24.04 + systemd + acme.sh (Let's Encrypt)

- **Estado:** experimental (rama `feat/minivps-ubuntu-systemd`). **No** sustituye a la imagen de producción.
- **Fecha:** 2026-11-30
- **Origen:** el propietario pide `systemctl` real, base Ubuntu, certificados por Let's Encrypt y
  compatibilidad ARM.

## Decisión

Imagen nueva (no derivada) desde **`ubuntu:24.04`** en dos etapas:

```
etapa 1  python3.12 + venv → requirements del core + de los módulos propios
etapa 2  ubuntu:24.04 + systemd + nginx + openssh-server + cron + ufw + acme.sh
         árbol completo: /opt/odoo, /opt/addons, /opt/addons-custom
         unidades: odoo.service, nginx.service, ssh.service, cron.service
         TZ=America/Santo_Domingo (localtime + /etc/timezone + timedatectl)
```

Publicada como `ghcr.io/joserond0n/ventax:28-systemd`, con entrada `platforms` en el workflow para
construir `linux/arm64` (ver «ARM» abajo).

## Coste de seguridad (excepción registrada)

| Control | Producción (`:28`) | Esta variante |
|---|---|---|
| PID 1 | `tini` | **`/sbin/init` (systemd)** |
| cgroups | aislados | **`cgroup: host`** + `/sys/fs/cgroup:rw` |
| capacidades | `cap_drop: ALL` | `SYS_ADMIN`, `NET_ADMIN`, `NET_RAW`, `SYS_TIME` + `seccomp:unconfined` |
| sshd | no existe | **existe**, root con clave y contraseña opcional |

`systemctl` no funciona sin eso: systemd necesita su propio cgroup namespace raíz y acceso al bus.
Es el precio exacto de tener `systemctl` dentro de un contenedor, no una elección estética.

## Lo que NO se puede hacer dentro del contenedor (y por qué)

1. **`apt-mark hold linux-image-generic linux-headers-generic linux-generic`** — inútil aquí: el
   contenedor **no tiene kernel**; usa el del host Hyper-V. Esos paquetes ni existen en la imagen.
   Donde sí aplica es en la VM/hipervisor. No se incluye.
2. **`vncserver -localhost no :1`** — no hay servidor VNC instalado. Añadirlo implica escritorio +
   VNC, ~600 MB y una superficie de ataque nueva. Queda comentado en el cron hasta que lo pidas.
3. **`certbot renew`** — `certbot` no está instalado; el gestor de certificados es **acme.sh**. La
   línea queda comentada para no dejar un cron que falla en silencio.
4. **Let's Encrypt sin dominio público** — `acme.sh` no puede validar HTTP-01 contra una IP privada
   ni contra `ventax.local`. Por eso hay `SSL_MODE`:
   - `selfsigned` (defecto): funciona ya, sin dominio.
   - `acme` + `SSL_DOMAIN` + `ACME_MODE=webroot|standalone`: emisión real **cuando el dominio
     resuelva al servidor y el 80 sea alcanzable desde Internet**.
   - `acme` + `ACME_MODE=dns`: válido sin exponer el 80, requiere credenciales del proveedor DNS.
   - `existing`: montar certificados propios en `/etc/nginx/tls/`.
   Si la emisión falla, el arranque **no se rompe**: se cae a autofirmado y se registra el motivo.

## Webmin (panel de administración)

Instalado con el script oficial del propietario (`webmin-setup-repo.sh -f` + `apt install webmin`)
durante el **build**, con el puerto **10000 publicado** (`0.0.0.0:10000`) y abierto en el `ufw` interno.

Detalle técnico medido: el postinst **no crea unidad de systemd** cuando se instala sin systemd
activo (solo deja `/etc/init.d/webmin`), así que la imagen aporta `docker/systemd/webmin.service`
(`Type=forking`, `PIDFile=/var/webmin/miniserv.pid`, `ExecStart=/etc/init.d/webmin start`) y la
habilita con un symlink en `multi-user.target.wants`.

`webmin.service` arranca `miniserv.pl` (root) y autentica contra `/etc/shadow`, así que el acceso es
**root + `ROOT_PASSWORD`**. Verificado: `session_login.cgi` → **302** y sesión autenticada con
`<title>Webmin</title>`, «Ubuntu Linux» y «Webmin version».

### Riesgo declarado (el más alto de todo el proyecto)

1. **Webmin en un contenedor `privileged` equivale a root sobre el host**: el contenedor comparte
   kernel y accede a `/sys`, dispositivos y cgroups del hipervisor. Un fallo en Webmin (histórico de
   CVE críticos, p. ej. CVE-2019-15107 en `password_change.cgi`) no se queda dentro del contenedor.
2. **Panel + contraseña en `0.0.0.0:10000`**: fuerza bruta y superficie de administración expuesta.
3. Mitigaciones recomendadas, ninguna aplicada aún por decisión del propietario:
   `WEBMIN_BIND=127.0.0.1` y túnel SSH; `ufw` limitando el origen a la LAN; `fail2ban`;
   actualizar Webmin con cada release; y no usarlo como vía de administración del host.

El puerto **10000 estaba libre** en el laboratorio (medido). Si vuelve Webmin/Virtualmin al host,
habrá conflicto y hay que cambiar `WEBMIN_PORT`.

## ARM

`QEMU` + `buildx` ya están en el workflow (`platforms: linux/amd64,linux/arm64`). Consecuencia real:
en ARM el stack Python (lxml, gevent, psycopg2, python-ldap) **se compila en emulación**, así que el
build completo puede tardar horas. Recomendación: `INSTALL_EXTRA_REQUIREMENTS=0` para ARM bajo QEMU,
o construir en un runner ARM nativo. El laboratorio **no** tiene `binfmt_misc` para arm64 (medido), así
que la prueba ARM solo puede hacerse en CI o en hardware ARM.

## Sustituciones de paquetes en Noble (medidas)

`libpng16-16`, `libssl3`, `libmagic1` y `libevent-2.1-7` **no existen** en Ubuntu 24.04: la transición
`t64` los renombra a `libpng16-16t64`, `libssl3t64`, `libmagic1t64`, `libevent-2.1-7t64`. Sin ese
ajuste el `apt-get install` aborta el build.
