# Guardiões de Algol · planos ilustrados no Master System

Piloto independente do especial de Alis, reproduzido após o acerto confirmado.
A luta ainda deve chamar a sequência, reassumir os lutadores, resolver a
queda, o dano e o eventual KO. A v004 oficial e os sprites de jogo foram
preservados.

## Rever no Emulicious

Abra [a candidata](../../out/candidates/algol_sms04/rom/master_of_fighters.sms).
O primeiro confronto é Alis contra Hayato. Durante o chamado, esquerda e
direita percorrem os nove IDs de encontro e mostram o novo nome brevemente.
O botão 1 escolhe o corte e o botão 2 ativa o pulso radial. O piloto repete
a cena. Após o contato, a troca de defensor vale para a próxima apresentação.

## Decupagem NTSC

| Campos a partir de zero | Plano | Movimento e acento |
|---|---|---|
| 0–109 | “MEUS AMIGOS...” | Alis abre os olhos em dois tempos. O diadema fica firme. |
| 110–219 | Odin | A luz converge no ponto de emissão, com disparo e recuo em 177. |
| 220–329 | Noah | Pulsos no cajado. Acentos em 277, 284, 293 e 303. |
| 330–429 | A noz de Laerma | Myau fecha os olhos. A luz sobe antes da revelação. |
| 430–539 | Transformação | As asas se abrem do centro. As pontas oscilam e as partículas passam. |
| 540–629 | O retorno | A pena cruza à esquerda de Alis. O cabelo acompanha o vento. |
| 630–729 | “POR ALGOL!” | Alis concentra a força. A luz acompanha a lâmina. |
| 730–819 | Arco da Espada Laconiana | Crescendo e pausa sonora entre 811 e 819. |
| 820–929 | Oponente | Clarão e ataque do PSG em 820. Recuo, dissipação, saída. |

A duração passa de 420 para 930 campos. O palco usa 256 × 192 e mantém o
enquadramento ilustrado de 224 × 112. Cada plano permanece de 90 a 110
campos, com sobreposição de entrada de até 28 campos. A música preserva o
motivo da guia com novas durações, respostas agudas, baixo, arpejos e
acentos de ruído escritos para os três tons e o ruído do PSG.

## Construção e fronteiras

* A tela anterior limitava os desenhos a 174 padrões por página. No plano
  mais caro, 16% dos pixels indexados mudavam por aproximação de blocos.
  A revisão reserva um padrão exato para cada uma das 392 células do quadro.
  A prova de ida e volta decodifica os quatro planos e exige igualdade de
  todos os índices. A redução da arte fonte para as tintas físicas é anterior
  a essa prova. Cada material usa tintas estáveis, sem difusão de erro.
* A PNT única fica em 0x3800. Padrões 0–32 guardam fundo vazio e efeitos,
  33–54 são letras, 55 é o brilho e 56–447 formam a ilustração. Durante uma
  entrada, cada grupo de até 14 padrões troca de tinta pela PNT no mesmo
  VBlank. Na sustentação, somente pequenos recortes móveis são regravados.
  Cada lote ocupa 448 bytes de padrões e 28 de mapa. Somam-se a estes 64
  bytes de legenda, 76 de SAT e 32 de CRAM. Há 11 escritas PSG por campo.
  As partículas, a pena, o brilho e o corte usam sprites. Olhos, asas e
  cabelo usam alterações locais no fundo. O display permanece ligado entre
  os planos do especial.
* O ID vem de `players[attacker ^ 1]` na ordem de
  [roster_encounter.h](../../inc/roster_encounter.h). A atuação é do
  defensor e o efeito é do golpe. O modo de revisão permite mudar o
  adversário até o contato e fixa sua identidade no campo 820. Alis também
  pode receber o especial em espelho. Cada oponente tem um retrato próprio
  de reação com animação localizada. A arte de Dr. Social aqui é um retrato
  cinematográfico. O congelamento dos sprites de jogo permanece vigente.
* [Fontes e prompt](fontes.json) identificam a arte do projeto e a prancha
  de reações da ferramenta integrada de imagem. [Relatório de conversão](../../out/diagnostics/algol_sms04/report.json)
  e [marcas de atuação](../../out/qa/algol_sms04/marcas.json) se referem
  apenas à candidata.

## Reprodução

Na raiz, use o ambiente do wrapper, os recursos privados do projeto e o
protocolo de capacidade do host. Reserve diretórios novos em `build` e `qa`.
Execute em série.

```bash
p=SMS_projects/master_of_fighters
r=$p/tools/algol
w=tools/sms_wrapper
export PYTHONPATH="$PWD/$w" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python "$r/pack.py"
python "$w/build_inner.py" --project "$p" --manifest "$p/out/diagnostics/algol_sms04/build.json" --build-dir "$build"
python "$r/prova.py" "$build/rom/master_of_fighters.sms" "$qa"
python "$r/apresentar.py" "$qa"
python "$w/audit_audio.py" --project "$p" --wav "$qa/Algol.wav"
python "$w/audit_cutscene_timing.py" --project-root "$qa" --manifest "$qa/marcas.json"
python "$r/prova.py" "$build/rom/master_of_fighters.sms" "${qa}_roster" roster
```

A gravação de revisão amplia o framebuffer por vizinho mais próximo e aplica
ganho fixo ao áudio do monitor isolado. A análise de áudio usa o PCM sem
ganho. O desempenho vem de duas janelas do contador da ROM, separadas da
gravação. A pausa de repetição do piloto fica fora da cena.

## Registro local da candidata de 15/12/2026

No Linux, 14,5 GiB de memória, um processo de produção por vez, sessões
privadas pelo wrapper e Fôlego com reserva de 1.070 MiB de RAM e 510 MiB
de disco. A [sessão principal](../../out/qa/algol_sms04/sessao.json)
registrou 930 campos, VCount de saída máximo de 242 e nenhuma perda
observada. As duas janelas ficaram acima de 59,62 FPS. O monitor isolado
registrou 93% de atividade no recorte. Clarão e retorno do som no campo
820. A [segunda sessão](../../out/qa/algol_sms04_roster/sessao.json)
percorreu os nove IDs pelos controles. A [prancha](../../out/qa/algol_sms04_roster/defensores.png)
combina capturas do mesmo instante de cada reação. As duas sessões foram
encerradas. Aprovação de direção e integração com a luta seguem pendentes.
