# Papéis do stack: PX4 e missão entendidos, laço com o Gazebo ainda vago

Depois da lição 1, o usuário separa corretamente quem planeja a missão (QGC) de quem a guarda e executa (PX4), e já não descreve o MAVLink como ponte com o ROS 2. As duas correções previstas em LR-0001 estão encaminhadas.

**Evidence**: explicação livre, com as próprias palavras. Palpites antes da lição: decola sem QGC, sim (capaz, mas recusado por padrão); decola sem ROS 2, não (errado); Gazebo morre, nada acontece (errado).

**Implications**: retomar nas próximas lições, sem dar por sabido:
- Gazebo ficou em "faz a simulação": falta o laço sensores/motores e o relógio (lockstep).
- uXRCE-DDS não foi citado: falta dizer como o ROS 2 chega ao PX4.
- MAVLink descrito como restrito a planejador e PX4, e "microserviços" lido como arquitetura de software. São subprotocolos sobre mensagens. Retomar na lição do QGC.
- QGC visto só como planejador: falta a supervisão (telemetria, parâmetros, failsafe por perda de link).
- Interesse declarado: testar algoritmos de planejamento de rotas em ROS 2. Usar como fio condutor das lições de ROS 2 e Offboard.
