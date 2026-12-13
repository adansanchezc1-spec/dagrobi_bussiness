FROM nginx:1.27-alpine
COPY infra/docker/nginx-cloudrun.conf /etc/nginx/conf.d/default.conf
COPY app/portal /usr/share/nginx/html/portal
EXPOSE 8080
