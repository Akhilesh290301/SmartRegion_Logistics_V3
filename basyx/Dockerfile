FROM caddy:2-alpine AS proxy

FROM eclipsebasyx/aas-environment:2.0.0-SNAPSHOT

COPY --from=proxy /usr/bin/caddy /usr/bin/caddy

COPY application-cloud.properties /application/application.properties
COPY Caddyfile /application/Caddyfile
COPY start-cloud.sh /application/start-cloud.sh

WORKDIR /application

EXPOSE 8081

ENTRYPOINT ["/bin/sh", "/application/start-cloud.sh"]
