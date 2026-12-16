# Revisão de Hayato de Kenseiden em Master of Fighters

Assuma a direção de pixel art, animação e jogabilidade de Hayato no projeto
`SMS_projects/master_of_fighters` do SMSForge. Trabalhe em português.
Quero ver Hayato controlar a distância, antecipar o compromisso do ataque e
recuperar a guarda com peso. O jogador precisa reconhecer a intenção antes
do contato e enxergar a oportunidade de resposta de Alis. Use a qualidade
visual da Alis em Palma como régua e preserve a personalidade de Hayato.

Entregue uma candidata jogável e provas do Emulicious. Comece registrando
a ROM oficial que encontrou e seu SHA-256. Conserve os aceites existentes.
Deixe a promoção à ROM nominal para depois da minha validação visual e de
jogabilidade. Trabalhe só no recorte de Hayato e nas correções compartilhadas
indispensáveis, com regressão de Alis.

## Antes de desenhar

1. Diga `[Contexto SMS Carregado]`. Leia as instruções da raiz e do jogo,
   `tools/sms_wrapper/RTK.md` e a continuidade do checkout. Use a raiz
   registrada, o wrapper, o ambiente gerenciado e o Fôlego quando disponível.
   Uma carga pesada por vez. Preserve modificações locais e binários anteriores.
2. No jogo, leia `doc/10-memory-bank.md`, `doc/11-gdd.md`,
   `doc/13-spec-cenas.md`, `doc/00-diretrizes-agente.md`, `.mddev/project.json`,
   `doc/12-roteiro.md` e `doc/15-tdd.md`. Confira o manifesto usado no recibo
   de `out/build_record.json`. O ponto de partida da V005 é
   `.mddev/alis_v005_build.json`. Confronte as revisões com o código em uso.
3. A partir de `tools/sms_wrapper/.agent/`, use `workflows/playable-fighter.md`,
   `workflows/artwork-to-rom-lifecycle.md`, `workflows/art-review.md` e as
   skills `sms-fighter-direction`, `sms-pixel-translate`, `sms-sprites-metasprite`,
   `sms-sprite-animation`, `sms-fight-input-proof`, `sms-recipe-animacao-impacto`,
   `sms-vram-vblank-budget` e `sms-gameplay-experience-review`. Confira os
   arquivos atuais. A referência para QA são os workflows centrais de sessão
   isolada e de QA, com SMS_GLOBAL §§93, 94, 133 e 136.
4. Abra a [folha de identidade aprovada](../data/source_art/concept_art/hayato/hayato_concept_sheet_v2_harmony_proposal.png).
   Seu SHA-256 é `a8dc147836a8c703ecdda0a4bce87d2cd41efa6abaff6f55340a04bb3fccdf95`.
   Confira o registro em `approved_records` e o recibo
   `data/source_art/sprite_studies/hayato/repertoire_20261128/source-receipt.json`.
   Use as artes fornecidas e aprovadas pelo projeto. Se faltar uma fonte,
   identifique a lacuna antes de redesenhar aquela pose.
5. Leia a [lista de golpes](command-list-hayato-kenseiden.md), a
   [ficha editável](ficha_tecnica_hayato_h1.docx), o
   [PDF](../out/qa/hayato_versus_h1/ficha_tecnica_hayato_h1.pdf) e o
   [contrato](../out/qa/hayato_versus_h1/ficha-h1-contrato.json). Os nomes
   históricos contêm H1. O contrato identifica a edição H5. Diferencie a
   avaliação do primeiro piloto, as 17 tiras adicionais e as poses que a
   ROM de hoje realmente publica. Confira a lista contra `src/fighter_hayato.inc`,
   `tools/pack_hayato_ground_atlas.py`, `tools/pack_hayato_versus_pilot.py` e
   os módulos ativos do duelo.

## Primeira entrega para revisão

Grave o Versus atual com Hayato no controle 1 e Alis no 2. Repita a entrada
com os lados invertidos após um cruzamento em jogo. Conserve o mesmo
cenário, distância e ritmo na comparação. Mostre guarda, dois passos,
parada, agachamento, salto e pouso, o corte curto H02, defesa e resposta
de Alis. Inclua um erro por distância. Marque em quais campos o problema
aparece e identifique se vem do desenho, do pivô, da paleta, da entrada,
da carga em VRAM ou da pose escolhida pelo runtime.

Use H02 como controle. As seis exposições aceitas são R01 a R06. A H5
documenta R03 no contato, 12 PV em acerto, limite histórico de 38 px
contra Alis em pé e erro a 39 px. Refaça as medições e registre diferenças
com a ROM de partida. Verifique se a guarda aparece na mesma publicação do
contato e se a resposta de Alis cabe antes da recuperação. Uma caixa ativa
com o desenho ainda recuado é defeito mesmo que o dano esteja correto.

Construa primeiro uma troca curta com a nova locomoção e H02 preservado.
Mostre lado a lado a versão atual, a proposta na escala nativa e a execução
da candidata. Se uma mudança de identidade, proporção, pose aprovada ou
balanceamento for necessária, destaque-a para decisão. Continue os testes
independentes e a preparação das outras famílias.

## Direção gráfica e atuação

- Compare com a [prancha de Alis](../out/diagnostics/alis_cel/prova.png)
  e com a própria ROM. Os 53 px em pé e 36–37 px abaixada são referências
  históricas de Alis. Calcule a altura de Hayato pela proporção do elenco.
  Meça da sola ao topo anatômico, anotando cabelo e equipamento à parte.
  Marque solo, quadril, ombros, cotovelos, punhos, joelhos e pés. Verifique
  alcance visual e orientação dos acessórios nas duas direções.
