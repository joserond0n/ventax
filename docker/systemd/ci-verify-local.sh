#!/bin/bash
# Réplica LOCAL del paso de verificación del workflow `systemd` (regla: nada se sube sin probarlo).
# Uso: bash docker/systemd/ci-verify-local.sh <imagen>
set -uo pipefail
IMG="${1:-ventax:28-systemd}"
NAME=vx-systemd-civerify
RC=0
cleanup() { docker rm -f "$NAME" >/dev/null 2>&1; }
trap cleanup EXIT
cleanup

echo "== arranque con los mismos privilegios que el CI =="
docker run -d --name "$NAME" \
  --privileged --cgroupns=host \
  -v /sys/fs/cgroup:/sys/fs/cgroup:rw --tmpfs /run --tmpfs /run/lock \
  -e DB_HOST=invalid -e DB_PASSWORD=x -e ODOO_ADMIN_PASSWD=ci-only \
  -e UFW_ENABLE=0 -e SSL_MODE=selfsigned "$IMG" >/dev/null || exit 1

for i in $(seq 1 45); do
  docker exec "$NAME" systemctl is-system-running 2>/dev/null | grep -qE "running|degraded" && break
  sleep 2
done

echo "== bloque del workflow =="
docker exec "$NAME" /bin/bash -c '
  set -e
  echo "--- systemd ---"
  systemctl is-system-running || true
  systemd-analyze --version | head -1
  echo "--- unidades ---"
  systemctl is-enabled nginx ssh cron odoo
  systemctl is-active nginx ssh cron || true
  echo "--- zona horaria ---"
  timedatectl | grep -iE "time zone" || cat /etc/timezone
  echo "--- sshd ---"
  sshd -T | grep -E "^(permitrootlogin|passwordauthentication)"
  echo "--- nginx ---"
  nginx -t
  echo "--- acme.sh y CA por defecto ---"
  test -x /root/.acme.sh/acme.sh && /root/.acme.sh/acme.sh --version | head -1
  grep -i "DEFAULT_ACME_SERVER" /root/.acme.sh/account.conf || true
  echo "--- cron de acme ---"
  crontab -l | grep -c "acme.sh" || true
  echo "--- webmin ---"
  systemctl is-enabled webmin
  systemctl is-active webmin || true
  curl -kfsS -o /dev/null -w "webmin https 10000 -> %{http_code}\n" https://127.0.0.1:10000/ || true
  echo "--- fail2ban ---"
  systemctl is-active fail2ban || true
  fail2ban-client status | tail -2 || true
  fail2ban-client status sshd | grep -E "Currently|Total" || true
  fail2ban-client status webmin-auth | grep -E "Currently|Total" || true
' || RC=1

echo
[ "$RC" -eq 0 ] && echo "RESULTADO: réplica del CI EN VERDE — se puede empujar" || echo "RESULTADO: réplica EN ROJO — NO empujar"
exit "$RC"
