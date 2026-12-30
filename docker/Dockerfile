FROM ubuntu:26.04 AS builder

ARG EC_VERSION
ARG EC_COMMIT
ARG EC_ARCHIVE_SHA256

ENV DEBIAN_FRONTEND=noninteractive

SHELL ["/bin/bash", "-o", "pipefail", "-c"]

RUN apt-get update --error-on=any && apt-get upgrade -y --no-install-recommends && apt-get install -y --no-install-recommends \
    ca-certificates \
    curl \
    git \
    build-essential \
    cmake \
    automake \
    autoconf \
    libtool \
    pkg-config \
    python3 \
    python3-pip \
    python3-setuptools \
    python3-venv \
    python3-wheel \
    python3-pyqt5 \
    python3-pyqt5.sip \
    python3-pyqt5.qtsvg \
    python3-dnspython \
    python3-qrcode \
    python3-socks \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /tmp/electron-cash

# Build only the pinned secp256k1 submodule used by make_secp. Optional ZBar,
# OpenSSL, libevent, zlib, and Tor source builds are not enabled in this image;
# locale data is copied from the separately verified release archive below.
RUN git init . && \
    git remote add origin https://github.com/Electron-Cash/Electron-Cash.git && \
    for attempt in 1 2 3; do \
        git fetch --depth=1 origin "${EC_COMMIT}" && break; sleep 2; \
    done && \
    git checkout --detach "${EC_COMMIT}" && \
    git submodule sync -- contrib/secp256k1 && \
    git submodule update --init -- contrib/secp256k1 && \
    GIT_SUBMODULE_SKIP=1 ./contrib/make_secp

COPY docker/electron-cash-cve-2024-23342.patch /tmp/electron-cash-cve-2024-23342.patch

RUN git apply --check /tmp/electron-cash-cve-2024-23342.patch && \
    git apply --whitespace=error /tmp/electron-cash-cve-2024-23342.patch

COPY docker/cashfusion-policy-patch.py /tmp/cashfusion-policy-patch.py
RUN python3 /tmp/cashfusion-policy-patch.py /tmp/electron-cash

COPY docker/login_catalog.py docker/login_locale.py docker/login-translations.tsv /tmp/ecd-locale/
RUN PYTHONPATH=/tmp/ecd-locale python3 -c 'import ast,pathlib; from login_catalog import CATALOGS; tree=ast.parse(pathlib.Path("/tmp/electron-cash/electroncash/i18n.py").read_text()); node=next(n for n in tree.body if isinstance(n,ast.AnnAssign) and getattr(n.target,"id",None)=="languages"); codes={ast.literal_eval(k).lower() for k in node.value.keys if ast.literal_eval(k)}; assert set(CATALOGS) == codes, "ECD catalog coverage must match pinned EC"'

RUN curl -fsSL -o /tmp/electron-cash.tar.gz \
        "https://github.com/Electron-Cash/Electron-Cash/releases/download/${EC_VERSION}/electron_cash-${EC_VERSION}.tar.gz" && \
    echo "${EC_ARCHIVE_SHA256}  /tmp/electron-cash.tar.gz" | sha256sum -c - && \
    tar xzf /tmp/electron-cash.tar.gz --strip-components=1 \
        -C /tmp/electron-cash "electron_cash-${EC_VERSION}/electroncash/locale" && \
    rm /tmp/electron-cash.tar.gz

RUN python3 -m venv --system-site-packages /opt/electroncash-venv
RUN curl -fsSL -o /tmp/pip-26.3.1-py3-none-any.whl https://files.pythonhosted.org/packages/py3/p/pip/pip-26.3.1-py3-none-any.whl && \
    echo '5a08f47025d7d2502ca1434017098ba9ad26ab253cbfde8065aa4accc0d22afb  /tmp/pip-26.3.1-py3-none-any.whl' | sha256sum -c - && \
    /opt/electroncash-venv/bin/pip install --no-cache-dir --no-deps /tmp/pip-26.3.1-py3-none-any.whl && rm /tmp/pip-26.3.1-py3-none-any.whl

COPY requirements.txt /tmp/requirements.txt
COPY requirements-runtime-lock.txt /tmp/requirements-runtime-lock.txt
RUN python3 -c 'from pathlib import Path; direct={x.strip() for x in Path("/tmp/requirements.txt").read_text().splitlines() if x.strip() and not x.startswith("#")}; locked={x.split()[0] for x in Path("/tmp/requirements-runtime-lock.txt").read_text().splitlines() if x.strip() and not x.startswith("#")}; assert direct <= locked, "runtime lock does not cover direct requirements"'

RUN /opt/electroncash-venv/bin/pip install --no-cache-dir \
    --no-deps --no-build-isolation --require-hashes --requirement /tmp/requirements-runtime-lock.txt && \
    /opt/electroncash-venv/bin/pip check

RUN /opt/electroncash-venv/bin/python setup.py install \
    --single-version-externally-managed --root=/

FROM ubuntu:26.04 AS plugin-builder

SHELL ["/bin/bash", "-o", "pipefail", "-c"]

