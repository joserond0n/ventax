# ADR-0007 — Certificados Let's Encrypt: HTTP-01 prioritario, DNS-01 alternativo, modo manual

- **Estado:** aceptado e implementado en `:28-systemd`
- **Fecha:** 2026-11-30
- **Requisito del propietario:** poder pedir **varios certificados** cuando haga falta — por nginx,
  acme.sh o **manualmente** — y validar **por HTTP-01 como método prioritario**, porque no exige
  credenciales de la API DNS ni permite que un script externo edite la zona.

## Método prioritario: HTTP-01 (webroot)

`SSL_MODE=http` es el valor por defecto. Let's Encrypt descarga
`http://<dominio>/.well-known/acme-challenge/<token>` desde `/var/www/html` y **nunca toca la zona
DNS**. No hay token de proveedor que custodiar, y por tanto no existe el riesgo de una credencial con
permiso de escritura sobre el DNS.

Requisitos, que son también su límite: el dominio debe resolver a este servidor y **el puerto 80 tiene
que ser alcanzable desde Internet** durante la validación. No admite comodines.

## Método alternativo: DNS-01

Se usa cuando no hay 80 público, cuando el dominio aún no apunta al servidor, o cuando se necesita
`*.dominio.com`. Exige un token de API del proveedor (persistente), con el riesgo asociado.

## Por qué existía DNS-01

HTTP-01 exige que el puerto 80 del dominio sea alcanzable desde Internet y que ese dominio apunte al
servidor. DNS-01 valida publicando un registro TXT y **no necesita abrir nada**, así que:

- se pueden emitir certificados para dominios que aún no apuntan al servidor,
- se puede emitir **wildcard** (`*.dominio.com`), imposible con HTTP-01,
- no hay que exponer el 80 para validar.

A cambio, hace falta un **token de API del proveedor DNS** (Cloudflare, Route53, Azure, GoDaddy…).

## Tres caminos, todos soportados

| Camino | Comando | Cuándo |
|---|---|---|
| **DNS-01 automático** | `./scripts/cert.sh issue <dominio> [--wildcard]` | lo normal: Let's Encrypt, renovación por cron |
| **Al arrancar** | `SSL_MODE=dns` + `SSL_DOMAINS=a.com,b.com` en el `.env` | despliegue desde cero |
| **Manual** | `./scripts/cert.sh import <dominio> <fullchain.pem> <key.pem>` | certificado comprado, CA interna, wildcard de otro proveedor |
| Renovación | cron de acme.sh (21:53 diario) o `./scripts/cert.sh renew` | los emitidos por acme.sh; los importados **no** se renuevan solos |

Cada certificado genera su propio `server` block en `/etc/nginx/conf.d/domains/<dominio>.conf`
(plantilla `docker/systemd/domain.conf.tpl`), y `nginx -t` + `systemctl reload nginx` se ejecutan
solo si la configuración es válida. `cert.sh list` muestra dominio, fecha de caducidad y server blocks.

## Reto ACME por HTTP-01 (vía alternativa, ya cableada)

Aunque el camino por defecto es DNS-01, nginx sirve el reto en las **tres** configuraciones
(server `:80` base, server `:443` y cada server por dominio):

```nginx
location ^~ /.well-known/acme-challenge/ {
    root /var/www/html;
    allow all;
    default_type "text/plain";
    try_files $uri =404;
}
```

`^~` es deliberado: gana al `return 301 https://…` que redirige el resto del tráfico, de modo que la
validación funciona por HTTP sin exponer nada más. Medido: reto → **200 `text/plain`** con el contenido
correcto; `/web/login` por HTTP → **301** a HTTPS, como debe.

Con eso, `acme-dns-issue.sh <dominio> --http` (o `cert.sh issue <dominio> --http`) emite por webroot
cuando no haya API DNS disponible. `--http` **no admite `--wildcard`** (los comodines exigen DNS-01) y
el script lo rechaza en el acto.

### Sobre el «token DNS»: no confundir dos cosas

- El **reto** (token + valor del registro TXT) es único y efímero por solicitud. Lo calcula el cliente
  ACME, lo publica por la API del proveedor, espera propagación, valida y **lo elimina**. Eso ocurre en
  cada emisión y en cada renovación, sin intervención manual.
- El **`CF_Token`** es la credencial persistente de la API del proveedor DNS, lo que permite escribir
  y borrar ese TXT. No se genera por solicitud ni caduca con ella.

## Configuración

```dotenv
SSL_MODE=dns
SSL_DOMAINS=ventax.midominio.com,cliente2.midominio.com
DNS_PROVIDER=dns_cf            # dns_cf | dns_aws | dns_azure | dns_dgon | dns_gd …
DNS_SLEEP=                     # vacío = lo que decida acme.sh
CF_Token=...                   # credencial del proveedor; NUNCA se versiona
```

Las credenciales entran por `env_file: .env` del compose (modo 600, ignorado por git). acme.sh las
guarda en `/root/.acme.sh/account.conf` la primera vez, dentro del volumen `acme-data`.

## Riesgos y límites

- **Un token de DNS con permiso de escritura es muy poderoso**: con él se pueden alterar registros de
  la zona. Crear un token limitado a `Zone.DNS:Edit` de la zona concreta, no de toda la cuenta.
- **Límites de Let's Encrypt**: 50 certificados por dominio registrado por semana y 5 duplicados
  idénticos por semana. Emitir "por si acaso" gasta cupo; `acme.sh` reutiliza el certificado si no
  toca renovarlo (90 días, renueva a los 60).
- **Los importados a mano no se renuevan**: `cert.sh list` muestra la caducidad para no olvidarlo.
- El `server` por defecto del 443 sigue usando `/etc/nginx/tls/ventax.crt`: si `SSL_DOMAINS` tiene
  dominios, se copia el certificado del primero para que también sea válido por defecto.
- Sin credenciales, `SSL_MODE=dns` **no rompe el arranque**: registra el fallo y cae a autofirmado.

## Verificación (laboratorio, sin credenciales reales)

- `acme.sh` con los plugins `dnsapi` presentes y CA por defecto Let's Encrypt.
- `acme-dns-issue.sh` valida argumentos y prefijo `dns_`, y **falla con mensaje explícito** si el
  proveedor rechaza (sin token), sin dejar el contenedor roto.
- `cert.sh import` comprobado con un par certificado/clave real: valida que se corresponden
  (`modulus`), copia, genera server block, `nginx -t` y recarga.
- Emisión real con Let's Encrypt: **pendiente del token DNS del propietario**.
