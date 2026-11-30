# Plantilla de server block por dominio. La rellena acme-dns-issue.sh sustituyendo __DOMAIN__.
# Un fichero por certificado en /etc/nginx/conf.d/domains/, incluido desde nginx.conf.
server {
    listen 80;
    server_name __DOMAIN__;

    # Validación ACME por HTTP-01 (webroot). Va con ^~ para que gane al redirect a HTTPS.
    # DNS-01 no la necesita; sirve para emitir/renovar cuando no haya API DNS disponible.
    location ^~ /.well-known/acme-challenge/ {
        root /var/www/html;
        allow all;
        default_type "text/plain";
        try_files $uri =404;
    }

    location / {
        return 301 https://$host$request_uri;
    }
}

server {
    listen 443 ssl http2;
    server_name __DOMAIN__;

    ssl_certificate     /etc/nginx/tls/__DOMAIN__.crt;
    ssl_certificate_key /etc/nginx/tls/__DOMAIN__.key;
    ssl_protocols       TLSv1.2 TLSv1.3;
    ssl_ciphers         HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers off;
    ssl_session_cache   shared:SSL:10m;
    ssl_stapling        off;
    add_header Strict-Transport-Security "max-age=31536000" always;

    location /websocket {
        proxy_pass http://127.0.0.1:8078;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection $connection_upgrade;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 600s;
    }

    location /longpolling {
        proxy_pass http://127.0.0.1:8078;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 600s;
    }

    location / {
        proxy_pass http://127.0.0.1:9800;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_redirect off;
        proxy_read_timeout 300s;
    }
}
