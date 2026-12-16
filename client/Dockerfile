FROM nginx:1.30-alpine@sha256:8eb04fe3b385090e9aa02961f77398ad09b6bf33ab07f6669a5bb7acce22c0d3

RUN sed -i -e '/^user /d' -e 's@/var/run/nginx.pid@/tmp/nginx.pid@' \
        -e 's@/run/nginx.pid@/tmp/nginx.pid@' /etc/nginx/nginx.conf \
    && sed -i -e 's/ 80;/ 8080;/' -e 's/:80;/:8080;/' /etc/nginx/conf.d/default.conf \
    && chown -R nginx:nginx /var/cache/nginx

COPY index.html login.html /usr/share/nginx/html/
COPY css/ /usr/share/nginx/html/css/
COPY images/ /usr/share/nginx/html/images/
COPY js/ /usr/share/nginx/html/js/

USER nginx
EXPOSE 8080
ENTRYPOINT ["nginx", "-g", "daemon off;"]
CMD []
