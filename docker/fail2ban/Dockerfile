FROM ubuntu:26.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update --error-on=any && apt-get upgrade -y --no-install-recommends && apt-get install -y --no-install-recommends \
        login \
        passwd \
        fail2ban \
        iptables \
        python3 \
        ca-certificates \
    && rm -rf /var/lib/apt/lists/*

COPY entrypoint.sh /entrypoint.sh
COPY caddy_ban.py /usr/local/bin/caddy-ban
COPY caddy-log-adapter.py /usr/local/bin/caddy-log-adapter
COPY filter.d/caddy-basicauth.conf /etc/fail2ban/filter.d/caddy-basicauth.conf
COPY action.d/caddy-ban.conf /etc/fail2ban/action.d/caddy-ban.conf

RUN chmod 0755 /entrypoint.sh /usr/local/bin/caddy-ban /usr/local/bin/caddy-log-adapter

ENTRYPOINT ["/entrypoint.sh"]
