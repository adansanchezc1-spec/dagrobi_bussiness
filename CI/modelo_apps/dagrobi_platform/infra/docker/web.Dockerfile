FROM nginx:1.27-alpine
COPY infra/docker/nginx.conf /etc/nginx/conf.d/default.conf
COPY app/portal /usr/share/nginx/html/portal
EXPOSE 80
