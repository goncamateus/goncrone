# Mission: UAVs com PX4, Gazebo, ROS 2 e MAVLink

## Why
Construir carreira em veículos não tripulados e chegar a voar um drone real. A simulação é o degrau anterior ao hardware: quem entende o papel de cada peça aqui sabe o que levar para o drone e o que deixar para trás.

## Success looks like
- Planejar uma missão no QGroundControl e vê-la executada por um UAV no Gazebo, em qualquer coordenada do mundo
- Explicar, sem consulta, o papel de PX4, Gazebo, MAVLink, uXRCE-DDS, ROS 2 e QGroundControl, e o que quebra quando cada um some
- Subir o ambiente inteiro com `docker compose up`, a partir de Dockerfiles e compose versionados, e justificar cada linha deles
- Dizer o que muda ao trocar o simulador por um drone real

## Constraints
- Tudo em Docker: PX4 SITL, Gazebo, ROS 2, ponte uXRCE-DDS e QGroundControl. No host, só Docker e o que a GPU exigir
- Host: WSL2, Ubuntu 24.04, Docker Desktop, RTX 4070 (notebook, 8 GB), 16 GB de RAM
- Sessões de 1 a 2 horas
- Lições em português

## Out of scope
- Isaac Sim e a PoC do `warehouse-drone` (só como exemplo de comparação)
- Escrever firmware ou novos controladores para o PX4
- Comprar ou montar hardware, até a missão simulada estar dominada
