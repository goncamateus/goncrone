# syntax=docker/dockerfile:1
FROM ubuntu:24.04

# Um monitor virtual (Xvnc), um gerenciador de janelas e uma ponte para o navegador (noVNC)
RUN --mount=type=cache,target=/var/cache/apt,sharing=locked \
    rm -f /etc/apt/apt.conf.d/docker-clean \
 && apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
      novnc \
      openbox \
      tigervnc-standalone-server \
      websockify \
 && rm -rf /var/lib/apt/lists/*

COPY inicia.sh /inicia.sh
CMD ["bash", "/inicia.sh"]
