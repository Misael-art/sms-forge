# Guardiões de Algol · prova de direção no Master System

Candidata independente. Começa no acerto confirmado e repete após a saída de luz.
O espaçoporto e a queda não estão gravados no especial. A arena deverá retomar
a posição do defensor, resolver dano, chão e eventual KO. A v004 continua intacta.

## Como rever

O primeiro ciclo mostra Hades. Esquerda escolhe Alis como defensora e direita
volta para Hades. Selecione durante a invocação. Após o início da pré-carga
no campo 340, a mudança de personagem fica para o próximo ciclo. Botão 1
escolhe o corte diagonal e botão 2, a dispersão radial. Os dois usam o mesmo
recuo. No intervalo, os botões também antecipam a repetição.

## Decupagem NTSC

| Campos, base zero | Atuação | Som e luz |
|---|---|---|
| 0–39 | Olhar de Alis, “MEUS AMIGOS...” | Frase ascendente e brilho no olhar |
| 40–79 | Odin | Acento e recuo no 70 |
| 80–129 | Noah | Descarga em quatro acentos a partir do 110 |
| 130–229 | Myau, noz, transformação e mergulho | Ataques no 150 e 170, voo, pena em sprite |
| 230–269 | A pena encontra Alis | Resposta aguda com menos percussão |
| 270–349 | “POR ALGOL!”, arco final | Ascensão e pausa nos campos 345–349 |
| 350–419 | Defensor, peito arqueado, cabeça em recuo, saída | Clarão no 350, queda tonal e cauda no 408 |

## Reutilização

A regra de [impacto do projeto](../../doc/padrao_moveset_especiais.md) vale
também aqui. O atacante controla o efeito. O ID do defensor seleciona um par
de bancos de quatro poses. Alis vem do elenco. Hades é um estudo mitológico
original com ID local 0xFE, fora da seleção. Identidade sem ficha não herda
o desenho de outro lutador. A chamada do piloto fixa o defensor antes do
primeiro pacote. Para outro especial, conservar o ponto de contato, a
paleta HIT e a paridade das páginas, ou reempacotar os campos de transição.
Ainda falta o chamador da luta. Nenhum sprite de gameplay foi alterado.

O filme ocupa 224 × 112 no sinal de 256 × 192. A legenda usa Barlow em
tiles de 8 × 8. Duas páginas de 175 padrões, 174 úteis, alternam as telas.
O VDP recebe 656 bytes de padrões, mapa ou legenda por campo de carga,
além de 76 bytes de SAT e 16 de CRAM. Não se desliga o vídeo entre poses.
A partitura em score.py escreve os três tons e o ruído do PSG por campo.
O arquivo fontes.json identifica as artes do projeto e os estudos separados
de reação produzidos com a ferramenta integrada de imagem.

## Reprodução no checkout

Usar o ambiente do wrapper, um processo por vez e o protocolo de capacidade
da raiz. Os arquivos fonte privados são locais e têm hashes obrigatórios.
Na raiz, com o ambiente carregado e os caminhos de saída novos, executar em ordem

```bash
p=SMS_projects/master_of_fighters
r=$p/tools/algol
w=tools/sms_wrapper
export PYTHONPATH="$PWD/$w" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python "$r/pack.py"
python "$w/build_inner.py" --project "$p" --manifest "$p/out/diagnostics/algol_sms01/build.json" --build-dir "$build"
python "$r/prova.py" "$build/rom/master_of_fighters.sms" "$qa"
python "$r/apresentar.py" "$qa"
python "$w/audit_audio.py" --project "$p" --wav "$qa/Algol.wav"
python "$r/prova.py" "$build/rom/master_of_fighters.sms" "${qa}_perf" performance
```

A medição independente aquece o executor em tempo real e conserva o piso
por janela. O vídeo de revisão usa o RGB do Emulicious ampliado por vizinho
mais próximo, áudio do monitor privado e ganho fixo. O vídeo não mede FPS.
A contagem do jogo avança durante os 420 campos de atuação. A pausa entre
repetições, fora do especial, não faz parte da janela de desempenho.

## Registro de 15/12/2026

Na [sessão de captura](../../out/qa/algol_sms02/sessao.json) do Emulicious
NTSC, os 420 estados seguiram o mapa de campos e a seleção por controle
mudou o efeito e a vítima. A rota de áudio privada forneceu 309.098 amostras
a 44.100 Hz para o recorte. O pico do PCM sem ganho foi 1.752. A auditoria
de som passou no piso padrão. A primeira janela do teste simultâneo à carga
externa ficou abaixo do piso, com 55,629670 e 59,171890 FPS nas duas janelas.
Na [repetição independente](../../out/qa/algol_sms02_perf/fps.json) com o
mesmo SHA, 59,120814 e 59,207773 FPS. As duas sessões foram fechadas.
O dado mais baixo continua registrado. Não se atribui a queda a uma causa
única. Teste no host Linux com 14,5 GiB de RAM, uma carga do projeto por vez
via Fôlego, limites de 650 MiB para pacote e build e 1.040 MiB para captura.
A seleção artística do material e a aceitação do ritmo aguardam o diretor.
