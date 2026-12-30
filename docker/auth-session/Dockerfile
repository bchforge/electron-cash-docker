FROM ubuntu:26.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update --error-on=any && apt-get upgrade -y --no-install-recommends && apt-get install -y --no-install-recommends \
        login \
        passwd \
        ca-certificates \
        python3 \
    && rm -rf /var/lib/apt/lists/*

RUN groupadd --gid 10001 authsession && \
    useradd --uid 10001 --gid 10001 --no-create-home --shell /usr/sbin/nologin authsession

COPY docker/auth-session/server.py /home/authsession/server.py
COPY docker/login_locale.py /home/authsession/login_locale.py
COPY docker/login_catalog.py docker/login-translations.tsv /home/authsession/
COPY docker/auth-session/favicon.svg /home/authsession/favicon.svg
COPY VERSION /etc/electroncash-docker/VERSION
RUN chown 10001:10001 /home/authsession/server.py /home/authsession/favicon.svg && \
    chmod 0555 /home/authsession/server.py /home/authsession/favicon.svg /etc/electroncash-docker/VERSION && \
    install -d -o 10001 -g 10001 -m 0700 /auth-data

USER 10001:10001
WORKDIR /home/authsession
EXPOSE 8080
ENTRYPOINT ["python3", "/home/authsession/server.py"]
