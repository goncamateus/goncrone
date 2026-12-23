# Ponto de partida: ROS 2 e Docker conhecidos, autopiloto novo

O usuário declara conhecer ROS 2 e estar confortável com Docker (camadas, multi-stage, redes, volumes). PX4 e MAVLink são novos. As lições podem usar tópicos ROS 2 como analogia e tratar Dockerfiles no nível das decisões.

**Evidence**: autodeclaração na primeira sessão; nada foi testado ainda.

**Implications**: dois pontos do modelo inicial precisam ser corrigidos, e a lição 1 mira neles:
- "MAVLink é a interface entre PX4 e ROS": o caminho padrão para ROS 2 é o uXRCE-DDS; o MAVLink liga o PX4 principalmente à estação de solo.
- "O PX4 controla o UAV e planeja rotas": a primeira parte está certa; a missão é planejada na estação de solo e executada pelo PX4.

Só registrar como corrigidos quando houver evidência.
