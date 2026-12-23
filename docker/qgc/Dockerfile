# syntax=docker/dockerfile:1

# Estágio 1: baixa e abre o AppImage oficial
FROM ubuntu:24.04 AS appimage
WORKDIR /tmp/qgc
ADD --chmod=755 --checksum=sha256:9a47e4cf269d9e4f897f582f6b19aa7ebf1e9e67c9d68a532a45b541354bc344 \
    https://github.com/mavlink/qgroundcontrol/releases/download/v5.1.5/QGroundControl-x86_64.AppImage qgc.AppImage
RUN ./qgc.AppImage --appimage-extract > /dev/null \
 && chmod -R a+rX squashfs-root

# Estágio 2: a nossa imagem
FROM ubuntu:24.04

# O AppImage traz o Qt, mas espera que o sistema tenha OpenGL, X11 e fontes
RUN --mount=type=cache,target=/var/cache/apt,sharing=locked \
    rm -f /etc/apt/apt.conf.d/docker-clean \
 && apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
      ca-certificates \
      fonts-dejavu-core \
      libdrm2 \
      libegl1 \
      libfontconfig1 \
      libfribidi0 \
      libgbm1 \
      libgl1 \
      libgl1-mesa-dri \
      libharfbuzz0b \
      libwayland-client0 \
      libx11-xcb1 \
      libxcb-cursor0 \
      libxkbcommon-x11-0 \
      libxrandr2 \
 && rm -rf /var/lib/apt/lists/*

COPY --from=appimage /tmp/qgc/squashfs-root /opt/qgc

# O QGroundControl se recusa a rodar como root
RUN useradd --create-home piloto
USER piloto
ENV LANG=C.UTF-8
WORKDIR /home/piloto
ENTRYPOINT ["/opt/qgc/AppRun"]