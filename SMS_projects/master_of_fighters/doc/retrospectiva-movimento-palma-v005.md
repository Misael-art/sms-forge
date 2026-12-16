# Palma V005 · Como revisar movimento e combos

A [regra de jogo](11-gdd.md), o [orçamento de cena](13-spec-cenas.md)
e a [implementação](15-tdd.md) têm responsabilidades diferentes.
A [decisão de integração](decisions/2026-12-15_passos_v005.json) liga os
resultados ao binário. Use esta retrospectiva para escolher o teste de
regressão quando o próximo lutador entrar.

## O que os ensaios ensinaram

| Sintoma ou dúvida | Decisão | Teste que distingue a causa |
| --- | --- | --- |
| Um comando parece percorrer mais do que o previsto | Separar a caminhada do primeiro toque e o deslocamento iniciado no segundo | No teste C, medir só o segundo. No emulador, registrar o par de pivôs, a duração dos dois toques e o momento em que a velocidade cai. |
| Uma sequência especial também começa com duas direções | Ler o gesto completo antes da locomoção. Uma direção mantida só tem uma borda de entrada | Alternar toque, manutenção, soltura, direção oposta, mudança de frente e bloqueio pela magia. Repetir em ambos os controles. |
| Recuar parece teletransporte | Usar exposição de recuo, pequeno deslocamento vertical visual e aterrissagem com desaceleração | Observar pés, cabeça, trajetória e distância no framebuffer. Confirmar que o lutador ainda pode ser atingido. |
| A poeira viaja junto com o lutador | Separar a origem no piso da coordenada do corpo. A segunda arrancada abre outra marca | Observar a primeira marca depois de o pé sair, o recorte espelhado, o fim e a recomposição do chão. Procurar resíduos depois de um contato ou efeito de magia. |
| O encontro vira uma parede invisível | Apenas quem caminha contra um rival passivo inicia o arrasto. Os dois pés mantêm sua cadência durante a resistência | Medir os dois pivôs juntos. Conferir uma pausa no meio da arena, outra no canto, inversão da pressão e oposição simultânea. |
| O teste esperava pressão ativa no canto | Separar o instante de transporte do instante de limite | Registrar a propriedade da pressão antes da borda. Na parede, exigir que o dono volte a zero e a separação permaneça válida. |
| O texto aparece no lado da vítima | Ler os golpes recebidos pelo adversário e creditar ao controle atacante | Fazer P1 atacar no canto direito e P2 no esquerdo. Em ambos, verificar a coluna do HUD e o canto oposto. |
| O primeiro golpe polui a tela | Guardar internamente o acerto e abrir o contador só no segundo golpe sem recuperação | Comparar a vida, o instante de recuperação e as quatro células na VRAM antes e depois. Conferir a limpeza completa. |
| Pássaros e placar disputam a mesma linha | Dar uma faixa fixa ao placar e manter os pássaros na faixa seguinte | Acompanhar os quatro cantos do indicador durante e depois da passagem. Verificar também o medidor SUPER. |

## Como repetir a prova

1. Use o manifesto do recibo oficial e um diretório novo sob
   `out/candidates/`. Preserve a candidata e a ROM nominal anterior.
   Verifique a identidade das entradas, os bancos, a linha de fundo e as
   reservas antes de reutilizar qualquer índice de tile.
2. Execute [o teste nativo](../tools/test_alis_control.c) com os defines do
   manifesto e `MOF_DUEL_HOST_TEST`, ligado a `src/duel_combat.c`.
   Ele exercita as duas orientações, a fila cheia, a troca de proprietário
   da pressão, a parede e um placar com duas casas. A dupla de ataques reais
   precisa ser conferida no emulador.
