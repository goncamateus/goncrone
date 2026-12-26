# Protege o nó contra enlace mudo

Consertou o `voo.py` com solução própria: conta ciclos sem posição (mais de 10, a 10 Hz) em vez de medir tempo. Identificou o `HEARTBEAT` como o sinal que some quando só o QGC fecha, o que corrige a confusão do registro 0010. Sobre sair do nó, disse que isso ativa o failsafe; faltou que o silêncio já o ativa, e que sair impede o Offboard de ser retomado quando o enlace volta.

**Implications**:
- Sinais de vida: consolidado o heartbeat; ainda cobrar, espaçado, que o failsafe é temporário e o modo pedido continua guardado.
- Pronto para percepção: a regra da idade do dado vale igual para o sensor de obstáculos.

Confirmou em voo, com QGC: corte de 10 s, failsafe e pouso, sem retomada. O Offboard só volta quando ele roda o nó de novo.
