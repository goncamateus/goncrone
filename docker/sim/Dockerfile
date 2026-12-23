# syntax=docker/dockerfile:1
# Estágio 1: o PX4 já compilado, da imagem oficial v1.18.0
FROM px4io/px4-sitl-gazebo:v1.18.0@sha256:3b8c020d54dc23f508e90ba39566611a2606138aface2a6404991648382e1a52 AS px4
# Estágio 2: a nossa imagem
FROM ubuntu:24.04

# Repositório do Gazebo: chave e endereço
ADD --chmod=644 --checksum=sha256:15d0300460e0c9c0efb21fa9770c0bf228988a07d71c4fac985c2161954a25a4 \
    https://packages.osrfoundation.org/gazebo.gpg /usr/share/keyrings/gazebo.gpg
RUN echo "deb [signed-by=/usr/share/keyrings/gazebo.gpg] http://packages.osrfoundation.org/gazebo/ubuntu-stable noble main" \
    > /etc/apt/sources.list.d/gazebo.list

# Gazebo Harmonic e as bibliotecas que o PX4 e seus plugins usam
RUN --mount=type=cache,target=/var/cache/apt,sharing=locked \
    rm -f /etc/apt/apt.conf.d/docker-clean \
 && apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
      bc \
      gz-harmonic \
      libgstreamer-plugins-base1.0-0 \
      libopencv-calib3d406t64 \
      libopencv-video406t64 \
      procps \
 && rm -rf /var/lib/apt/lists/*

# PX4: binário, scripts de boot, modelos, mundos e plugins
COPY --from=px4 /opt/px4-gazebo /opt/px4-gazebo
ENV PATH=/opt/px4-gazebo/bin:$PATH

ENV PX4_SIM_MODEL=gz_x500
WORKDIR /root
ENTRYPOINT ["px4-gazebo"]