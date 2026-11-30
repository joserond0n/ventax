# Claves públicas autorizadas para el SSH del contenedor mini-VPS.
#
# Un fichero por usuario; el NOMBRE del fichero es el usuario del sistema:
#
#   keys/root    → ssh -p 2222 root@<host>
#   keys/admin   → usuario `admin` (debes crearlo en la imagen o usar root)
#
# Generar y colocar:
#   ssh-keygen -t ed25519 -C "ventax28-minivps" -f ~/.ssh/vx28
#   mkdir -p docker/minivps/keys && cp ~/.ssh/vx28.pub docker/minivps/keys/root
#
# NUNCA se versionan claves privadas; este directorio se ignora salvo este README.
