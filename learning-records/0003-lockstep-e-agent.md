# Lockstep e papel do Agent entendidos; estado x sensores ainda não

O usuário explica por que o relógio congela sem o Gazebo e que o ROS 2 chega ao PX4 pelo Agent (sem lembrar o nome uXRCE-DDS, o que é só vocabulário).

**Evidence**: resposta livre, sem consulta, a duas perguntas após a lição 1.

**Implications**:
- Acredita que o Gazebo envia o *estado* do drone. Ele envia leituras de sensores; quem estima o estado é o PX4 (EKF2). Corrigido na abertura da lição 2, sem evidência ainda. É essencial para o drone real, onde ninguém fornece a posição verdadeira.
- Não citou o caminho de volta (comandos de motor). Cobrar de novo.
