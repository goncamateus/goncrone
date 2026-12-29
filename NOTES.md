# Notas

## Preferências
- Lições em português, sessões de 1 a 2 h (cabe uma lição e prática longa no terminal).
- Quer entender os Dockerfiles, não só executá-los. Já é confortável com Docker: não explicar camadas ou volumes; explicar decisões (base, rede, GPU, display, entrypoint).
- Já conhece ROS 2: usar como ponte (uORB se parece com tópicos; ENU x NED).

## Host (verificado em 2026-12-23)
- Docker Desktop 4.52, runtime `nvidia` disponível. `--network host` aqui é a rede da VM do Docker Desktop, não a do Ubuntu.
- WSLg ok. Há `/dev/dxg`, não há `/dev/dri`: OpenGL na GPU passa por Mesa d3d12 (testado, funciona com o Mesa do Ubuntu 24.04). Há também uma GPU Intel Arc: sem `MESA_D3D12_DEFAULT_ADAPTER_NAME=NVIDIA`, ela é escolhida.
- `px4io/px4-sitl-gazebo:v1.18.0` (681 MB comprimida, 2,2 GB no disco). GUI via WSLg abre com llvmpipe, RTF 1,0, ~3,5 núcleos.
- Nesta versão a imagem não traz `glxinfo`, apesar do que diz a doc.
- `PX4_HOME_LAT/LON/ALT` funciona com o Gazebo novo (testado no Rio). A doc só cita Gazebo Classic.
- `warehouse-drone` tem PX4 v1.16.2 e Agent v2.4.3; `wd/gz-spike:kisak` é um spike anterior de Mesa mais novo. Úteis para comparar, não alterar.

## Rota provisória (ajustar a cada registro de aprendizado)
1. Quem pilota o drone (mapa e experimento de remoção)
2. Nosso Dockerfile do PX4 + Gazebo, a partir do que a imagem oficial faz; `git init` e compose
3. GPU e janela no WSL2: sair do llvmpipe
4. QGroundControl em container; MAVLink e as portas 14550 e 14540
5. Primeira missão: planejar, enviar, executar
6. ROS 2: Agent, `px4_msgs`, `/fmu/*`, QoS, NED x ENU
7. Offboard: um planejador de rotas próprio em ROS 2 comanda o PX4 (interesse declarado do usuário), e os failsafes
8. Qualquer lugar do mundo: home, altitude, mundos, terreno
9. Missão final e o que muda no drone real

## Pendências
- `GLOSSARY.md` só quando o usuário usar os termos corretamente. Candidatos: autopiloto, GCS, SITL, lockstep, uORB, failsafe.

## Estado do curso
- Lição 2 entregue em 2026-12-23, testada de ponta a ponta. O usuário cria `docker/sim/Dockerfile` e `compose.yaml`; não criar por ele.
- O `.deb` `px4-gazebo` não está no Releases da v1.18.0, apesar da doc. Por isso o Dockerfile copia `/opt/px4-gazebo` da imagem oficial, fixada por digest.
- Build do zero: ~10 min (apt do Ubuntu lento, ~0,8 MB/s). Imagem `uav/sim:1.18.0`: 1,98 GB. `ldd` sem faltas.
- Abrir a lição 3 cobrando: sensores x estado, comandos de motor, `/default.sdf`.
- Lição do QGC: PX4 envia MAVLink para 127.0.0.1; redirecionar para o container do QGC e remover `NAV_DLL_ACT=0`.
- Lição 3 entregue em 2026-12-23, testada. CPU do container: ~310% (llvmpipe) para ~165% (RTX 4070). `gpus: all` sozinho fica em llvmpipe.
- O usuário versiona o repositório por conta própria (commits por lição). Não commitar por ele.
- Câmeras simuladas (servidor renderizando na GPU) ainda não testadas.

## Preparação da lição 4 (QGC), testado em 2026-12-23
- QGC v5.1.5: AppImage extraído no build (sem FUSE), usuário comum (recusa root), `chmod a+rX` na pasta extraída, 853 MB.
- `network_mode: service:sim`: QGC e PX4 dividem o localhost; conecta sozinho na 14550. Sem `NAV_DLL_ACT`, chega a `Ready for takeoff!`.
- QGC parado em voo: ~12 s depois, "Connection to ground station lost", Hold por 5 s, RTL e pouso.
- QGC parado à força deixa trava em `/tmp` e não volta ("second instance", porque é sempre PID 1). Resolvido com `tmpfs: /tmp`.
- No QGC, a confirmação do Takeoff exige segurar o botão; clique simples não age.
- Lição 4 entregue em 2026-12-23, testada (takeoff pela interface, failsafe e reconexão). Imagem `uav/qgc:5.1.5` já no cache.

