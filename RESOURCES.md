# Recursos: UAVs com PX4, Gazebo, ROS 2 e MAVLink

## Knowledge

- [PX4: Architectural Overview](https://docs.px4.io/main/en/concept/architecture)
  Módulos, uORB e flight stack. Usar para: o que o PX4 faz por dentro.
- [PX4: Simulation](https://docs.px4.io/main/en/simulation/)
  SITL, lockstep e portas UDP padrão. Usar para: como PX4 e simulador se falam.
- [PX4: Pre-built SITL Packages](https://docs.px4.io/main/en/simulation/px4_sitl_prebuilt_packages)
  Imagens Docker oficiais, variáveis e portas. Usar para: base dos nossos containers.
- [PX4: Building SITL Containers](https://docs.px4.io/main/en/dev_setup/sitl_container_builds)
  Como as imagens oficiais são construídas. Usar para: a lição do Dockerfile.
- [PX4: Gazebo Container GUI](https://docs.px4.io/main/en/simulation/gazebo_container_gui)
  Janela do Gazebo a partir do container, inclusive WSLg. Usar para: display e GPU.
- [PX4: Gazebo Simulation](https://docs.px4.io/main/en/sim_gazebo_gz/)
  Veículos, mundos e local de decolagem. Usar para: configurar a cena.
- [PX4: uXRCE-DDS](https://docs.px4.io/main/en/middleware/uxrce_dds) e [ROS 2 User Guide](https://docs.px4.io/main/en/ros2/user_guide)
  Client, Agent, mensagens e eixos. Usar para: tudo entre PX4 e ROS 2.
- [PX4: Offboard Mode](https://docs.px4.io/main/en/flight_modes/offboard)
  Regras do controle externo: prova de vida, alvos aceitos e failsafe. Usar para: qualquer nó que comande o drone.
- [Red Blob Games: A*](https://www.redblobgames.com/pathfinding/a-star/introduction.html)
  Explicação interativa de busca em grade. Usar para: planejamento de rotas.
- [PX4: Hardware Simulation](https://docs.px4.io/main/en/simulation/hardware)
  HITL e SIH em placa de voo. Usar para: a passagem ao hardware.
- [PX4: MAVLink Messaging](https://docs.px4.io/main/en/mavlink/) e [MAVLink Guide](https://mavlink.io/en/)
  O protocolo e seu uso no PX4. Usar para: mensagens, comandos e o [Mission Protocol](https://mavlink.io/en/services/mission.html).
- [PX4: Missions](https://docs.px4.io/main/en/flying/missions) e [QGroundControl Guide](https://docs.qgroundcontrol.com/master/en/)
  Planejar, enviar e executar. Usar para: a meta final.
- [Microsoft: Containerizing GUI applications with WSLg](https://github.com/microsoft/wslg/blob/main/samples/container/Containers.md) e [GPU selection in WSLg](https://github.com/microsoft/wslg/wiki/GPU-selection-in-WSLg)
  Janela e OpenGL na GPU a partir de containers no WSL2. Usar para: problemas de display e de escolha de placa.
- [PX4: Safety (Failsafes)](https://docs.px4.io/main/en/config/safety) e [MAVLink: Heartbeat](https://mavlink.io/en/services/heartbeat.html)
  O que o PX4 faz quando algo falha, e como a conexão é detectada. Usar para: failsafes e perda de link.
- [Gazebo Harmonic](https://gazebosim.org/docs/harmonic/)
  Documentação do simulador. Usar para: mundos SDF, sensores e problemas de renderização.
- [PX4: Collision Prevention](https://docs.px4.io/main/en/computer_vision/collision_prevention) e [Gazebo Vehicles](https://docs.px4.io/main/en/sim_gazebo_gz/vehicles)
  Sensores de distância no PX4 e modelos com lidar ou câmera. Usar para: percepção.
- [ros_gz_bridge](https://docs.ros.org/en/jazzy/p/ros_gz_bridge/) e [LaserScan](https://docs.ros.org/en/jazzy/p/sensor_msgs/msg/LaserScan.html)
  Do sensor simulado ao tópico ROS 2, e a convenção dos ângulos. Usar para: qualquer sensor do Gazebo no ROS 2.
- [Nav2: Obstacle Layer](https://docs.nav2.org/lyrical/configuration_and_development/configuration_guide/core_servers/costmap_2d/costmap_plugins/obstacle/)
  Mapa que marca e limpa com raios, em robôs reais. Usar para: mapas de ocupação.
- [OctoMap (artigo)](https://www.hrl.uni-bonn.de/papers/hornung13auro-preprint.pdf) e [depth_image_proc](https://docs.ros.org/en/jazzy/p/depth_image_proc/)
  Mapa 3D de ocupação, e a conversão de imagem de profundidade em pontos. Usar para: percepção em 3D.
- [REP 117](https://www.ros.org/reps/rep-0117.html) e [REP 118](https://www.ros.org/reps/rep-0118.html)
  O que significam inf e NaN em distâncias, e o formato das imagens de profundidade. Usar para: qualquer sensor de distância real.

## Wisdom (Communities)

- [PX4 Discuss](https://discuss.px4.io/)
  Fórum oficial, o canal que o projeto recomenda usar primeiro. Usar para: dúvidas de comportamento e revisão de configuração.
- [Dronecode Discord](https://discord.com/invite/dronecode)
  Usar para: quando o fórum não responder em alguns dias (envie o link do tópico).

## Gaps

- Regras brasileiras (ANAC, DECEA, Anatel) para voo real: pesquisar quando o hardware entrar.