3. Na raiz do jogo, o [roteiro dos controles](../tools/fighters_title/prova_passos_v005.py)
   recebe o diretório do build e um diretório novo para a sessão.
   O roteiro abre Versus pelo menu, usa os dois controles, observa MFD1,
   lê o HUD na VRAM e verifica se a vítima chegou a recuperar o controle.
   Capture o primeiro acerto mesmo sem texto. A evidência negativa é parte
   do requisito. Uma sessão independente reproduz os mesmos comandos no
   binário nominal, com os argumentos `official movie` e o nome da pasta
   de controle irmã. O [multiplexador](../tools/fighters_title/midia_v005.py)
   usa o RGB do emulador e a gravação do monitor isolado.
4. Use diretórios separados para o pacote de FPS e o de captura. Ambos têm
   publicação imutável por sessão. Confirme SHA, entradas efetivamente
   consumidas, recortes dos cantos, áudio, vídeo e encerramento da sessão.
   Um ACK do controle só confirma que o emulador recebeu o comando.
5. Mantenha separados o campo VDP, a atualização lógica e a apresentação
   concluída. Um campo com publicação parcial de MFD1 fica fora da leitura
   de pivôs. O tempo dele continua na janela de desempenho. Um quadro pode
   perder o prazo de apresentação mesmo com zero estouros de VBlank.
   Compare a rota em repouso, a travessia e o contato em movimento. O mínimo
   é 58 FPS em cada janela válida, com meta de 60. Preserve as janelas ruins.

## Onde a V005 perde tempo

No Jupiter, o build do SDCC e o Emulicious NTSC usaram o Fôlego em
série. Reserva de 4 GiB de RAM e 10 GiB de disco. O limite preventivo
foi 90 °C para trip passivo de 100 °C. A maior leitura durante a
compilação oficial foi 76 °C. O corredor de 118 sondas conservou
20 bytes de folga. O áudio isolado da amostra de Palma passou na
auditoria. O vídeo usa amplificação de escuta e mantém o tempo original.

O [verificador da gravação](../tools/fighters_title/conferir_passos_v005.py)
compara os cantos do framebuffer com as capturas de referência e confere
o contador de apresentações contra as perdas de C7DE.
Na [rota oficial](../out/qa/mof_passos/filme/session.json), os dois dashes
perderam cinco oportunidades de apresentação. O primeiro atraso tinha
o plano pronto na linha 202 e o prazo na 201, com oito tiles para
transferência. Os quatro maiores atrasos ocorreram junto aos impactos.
Cada um consumiu dois intervalos adicionais. São observações de tempo,
sem atribuir todo o custo ao HUD. O tremor visual do defensor reduziu
a separação desenhada a 22 px. Para medir a colisão ao caminhar, use
os dois atores em locomoção e confira os 24 px.

Na [experiência de leitura de direção](../out/qa/mof_passos/tempo/session.json)
a rotina curta reproduziu o estado da interpretação completa em 8.192
casos nativos. O banco 63 passou de 15.054 a 16.108 bytes. Com as mesmas
entradas até o campo 1413 inclusive, os dashes ainda perderam cinco
apresentações e o combo de P1 perdeu 18. A volta perdeu três, ante zero.
A pressão do botão de P2 diferiu em um campo no ensaio guiado por estado.
Evite atribuir a diferença de tempo do segundo combo só à rotina.
O ensaio ficou fora da ROM oficial.

Para a próxima otimização, compare os [prazos por campo](../out/qa/mof_passos/filme/prazos.json)
com o registro de entradas. Meça separadamente a passagem pela regra
de contato, a preparação das poses e a carga de tiles. Confirme os
quadros de contato, a resposta aos comandos, o áudio e o limite de
VBlank antes de promover uma nova rotina. Preserve o hitstop previsto,
a imagem completa e as janelas originais para comparação.

## Aplicação em Hayato

Use o [prompt da revisão](prompt-revisao-hayato-kenseiden.md) para comparar
a marcha, o contato e a recuperação de Hayato com Alis. O controle de
referência é H02. A rota desta entrega usa Alis e Eco de Alis. A aprovação
de Hayato depende de ensaios próprios com seu repertório e sua arte.
