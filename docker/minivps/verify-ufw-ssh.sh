#!/bin/bash
# Verificación del firewall interno de la variante mini-VPS (se ejecuta en el host lab)
C=ventax-28-minivps-odoo-1
KEY=/root/.ssh/vx28-minivps
SSHC="ssh -i $KEY -p 2222 -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o ConnectTimeout=6 -o BatchMode=yes root@127.0.0.1"

echo "== 1) sshd responde (línea base) =="
$SSHC 'echo login_ok' 2>/dev/null || echo "FALLO: no se pudo entrar"

echo
echo "== 2) reglas nftables que ufw ha cargado dentro del contenedor =="
docker exec "$C" nft list ruleset 2>/dev/null | grep -cE "^\s+(tcp|ip|ct)" | sed 's/^/    reglas activas: /'
docker exec "$C" nft list chain inet filter input 2>/dev/null | grep -E "dport \{" | head -6 | sed 's/^/    /'

echo
echo "== 3) ufw DENIEGA el 22 por delante de la regla de permitir =="
docker exec "$C" ufw insert 1 deny 22/tcp >/dev/null 2>&1
docker exec "$C" ufw status numbered | head -6 | sed 's/^/    /'
if $SSHC 'echo login_ok' >/dev/null 2>&1; then
  echo "    RESULTADO: SIGUE ENTRANDO -> ufw NO filtra (problema)"
else
  echo "    RESULTADO: conexión rechazada -> ufw SÍ filtra el tráfico entrante del contenedor"
fi

echo
echo "== 4) se retira la regla de bloqueo (recuperación por docker exec, no por ssh) =="
docker exec "$C" ufw delete deny 22/tcp >/dev/null 2>&1
if $SSHC 'echo login_ok' >/dev/null 2>&1; then echo "    RESULTADO: acceso restablecido"; else echo "    FALLO: no se recuperó el acceso"; fi

echo
echo "== 5) instalar un paquete nuevo por SSH (como en un servidor normal) =="
$SSHC 'export DEBIAN_FRONTEND=noninteractive; apt-get update -qq >/dev/null 2>&1; apt-get install -y -qq htop >/dev/null 2>&1; htop --version | head -1; df -h / | tail -1' 2>/dev/null | sed 's/^/    /'

echo
echo "== 6) el paquete vive en la capa escribible del contenedor =="
docker exec "$C" sh -c 'command -v htop' | sed 's/^/    binario en: /'
docker diff "$C" 2>/dev/null | grep -cE "^A /usr/(bin|share)/htop" | sed 's/^/    ficheros añadidos al contenedor: /'
