FROM nginx:1.27-alpine
COPY portal/nginx.conf /etc/nginx/conf.d/default.conf
COPY portal/index.html /usr/share/nginx/html/admin/index.html
COPY portal/styles.css /usr/share/nginx/html/admin/styles.css
COPY portal/portal.js /usr/share/nginx/html/admin/portal.js
COPY Base/visor-diagramas-mermaid.html /usr/share/nginx/html/Base/visor-diagramas-mermaid.html
EXPOSE 8080
