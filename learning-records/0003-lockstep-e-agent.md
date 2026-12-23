# Lockstep e papel do Agent entendidos; estado x sensores ainda não

O usuário explica por que o relógio congela sem o Gazebo e que o ROS 2 chega ao PX4 pelo Agent (sem lembrar o nome uXRCE-DDS, o que é só vocabulário).

**Evidence**: resposta livre, sem consulta, a duas perguntas após a lição 1.

**Implications**:
- Acredita que o Gazebo envia o *estado* do drone. Ele envia leituras de sensores; quem estima o estado é o PX4 (EKF2). Corrigido na abertura da lição 2, sem evidência ainda. É essencial para o drone real, onde ninguém fornece a posição verdadeira.
- Não citou o caminho de volta (comandos de motor). Cobrar de novo.

**Atualização (após a lição 2)**: descreveu sem consulta sensores → PX4 e velocidade dos motores → Gazebo, e explicou o `/default.sdf` pela variável vazia. As duas lacunas acima estão fechadas. Nova dúvida, espontânea: velocidade x torque dos motores, com menção a "rosbridge" nesse caminho. Verificar se separa Gazebo Transport de ROS.

Também justificou o `ENTRYPOINT ["px4-gazebo"]`. Confundiu a função do OpenCV (análise de movimento) com codec (GStreamer); corrigido na conversa.