- Preserve o cabelo preso, o quimono branco, a faixa vermelha, o hakama
  vermelho-alaranjado e a silhueta da katana. Construa sombra, base e luz
  por material na paleta física do SMS. Revise rosto, franja, mãos, bordas
  do branco e contato da roupa com o chão a 1× e em ampliação inteira.
  Evite granulado na pele, branco estourado, membros fundidos e brilho que
  troca de lado no espelhamento. Registre a convenção da mão dominante.
- A respiração deve partir da base e chegar à roupa. Na marcha fixe o pé
  de apoio. No agachamento abaixe a cabeça junto com o quadril. No salto,
  mostre compressão, impulso, ápice, descida, absorção e retomada. Faça
  manga, faixa, cabelo e pregas chegarem com atraso coerente ao gesto.
  Verifique continuidade entre exposições com o rosto registrado por
  pontos estáveis. Elimine o efeito de braços soltos, pés deslizando e
  mudança de escala. Faça poses próprias para a luta a partir da identidade.
- Para cada alteração, registre fonte, pivô, duração, ação pretendida,
  quadro ativo, reação do adversário, som e primeiro instante de controle.
  O impacto precisa ser legível sem depender do clarão. Compare o áudio
  isolado com o quadro de contato, incluindo silêncio no erro e distinção
  entre acerto e defesa. Proteja a música corrente.

## Ordem de produção e ensaios

| Lote | Cobertura | Evidência para passar ao seguinte |
| --- | --- | --- |
| Base | Guarda, marcha, recuo, agachamento, saltos, Taka Tobi, pouso, esquiva, avanço e pressão | Silhueta, apoio, dois lados, contato e canto sem atravessar o rival |
| Em pé | H01 a H04 | Primeiro desenho correto para toque e forte, H02 na borda do alcance e resposta de Alis |
| Base baixa | H05 a H08 | Transição, golpe baixo, guarda, queda e retorno, com altura consistente |
| Ar | H09 a H12 | Decolagem, contato alto e tardio, defesa aérea quando elegível, pouso e punição |
| Técnicas | H13 a H16 | Recursos, direção, segundo contato, aparo com e sem resposta válida |
| Clímax | H17 e H18 | Três contatos de Ran Sha To, custo de Reiki, captura e soltura sincronizadas entre atores |
| Reações | Acerto alto e baixo, bloqueio, queda, levantar, derrota e vitória | Nenhuma pose de Alis substitui Hayato. Conferir efeitos, eliminação de resíduos e troca de round |

Para cada ID da ficha, registre entrada real, condição inicial e custo,
tempo até a primeira pose, janela ativa, causa de defesa ou erro, dano,
empurrão, recuperação e possibilidade de punição. Teste toque curto,
limiar do forte, manutenção, soltura, reentrada e prioridade da técnica.
Meça os limiares do próprio Hayato. Verifique conflitos com as diagonais,
com os dois botões e com o duplo toque. Repita no centro, no canto e
depois da troca de lado. Em CPU registre a ação e a guarda do defensor.

Preserve a referência de Palma em espaço livre. O segundo toque de avanço
percorre 40 px em 12 atualizações e o recuo 30 px em oito. O primeiro
passo conta à parte. O recuo cria distância sem invulnerabilidade adicional.
O avanço termina no contato. A caminhada contra o rival passivo arrasta
ambos 1 px a cada três atualizações com 24 px entre pivôs. Soltura, oposição
ou parede interrompem o arrasto. A poeira nasce no piso. Teste as duas
portas e a inversão de lados. Verifique que o HUD pertence ao controle,
com P1 à esquerda e P2 à direita, e só abre a partir de 2 HITS.

Ensaie H01 → H03, H10 tardio → H05 e a hipótese de H14 → H17 da ficha.
Registre se houve tempo para defesa e se havia Reiki suficiente. Somente
classifique como combo a sequência sem recuperação do controle da vítima.
Preserve a diferença entre parâmetros documentados e resultados medidos.

## Como fechar a revisão

Compile candidatas separadas pelo wrapper. Para cada família, confira os
gates de procedência, recorte, animação, silhueta, paleta, mapa de VRAM,
SAT e VBlank. Execute os autochecks aplicáveis. Conte os dois atores,
efeitos e HUD no pior quadro. Respeite os limites de oito sprites por
linha e 64 na SAT. Confirme que toda pose ativa chegou ao framebuffer no
tempo prometido. Analise as perdas de apresentação separadamente dos
estouros de VBlank.

No Emulicious NTSC privado, entre pelo menu com entradas por campo VDP.
Registre os dois controles, SHA da ROM, sessão, filme nativo, áudio,
telemetria e encerramento. Compare a mesma série de entradas na base e
na candidata. Meça repouso e combate ativo separadamente. Meta de 60 FPS,
piso de 58 em cada janela válida sem arredondar, pelo menos duas janelas,
dispersão máxima de 2 FPS e pior quadro verificado. Abaixo do piso,
localize o custo, corrija e repita o mesmo teste. As medições históricas
de Alis e Hayato incluem quedas sob carga. Não as promova a referência de
desempenho aceito.

Entregue a ROM candidata, vídeo comparativo com som, prancha a 1× e
ampliada, tabela H01–H18 com resultado e links de evidência, pendências
e decisões de arte. Atualize a ficha Word, exporte e confira o PDF da
mesma edição quando mudar arte ou regras. Registre as lições na memória,
GDD, especificação e TDD nos respectivos assuntos. Informe o que foi
observado e o que ainda depende de validação humana.
