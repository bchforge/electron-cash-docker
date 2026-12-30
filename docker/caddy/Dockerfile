ARG CADDY_VERSION=2.11.9
ARG CADDY_ARCHIVE_SHA256=fefbe1f72b7a7e244f348c20eba377bb1e6964f51594229d2f38c49eaa2aa9a4

# Go 1.26.12 / official archives are pinned by architecture.
FROM ubuntu:24.04 AS builder

ARG CADDY_VERSION
ARG CADDY_ARCHIVE_SHA256
ARG TARGETARCH
ENV GOTOOLCHAIN=local CGO_ENABLED=0 PATH=/usr/local/go/bin:${PATH}
COPY verify-version.sh /usr/local/bin/caddy-version-check
RUN sh /usr/local/bin/caddy-version-check "${CADDY_VERSION}" "${CADDY_ARCHIVE_SHA256}"

RUN apt-get update --error-on=any && apt-get upgrade -y --no-install-recommends && apt-get install -y --no-install-recommends \
        ca-certificates curl tar gzip \
    && rm -rf /var/lib/apt/lists/*
RUN case "${TARGETARCH}" in \
      amd64) sha=625e6b3f7170876645a980a9c5813c1bba8b3182ba2d06f002b8dcbb599b9f1f ;; \
      arm64) sha=f9d17b1a3568a74cf5ff519f43de64dd6b90460fb0fc875324b3df8aba991428 ;; \
      *) echo "unsupported Go architecture: ${TARGETARCH}" >&2; exit 1 ;; \
    esac && \
    curl --proto '=https' -fsSL -o /tmp/go.tar.gz "https://go.dev/dl/go1.26.12.linux-${TARGETARCH}.tar.gz" && \
    echo "${sha}  /tmp/go.tar.gz" | sha256sum -c - && \
    tar -C /usr/local -xzf /tmp/go.tar.gz && rm /tmp/go.tar.gz && \
    test "$(go version | cut -d' ' -f3)" = go1.26.12
WORKDIR /src
RUN curl --proto '=https' -fsS -o caddy.tar.gz \
        "https://codeload.github.com/caddyserver/caddy/tar.gz/refs/tags/v${CADDY_VERSION}" \
    && echo "${CADDY_ARCHIVE_SHA256}  caddy.tar.gz" | sha256sum -c - \
    && tar xzf caddy.tar.gz \
    && rm caddy.tar.gz
WORKDIR /src/caddy-${CADDY_VERSION}

# Keep the verified release graph with directed crypto and net updates.
# Never use go get -u/tidy; record and review the resulting module graph.
# Use host networking only for dependency resolution/build so Go can reach both
# the module proxy and checksum transparency log from constrained BuildKit hosts.
RUN --network=host mkdir -p /out && \
    sha256sum go.mod go.sum > /out/upstream-module-locks.sha256 && \
    go mod edit -droprequire=github.com/go-jose/go-jose/v3 -require=github.com/smallstep/certificates@v0.31.0 -require=github.com/smallstep/cli-utils@v0.13.0 -require=go.step.sm/crypto@v0.95.0 -require=github.com/smallstep/android-attestation@v0.0.0-20260722204520-a51b1564ebda -require=golang.org/x/crypto@v0.62.0 -require=golang.org/x/net@v0.65.0 -require=github.com/klauspost/compress@v1.20.2 && \
    go mod edit -require=go.opentelemetry.io/otel@v1.47.0 -require=go.opentelemetry.io/otel/log@v1.47.0 -require=go.opentelemetry.io/otel/metric@v1.47.0 -require=go.opentelemetry.io/otel/sdk@v1.47.0 -require=go.opentelemetry.io/otel/sdk/log@v1.47.0 -require=go.opentelemetry.io/otel/sdk/metric@v1.47.0 -require=go.opentelemetry.io/otel/trace@v1.47.0 && \
    go mod download golang.org/x/crypto@v0.62.0 golang.org/x/net@v0.65.0 github.com/klauspost/compress@v1.20.2 && go mod download all && go mod verify && \
    sha256sum go.mod go.sum > /tmp/module-inputs.sha256 && \
    go list -m all > /out/module-versions && \
    go mod graph > /out/module-graph && \
    go list -mod=readonly -deps ./cmd/caddy > /out/package-deps && \
    ! grep -Eq '^(golang.org/x/crypto/openpgp|github.com/go-jose/go-jose/v3)(/|$)' /out/package-deps && \
    go build -mod=readonly -trimpath -buildvcs=false \
        -ldflags="-s -w -X github.com/caddyserver/caddy/v2.CustomVersion=v${CADDY_VERSION}" \
        -o /out/caddy ./cmd/caddy && \
    sha256sum -c /tmp/module-inputs.sha256 && \
    test "$(/out/caddy version)" = "v${CADDY_VERSION}" && \
    go version -m /out/caddy > /out/build-info && \
    grep -q 'go1.26.12' /out/build-info && \
    grep -q 'CGO_ENABLED=0' /out/build-info && \
    printf '%s\n' "${CADDY_VERSION}" > /out/source-version && \
    printf '%s\n' "${CADDY_ARCHIVE_SHA256}" > /out/source.sha256

FROM ubuntu:24.04
ARG CADDY_VERSION
ARG CADDY_ARCHIVE_SHA256
LABEL org.opencontainers.image.version="${CADDY_VERSION}" \
      org.opencontainers.image.source="https://github.com/caddyserver/caddy" \
      org.bchforge.caddy.source-sha256="${CADDY_ARCHIVE_SHA256}"

ENV XDG_CONFIG_HOME=/config XDG_DATA_HOME=/data
WORKDIR /srv
EXPOSE 80/tcp 443/tcp 443/udp 2019/tcp
CMD ["caddy", "run", "--config", "/etc/caddy/Caddyfile", "--adapter", "caddyfile"]
RUN apt-get update --error-on=any && apt-get upgrade -y --no-install-recommends && apt-get install -y --no-install-recommends \
        ca-certificates curl \
    && rm -rf /var/lib/apt/lists/* \
    && mkdir -p /etc/caddy /data /config
COPY --from=builder /out/caddy /usr/bin/caddy
COPY --from=builder /out/build-info /out/source-version /out/source.sha256 /etc/caddy/
COPY --from=builder /out/package-deps /out/module-versions /out/module-graph /out/upstream-module-locks.sha256 /etc/caddy/
COPY verify-version.sh /usr/local/bin/caddy-version-check
COPY cloudflare-ipv4.txt cloudflare-ipv6.txt /etc/caddy/
