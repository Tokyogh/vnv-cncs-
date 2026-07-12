FROM nginx:1.27-alpine
COPY templates /opt/vinova/templates
COPY entrypoint.sh /usr/local/bin/vinova-nginx-entrypoint
RUN chmod 0755 /usr/local/bin/vinova-nginx-entrypoint \
    && rm -f /etc/nginx/conf.d/default.conf
ENTRYPOINT ["/usr/local/bin/vinova-nginx-entrypoint"]
CMD ["nginx", "-g", "daemon off;"]