RUN apt-get update --error-on=any && apt-get upgrade -y --no-install-recommends && apt-get install -y --no-install-recommends \
    ca-certificates \
    curl \
    python3 \
    tar \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /build-plugins
COPY plugins.json /build-plugins/plugins.json
COPY docker/plugins/build_plugins.sh /build-plugins/build_plugins.sh
RUN --mount=type=cache,id=ecd-plugin-sources,target=/var/cache/ecd-plugin-sources,sharing=locked \
    PLUGIN_DOWNLOAD_CACHE=/var/cache/ecd-plugin-sources \
    PLUGIN_MANIFEST=/build-plugins/plugins.json \
    PLUGIN_OUTPUT_DIR=/build-plugins/zips \
    bash /build-plugins/build_plugins.sh

FROM ubuntu:26.04 AS runtime

ARG NOVNC_VERSION
ARG NOVNC_COMMIT
ARG NOVNC_ARCHIVE_SHA256
ARG HW_SUPPORT=0

ENV DEBIAN_FRONTEND=noninteractive

SHELL ["/bin/bash", "-o", "pipefail", "-c"]

RUN apt-get update --error-on=any && apt-get upgrade -y --no-install-recommends && apt-get install -y --no-install-recommends \
    ca-certificates \
    curl \
    dbus-x11 \
    fonts-dejavu-core \
    fonts-freefont-ttf \
    fontconfig \
    openbox \
    passwd \
    python3 \
    python3-setuptools \
    python3-pyqt5 \
    python3-pyqt5.sip \
    python3-pyqt5.qtsvg \
    python3-dnspython \
    python3-xdg \
    python3-qrcode \
    python3-socks \
    gnupg2 \
    gzip \
    tar \
    websockify \
    x11-utils \
    x11vnc \
    xauth \
    xvfb \
    && rm -rf /var/lib/apt/lists/*

RUN curl -fsSL -o "/tmp/novnc-${NOVNC_VERSION}.tar.gz" \
        "https://codeload.github.com/novnc/noVNC/tar.gz/${NOVNC_COMMIT}" && \
    echo "${NOVNC_ARCHIVE_SHA256}  /tmp/novnc-${NOVNC_VERSION}.tar.gz" | sha256sum -c - && \
    tar xzf "/tmp/novnc-${NOVNC_VERSION}.tar.gz" -C /opt/ && \
    mv "/opt/noVNC-${NOVNC_COMMIT}" /opt/noVNC && \
    chmod -R a+rX /opt/noVNC && \
    rm "/tmp/novnc-${NOVNC_VERSION}.tar.gz"

RUN python3 -c 'from pathlib import Path; path=Path("/opt/noVNC/vnc.html"); text=path.read_text(encoding="utf-8"); title="<title>noVNC</title>"; branded="<title>Electron Cash Docker</title>"; favicon="<link rel=\"icon\" type=\"image/svg+xml\" href=\"/favicon.svg\">"; assert text.count(title) == 1, "expected exactly one unbranded noVNC title"; text=text.replace(title, branded, 1); head_start=text.find("<head>"); head_end=text.find("</head>", head_start); assert head_start >= 0 and head_end > head_start, "vnc.html head is missing"; assert text.count(favicon) <= 1, "duplicate Electron Cash Docker favicon links"; text=text if favicon in text else text[:head_end] + "  " + favicon + "\n" + text[head_end:]; path.write_text(text, encoding="utf-8"); head_start=text.find("<head>"); head_end=text.find("</head>", head_start); favicon_index=text.find(favicon); assert text.count(branded) == 1, "expected exactly one branded noVNC title"; assert text.count(favicon) == 1 and head_start < favicon_index < head_end, "expected exactly one favicon link inside head"'

COPY --from=builder /opt/electroncash-venv /opt/electroncash-venv
COPY requirements-hardware-lock.txt /tmp/requirements-hardware-lock.txt

# Ledger's pinned upstream plugin imports hid and btchip. Keep these libraries
# out of the ordinary image; the overlay opts in to this separate build path.
RUN if [ "${HW_SUPPORT}" = 1 ]; then \
        apt-get update --error-on=any && apt-get upgrade -y --no-install-recommends && apt-get install -y --no-install-recommends \
            libhidapi-libusb0 \
            && rm -rf /var/lib/apt/lists/* && \
        /opt/electroncash-venv/bin/pip install --no-cache-dir --no-deps --require-hashes -r /tmp/requirements-hardware-lock.txt && \
        curl -fsSL -o /tmp/btchip-python.tar.gz \
            https://files.pythonhosted.org/packages/30/fd/16394adaff5736840aeda77163d5f6f593091d687a1807ff02dedcfc7bca/btchip-python-0.1.32.tar.gz && \
        echo '34f5e0c161c08f65dc0d070ba2ff4c315ed21c4b7e0faa32a46862d0dc1b8f55  /tmp/btchip-python.tar.gz' | sha256sum -c - && \
        mkdir /tmp/btchip-source && tar xzf /tmp/btchip-python.tar.gz -C /tmp/btchip-source --strip-components=1 && \
        python3 -c 'from pathlib import Path; p=Path("/tmp/btchip-source/setup.py"); s=p.read_text(); old="python-pyscard>=1.6.12-4build1"; assert s.count(old)==1; p.write_text(s.replace(old, "pyscard>=1.6.12"))' && \
        /opt/electroncash-venv/bin/pip install --no-cache-dir --no-deps /tmp/btchip-source && \
        rm -rf /tmp/btchip-source /tmp/btchip-python.tar.gz && \
        /opt/electroncash-venv/bin/pip check; \
    elif [ "${HW_SUPPORT}" != 0 ]; then exit 1; fi
COPY --from=plugin-builder /build-plugins/zips/ /preinstalled-plugins/
COPY --from=plugin-builder /build-plugins/plugins.json /preinstalled-plugins/plugins.json

RUN groupadd --gid 10001 electroncash && \
    useradd --uid 10001 --gid 10001 --create-home \
        --home-dir /home/electroncash --shell /usr/sbin/nologin electroncash && \
    mkdir -p /home/electroncash/.electron-cash \
        /home/electroncash/.config/openbox \
        /home/electroncash/.local/share && \
    printf '%s\n' \
        '<?xml version="1.0" encoding="UTF-8"?>' \
        '<openbox_config>' \
        '  <applications>' \
        '    <application class="electron-cash" type="normal">' \
        '      <maximized>yes</maximized>' \
        '      <focus>yes</focus>' \
        '    </application>' \
        '  </applications>' \
        '</openbox_config>' \
        > /home/electroncash/.config/openbox/rc.xml && \
    chown -R electroncash:electroncash /home/electroncash

RUN mkdir -p /run/ecd-gui-session && chown 10001:10001 /run/ecd-gui-session && chmod 0755 /run/ecd-gui-session

COPY docker/novnc-index.html /opt/noVNC/index.html
COPY docker/auth-session/favicon.svg /opt/noVNC/favicon.svg
COPY docker/novnc-keepalive.js /opt/noVNC/novnc-keepalive.js
COPY docker/novnc-session.js /opt/noVNC/novnc-session.js
COPY VERSION /etc/electroncash-docker/VERSION

RUN python3 -c 'from pathlib import Path; path=Path("/opt/noVNC/vnc.html"); text=path.read_text(encoding="utf-8"); marker="<script src=\"/novnc-keepalive.js\"></script>"; assert marker not in text; assert "</head>" in text; path.write_text(text.replace("</head>", "  " + marker + "\n</head>", 1), encoding="utf-8")'
RUN python3 -c 'from pathlib import Path; p=Path("/opt/noVNC/vnc.html"); t=p.read_text(); p.write_text(t.replace("</head>", "<script src=\"/novnc-session.js\"></script>\n</head>", 1))'

COPY --chown=electroncash:electroncash docker/entrypoint.sh /home/electroncash/entrypoint.sh
COPY --chown=electroncash:electroncash docker/cashfusion.sh /home/electroncash/cashfusion.sh
COPY --chown=electroncash:electroncash docker/cashfusion_defaults.py /home/electroncash/cashfusion_defaults.py
COPY docker/cashfusion_policy.py /home/electroncash/cashfusion_policy.py
COPY docker/gui_startup.py /home/electroncash/gui_startup.py
RUN /opt/electroncash-venv/bin/python -c 'import pathlib,site; root=pathlib.Path(site.getsitepackages()[0]); [(root/name).symlink_to("/home/electroncash/"+name) for name in ("cashfusion_defaults.py","cashfusion_policy.py")]'
COPY --chown=electroncash:electroncash docker/network_selection.py /home/electroncash/network_selection.py
COPY docker/healthcheck.py /home/electroncash/healthcheck.py
COPY docker/gui_session.py /home/electroncash/gui_session.py
COPY docker/login_locale.py /home/electroncash/login_locale.py
COPY docker/login_catalog.py docker/login-translations.tsv /home/electroncash/
COPY docker/session-websockify.py /home/electroncash/session-websockify.py
COPY docker/prepare-xauthority.py /home/electroncash/prepare-xauthority.py
COPY --chown=electroncash:electroncash docker/backup_tool.py /home/electroncash/backup_tool.py
COPY --chown=electroncash:electroncash docker/backup.sh /home/electroncash/backup.sh
COPY --chown=electroncash:electroncash docker/electroncash-wrapper.py /home/electroncash/electroncash-wrapper.py
COPY --chown=electroncash:electroncash docker/electroncash-daemon-wrapper.py /home/electroncash/electroncash-daemon-wrapper.py

RUN chmod +x /home/electroncash/entrypoint.sh \
        /home/electroncash/cashfusion.sh \
        /home/electroncash/backup.sh \
        /home/electroncash/electroncash-wrapper.py \
        /home/electroncash/electroncash-daemon-wrapper.py

ENV HOME=/home/electroncash
WORKDIR /home/electroncash
EXPOSE 6080
ENTRYPOINT ["/home/electroncash/entrypoint.sh"]
