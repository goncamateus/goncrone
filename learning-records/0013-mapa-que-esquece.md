# Mapa que marca e limpa

Concluiu a lição 12. Os dois `TODO` do `mapa.py` passam no autoteste (5/5), e o `voo.py` agora verifica a idade do enlace e do lidar antes de usar a varredura.

Na pergunta final, associou corretamente `TETO` baixo a ambiente dinâmico. Propôs `PASSOU` mais forte ali, sem citar o custo: apagar obstáculos finos, vistos só em parte das varreduras. Concluiu que em ambiente estático o mapa não seria necessário, misturando "nada se move" com "já sei onde tudo está".

**Implications**:
- Cobrar, espaçado: `TETO` decide a demora para esquecer; a razão `BATEU`/`PASSOU` decide quantos acertos mantêm um obstáculo.
- Cobrar a assimetria dos erros: falso ocupado custa tempo, falso livre custa uma batida.
- Separar estático de conhecido antes de falar em SLAM ou localização.