## Cuidado ao testar
- NUNCA testar com o projeto compose `uav`: é o do usuário. Usar sempre `docker compose -p uavteste` e `down -v` só nele. Em 2026-12-23 um `down -v` meu apagou o volume `uav_qgc` do usuário (preferências e cache de mapas do QGC).
- O compose do usuário ainda tinha `PX4_PARAM_NAV_DLL_ACT: 0` depois da lição 4: o failsafe dele não deve ter agido. Conferir.

- Lição 5 entregue em 2026-12-23, testada pela interface (Ibirapuera, 470 m, pouso em casa; missão continua sem QGC com `COM_DLL_EXCEPT=1`). Ela já cobre `HOME_*`; o item 8 da rota fica com mundos e terreno.
- Próxima, item 6: ROS 2. O Agent pode usar `network_mode: service:sim` (porta 8888 no localhost).
- O repositório do usuário é público no GitHub. Nunca pedir para versionar `.env`, coordenadas ou dados pessoais; exemplos sempre com lugares públicos.
- Lição 6 entregue em 2026-12-23, testada: 50 Hz, QoS errado avisa, queda do Agent não afeta o voo e a ponte reconecta. Build do zero: 6 min, 966 MB. Tópicos versionados têm sufixo (`_v1`, `vehicle_status_v4`).
- Próxima: Offboard. Partir de `ros2/posicao.py` do usuário.
- Lição 7 (Offboard) entregue em 2026-12-25, testada: quadrado, varredura, nó morto, Agent parado, operador assumindo (via `px4-commander mode auto:loiter`, não pelo botão do QGC).
- O relógio do WSL2 do host recua ~2,4 s a cada 30 s (medido). Todo nó que comanda o PX4 usa timer `STEADY_TIME` e `timestamp` zero; sem isso, failsafe no meio da rota.
- Próximas opções: planejador com obstáculos (A*/RRT) em mundo do Gazebo; câmera simulada; o que muda no drone real.
- Lição 8 (A* no mundo `walls`) entregue em 2026-12-25, testada sem janela: margem 1,0 dá 50,3 m e 1,4 m reais do muro; 0,8 dá 32,7 m e 0,8 m. Linha reta bate.
- Próxima, pedida pelo usuário: o que muda no drone real, praticando como se fosse um. HITL exige placa de voo e, na v1.18, só Gazebo Classic ou jMAVSim, mantido pela comunidade; SIH roda a física na própria placa (`SYS_HITL=2`). Sem placa: SITL com PX4 e ROS 2 em redes separadas, perda e atraso no enlace, joystick, falhas de sensor. Perguntar se ele tem placa.
- 2026-12-26: o usuário também vai estudar em Mac ou Linux, pelo repositório remoto. Lições não podem supor WSL2/Windows; o que for específico de um sistema fica em arquivo separado e identificado. Hoje `compose.yaml` só sobe no WSL2 (`/dev/dxg`, `/mnt/wslg`, `/usr/lib/wsl`, `d3d12`).
- Usuário tem um Switch Pro Controller; Pixhawk do trabalho só mais adiante. Em campo aberto voa DJI com margem de 5 m.
- Portabilidade, verificado em 2026-12-26: as imagens base de sim, ros2 e python têm amd64 e arm64; o QGC tem `QGroundControl-aarch64.AppImage`, mas `docker/qgc/Dockerfile` fixa o x86_64. Falta separar no compose o que é do WSL2 e resolver as janelas no Mac (candidato: tela pelo navegador, noVNC).
- Lição 9 (controle pelo navegador, MANUAL_CONTROL) entregue em 2026-12-26. Testada com controle simulado, no Chrome do Windows; Switch Pro físico não testado. Tomada pelo stick exige 3 amostras seguidas no mesmo sentido: página a 50 Hz.
- Emular Pixhawk/Cube: não achei suporte no PX4. O ArduPilot emula o microcontrolador no Renode (STM32 H7), só para desenvolvimento, sem voo. Com a Pixhawk em mãos: SIH.
- Próxima, lição 10: mesmo projeto em Mac, Linux e WSL2. Depois: PX4 e ROS 2 em redes separadas com enlace ruim; percepção.
- 2026-12-26: o usuário pediu que eu prepare os arquivos Docker daqui em diante (antes ele os escrevia), sempre com `Dockerfile` e `Dockerfile.arm`. Quando não há diferença, o `.arm` é um link simbólico. Os `TODO` continuam no código Python.
- Máquina escolhida no `.env`: `COMPOSE_FILE` (wsl, linux, tela) e `DOCKERFILE`. Outras máquinas dele: Mac Apple Silicon e Linux com RTX 3060. A lição 9 deve ser feita em uma delas; o Switch Pro não foi reconhecido no Windows.
- Testado aqui: wsl (sem janela) e tela em amd64 (voo completo, Gazebo e QGC visíveis). Só na CPU, QGC e sim usam ~370% cada. Linux e Mac de verdade: não testados.
- 2026-12-26, no Mac (Apple Silicon): primeiro build real do bloco `tela` + `.arm`. O QGC morria (código 133) por falta de `libsm6` e `libice6` no `Dockerfile.arm`; a mensagem do Qt culpa `xcb-cursor0`, que estava lá. Corrigido e testado isolado: o QGC fica de pé. Voo completo e Switch Pro no Mac: ainda não testados.
- Lição 10 (redes separadas, `enlace/enlace.py`) entregue em 2026-12-26, testada no Mac com `-p uavteste`, sem QGC (`NAV_DLL_ACT=0`) e sem piloto. O repassador é em Python porque `netem` depende do kernel (existe no Docker do Mac; no WSL2 não verificado). Medido: limpo 36 s, atraso 300 ms 56 s, perda 30% ~50 s, corte 3 s retoma sozinho, corte 10 s vai a Return e retoma Offboard 18 s após a queda. Conserto (idade da posição > 1 s, sair) testado.
- O exercício é o conserto em `ros2/voo.py`; não aplicar por ele. WSL2 e Linux: lição 10 não testada.
- Lição 11 (percepção com lidar 2D) entregue em 2026-12-26, preparada e testada no Linux nativo do usuário (Ubuntu 26.04, RTX 3060, Docker Engine). Voos sem janela e sem QGC (`NAV_DLL_ACT=0`). Os blocos de código da lição foram extraídos do HTML e voados: 3 voos completos, ~80 m, ~105 s, mínimo de 0,81 a 0,87 m do muro. Com o sim sem janela, ~70% de um núcleo.
- O lidar vai do Gazebo ao ROS 2 pelo serviço `lidar` (`ros_gz_bridge`), nas redes `voo` e `bordo`. O PX4 v1.18 não publica `obstacle_distance` em `/fmu/out`. `GZ_PARTITION` igual nos dois containers é obrigatório.
- Bússola: no PX4 v1.18 com Harmonic, a componente leste do campo chega espelhada (FIXME em `GZBridge.cpp`), e a proa erra cerca do dobro da declinação (45° em São Paulo, 6° em Zurique). Não há parâmetro que corrija: `EKF2_DECL_TYPE=0` ignora `EKF2_MAG_DECL`, 2 o sobrescreve com a tabela, e `CAL_MAG0_ROT/YAW` é ignorado (sensor interno). A versão inicial da lição 11 ensinou `DECLINACAO=24`, errado; corrigido na 11 e explicado na 12. Com lidar, decolar de Greenwich (51.4779, -0.0015): erro de 0 a 2°. Rever ao trocar PX4 ou Gazebo.
- Com o nariz fixo a leste, o trecho para oeste cai no setor cego de 90° (0,16 a 0,29 m do muro, uma batida). Sem a regra da idade, a varredura velha vira paredes fantasmas e termina em `não existe rota`.
- O `voo.py` dele conta ciclos a 10 Hz; se a frequência do timer mudar, os limites mudam junto.
- Para testes em paralelo: uma cópia do projeto por `-p uavtesteN`, com sub-rede, `UXRCE_DDS_AG_IP` e porta 8000 próprias. Quatro simulações juntas rodam bem nesta máquina.
- Próximas opções: câmera de profundidade ou lidar 3D; missão final; limite de espera e decisão de missão.
- Linux com Wayland: o socket do Xwayland é `srwxrwxr-x 1000:1000`, e o QGC (`piloto`, uid 1001) levava `Permission denied`, com a mensagem enganosa do Qt sobre `xcb-cursor0`. Corrigido com `group_add` em `compose.linux.yaml`. Janelas do QGC e do Gazebo testadas, na GPU.
- Lição 11 concluída em 2026-12-26. No `voo.py`, o usuário corrigiu a ordem da proteção do enlace; `ve()` ainda roda antes da checagem do lidar mudo. É o passo 1 da lição 12.
- Lição 12 (mapa que marca e limpa, RViz, espera sem rota) entregue em 2026-12-26. Código extraído do HTML e aplicado ao `voo.py` do usuário: 2 voos com a porta fechando e abrindo, 1 com lidar mudo, todos ok, mínimo de 0,92 m. Custo: ~4 ms por varredura, A* sem saída ~41 ms. O usuário precisa trocar o `.env` (Greenwich, sem `DECLINACAO`).
- Lição de método: medir a grandeza corrigida durante todo o voo, não só ver o voo dar certo. O erro da bússola passou porque os voos terminavam.
- Lição 12 concluída em 2026-12-26; `voo.py` e `mapa.py` do usuário conferidos por leitura e autoteste, sem voo meu. Medido no `mapa.py` dele, com um raio que acerta 1 de 4 varreduras: `PASSOU=-1` mantém o obstáculo visível 75% do tempo; `-2` ou `-3`, 0%.
- Lição 13 (câmera de profundidade, `x500_depth`, mapa de cubos) entregue em 2026-12-26, escolhida pelo usuário antes do limite de espera. Código extraído do HTML e voado 3 vezes (2 com o galho a 5,05 m, 1 a 3,05 m), mínimo de 0,9 m dos muros. O usuário cria `ros2/mapa3d.py` e altera `voo.py`; `ros2/mostra3d.py`, o serviço `camera` e a vista 3D em `rviz/mapa.rviz` estão prontos. Mac e WSL2: não testados.
- Medido: imagem 640x480 a 29 Hz entre containers, ~8 ms por imagem no mapa, 99,7% dos cubos (fora do chão) a até 25 cm da superfície real. O lidar 2D via o galho em 37 de 81 varreduras, só com o drone inclinado.
- O Gazebo caiu uma vez ao subir (segfault em `gz::transport`); recriar o `sim` resolveu.
- Próximas opções: limite de espera e decisão de missão; A* em 3D (passar por cima do galho); só avançar para onde a câmera já olhou; missão final.
- Lição 13 concluída e commitada em 2026-12-28 (`dbcd7f1`, a pedido do usuário). No mundo parado, só 0,2 de 78 m passam por cubos nunca vistos: o usuário tinha razão ao não ver ameaça estática.
- Lição 14 (olhar antes de ir) entregue em 2026-12-28. Prontos: `ros2/vigia.py` (metros às cegas), `ros2/surpresa.py DISTANCIA` (poste na quina) e a ponte `SpawnEntity` no serviço `camera` (o objeto é criado, mas a resposta não volta). O usuário altera `voo.py`.
- Defeito meu na lição 13: a imagem era anotada com a orientação do ciclo, não a da chegada. Sob carga e girando, um fantasma caía no destino e o drone travava em `sem rota` (4 de 5 voos); guardando imagem, posição e orientação juntas, 5 de 5 terminaram.
- Medido, 3 voos por caso: poste a 1,3 m toca com ou sem a regra; a 1,8 m, 0,53 a 0,59 m sem e 0,66 a 0,86 m com; a 2,5 m, 0,78 a 0,91 m com.
- Lição de método: um sucesso isolado enganou (0,48 m); só a repetição mostrou que a 1,3 m a regra não salva. No máximo 3 simulações com câmera em paralelo; com 5, a imagem cai para ~6 Hz.
- Próximas opções: limite de espera e decisão de missão; velocidade conforme a distância livre; A* em 3D; missão final.
- Lição 14 concluída em 2026-12-29. O usuário quer chegar a obstáculos dinâmicos e acha o planejamento muito reativo. Caminho sugerido: velocidade conforme a distância livre, depois objeto em movimento.
- Lição 15 (velocidade pela distância do alvo) entregue em 2026-12-29. Abre com a hipótese do usuário (mudar o `PASSO`), que ele pediu para virar atividade: em voo, metade do passo deu 114 s contra 101 s. O usuário altera `planejador.py` (`reta_livre`) e `voo.py` (`avanca`, `tenho_caminho`, fim da rota). `ros2/vigia.py` agora informa a velocidade.
- Medido: `LONGE = 3`, 3 voos de 62 a 66 s, mínimo de 0,68 m do muro, pouso a até 0,3 m do destino. `LONGE = 5`: só 7 s a menos, inclinação de 38° e queda de 2 m na largada. Exigir só distância no fim ainda passava 0,8 m do destino; é preciso exigir velocidade baixa também.
- Próxima, desejo do usuário: obstáculo em movimento (estimar velocidade a partir do mapa ou de imagens seguidas).
