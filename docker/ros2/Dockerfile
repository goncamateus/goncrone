# syntax=docker/dockerfile:1
FROM ros:jazzy-ros-base@sha256:72ddfbf080e5aa3f12270626523dbfd8f38a2becb494ef19d40850196bf33adb AS base

# Estágio 1: compila o Agent, o tradutor entre o PX4 e o DDS
FROM base AS agent
ADD https://github.com/eProsima/Micro-XRCE-DDS-Agent.git#v2.4.3 /src
RUN cmake -S /src -B /build -DCMAKE_BUILD_TYPE=Release \
 && cmake --build /build -j"$(nproc)" \
 && DESTDIR=/saida cmake --install /build

# Estágio 2: compila as mensagens do PX4, na mesma versão do nosso PX4
FROM base AS mensagens
ADD https://github.com/PX4/px4_msgs.git#b04f358bc492c8ae27bc2036a698374f8ce74f22 /ws/src/px4_msgs
RUN . /opt/ros/jazzy/setup.sh \
 && cd /ws && colcon build --merge-install --install-base /opt/px4_msgs

# Estágio 3: a imagem final, só com os resultados
FROM base
# ros-gz-bridge traduz tópicos do Gazebo: faz o papel do driver do lidar.
# rviz2 desenha o que passa nos tópicos
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      ros-jazzy-ros-gz-bridge \
      ros-jazzy-rviz2 \
 && rm -rf /var/lib/apt/lists/*
COPY --from=agent /saida/ /
RUN ldconfig
COPY --from=mensagens /opt/px4_msgs /opt/px4_msgs
RUN sed -i '/^exec/i source /opt/px4_msgs/setup.bash' /ros_entrypoint.sh
WORKDIR /ws
CMD ["bash"]