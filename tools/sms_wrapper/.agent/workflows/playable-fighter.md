# Produzir um lutador do concept ao duelo jogável

**Unidade de trabalho:** um personagem, um oponente de referência, uma ação
distintiva e uma resposta jogável, dentro de uma cena autorizada. Ao fim do
piloto, ampliar por família de ações até cobrir os estados e confrontos do GDD.
O [ciclo de arte até ROM](artwork-to-rom-lifecycle.md) continua sendo a fonte
dos estados de promoção, aprovações e papéis de arte.

## Entrada que o próximo agente deve resolver

Leia memória, GDD, spec da cena e TDD do consumidor. No registro de arte
localize os heads de identidade, escala, pixel e timing com decisão e hash.
Classifique material congelado, rejeitado, experimental ou aceito no seu
recorte. Escolha o primeiro elo sem prova na ação pedida. Para um personagem
novo, comece no brief. Para um retomado, use o último controle aceito.

Abra a ficha editável do lutador ao definir a primeira ação. Na revisão que alterar materiais, poses, timing, caixas ou consequências, atualize a ficha e exporte o PDF do mesmo Word. Antes do handoff, confira o par e as ilustrações pela §136 e por `doc/game-design/ficha-tecnica-de-personagem.md`. Indique qual versão do jogo sustenta cada resultado.

Preencha este bloco **no contrato, registro ou handoff que já é dono da
informação**, por referência quando o dado já existir:

```text
Personagem / oponente / cena / ação / versão do GDD:
Lore que deve aparecer no gesto / função tática / resposta que o rival terá:
Model sheet e controle aceitos (papel, caminho, SHA e decisão):
Régua do elenco / altura anatômica / equipamento / materiais / exceção de estilo:
Estados de origem, destino e interrupção / comando autorizado / faces:
IDs de poses / relógio / exposição / trajetórias da raiz, pés, mão e objeto:
Fase ativa proposta / contato previsto / vulnerabilidade / vantagem esperada:
Orçamento da composição do par / pico previsto / pior caso a medir:
Hipótese em teste / condição de reprovação / artefato que decidirá:
```

O TDD possui lógica e relógios. O contrato de animação possui IDs, exposições
e trilhas. O registro de arte possui versões e decisões. O relatório de
sessão possui observações do binário. O handoff aponta para esses owners.

## Ordem de execução e destinos das falhas

| Etapa | Trabalho do agente e saída inspecionável | Para seguir ou corrigir |
|---|---|---|
| 1. Cena e regras | No roteiro e storyboard, colocar os dois corpos, chão, HUD, câmera e distância da ameaça. Explicitar o que o jogador quer, como aciona, o que vê e como o rival responde. Fazer coreografia barata e medir a composição mais larga com os dois atores antes do contrato de asset. | Se o rival some atrás da arma ou o golpe depende de um comando indisponível, voltar à coreografia/design. Registrar o limite do próximo degrau medido. |
| 2. Concept e elenco | Produzir ou selecionar o sheet segundo `original-artwork.md`. Usar a régua e a ficha de [direção de lutador](../skills/sms-fighter-direction.md). Mostrar o par no mesmo chão, verificar escala corporal, rosto, arma e materiais e obter revisão no hash correto. | Proporção divergente volta ao desenho/escala. Mudança de identidade volta ao GDD e à direção visual. Preservar assimetria aprovada entre biotipos. |
| 3. Ação em rascunho | Registrar a sequência no contrato existente. Desenhar poses-chave, passagens necessárias e retorno. Traçar apoios, trajetória de raiz, mão, arma e efeito. Reproduzir os desenhos com as exposições propostas, sem pintura final. Incluir saída de locomoção e retorno ao controle. | Se o impacto depende só da arma ou a leitura desaparece em 1×, corrigir a chave ou o espaçamento. Se o desenho funciona e o gesto demora, variar apenas as exposições e comparar com o controle. |
| 4. Aprovação temporal e pixel | Reproduzir a velocidade normal e lenta, rever a emenda, comparar com o sheet e o par. Finalizar clusters, luz, contorno e recorte na fonte autoral. Fazer a prova técnica de idle+ação, depois converter a fonte completa aprovada na ordem e paleta do contrato. | Registrar versão de arte **e** timing, preview e decisão. Se faltou percepção contínua, registrar `needs_evidence`. Erro de conversão volta à receita de conversão; a fonte aprovada segue como controle. |
| 5. Composição no SMS | Emitir tiles/metasprites e mapa de paleta. Medir linha crítica, SAT total, poses atual e seguinte, coexistência P1/P2, HUD, PNT e bytes a transferir antes da troca. Testar a pose extrema nos dois lados. | Usar `audit_sprite_line_sim.py`, `measure_vram_map.py` e a cena mais cara. O VDP admite 8 sprites por linha e 64 na SAT. Se houver excesso, localizar ator/linha/pose, reprojetar e repetir também a revisão visual. |
| 6. Runtime diagnóstico | Implementar no owner oficial do consumidor o vínculo estado→ação→elemento→pose residente→pose apresentada. Manter os pontos de origem e de colisão no mesmo sistema de coordenadas. Reservar o build candidato; vincular fonte e símbolo ao SHA da ROM. | Em sessão privada, ler input consumido, transição, pose, boxes e estado do defensor. Cruzar com framebuffer nas fronteiras e vídeo em execução. Se a lógica avançar e o desenho ficar velho, investigar upload, residência, seleção de face e publicação no VBlank. |
| 7. Duelo e equilíbrio | No par real, verificar alcance, bloqueio, dano, erro, punição e volta ao controle. Executar a matriz da skill, posições trocadas e eventual projétil após recuperação do emissor. Repetir sob carga de HUD, áudio e cena. | Caixa ativa antes da pose pede correção de relógio ou desenho. Rival sem resposta no alcance previsto pede ajuste e novo ensaio de balanceamento. Conservar o caso que falhou como regressão. |
| 8. Produção e expansão | Cotejar a arte presente na ROM com a aprovada. Rodar o checkpoint de qualidade da cena com os sete eixos, áudio, pior frame e vínculo visual. Atualizar a memória com SHA, caso observado e limitações. | Só ampliar o piloto após o trecho jogar como previsto. Cobrir cada estado previsto no GDD e suas transições legais; depois acrescentar confrontos na matriz. Um novo hash de ROM pede evidência fresca para os eixos afetados e conciliação completa antes da entrega. |

Use revisão independente e aprovação do dono nos pontos já definidos em
[`art-review.md`](art-review.md). Para cada defeito registre pose/tick/face,
efeito observado, hipótese, alteração mínima, comparação com o controle e
reteste. A ficha do personagem deve indicar em qual ação e em qual adversário
a decisão foi exercitada.

## Folha de exposição e ligação ao runtime

Execute os self-checks dos medidores usados. Este exercício **somente lê**
o contrato preservado do Hayato. Na raiz, com o Python do projeto:

```sh
python tools/sms_wrapper/audit_animation_contract.py --self-check
python tools/sms_wrapper/audit_animation_contract.py --manifest SMS_projects/master_of_fighters/doc/hayato_animation_contract_v4.json --exposure-sheet hayato_short_cut
```

As seis exposições declaradas ocupam **[0,8), [8,9), [9,11), [11,18),
[18,20) e [20,25)** no relógio da ação. O agente consegue apontar, por
exemplo, o desenho de passagem que dura um tick e verificar na futura
captura se ele chegou à tela. Para confrontar uma **hipótese** de atividade
com essas poses, acrescente `--active-window INICIO FIM`. Várias janelas
podem ser declaradas. Sem uma hipótese autorizada, omita a opção. A folha
reproduz o contrato, seu SHA e os relógios próprios dos objetos.

Na integração, programe e observe a ordem que o TDD definir. Um registro de
fronteira precisa permitir reconstruir esta trajetória:

```text
input entregue → input consumido → transição lógica
    trilha visual: elemento solicitado → tiles residentes → pose apresentada
    trilha de combate: janela e boxes → contato resolvido → reação → próximo controle
```

Guardar tick lógico e frame VDP para as duas pontas do intervalo, ID dos
atores, estado/face/posição, pose e resultado. Histórias com hitstop, atraso
de streaming, reuso de RGB ou projétil com vida própria exigem relógios
explícitos. A ordem real entre apresentação e contato deve ser medida.

Quando houver `combat_proposals`, siga `animation_id` até a sequência.
Leia `frame_data_candidate`, `balance_rationale`, `risk_and_counterplay` e
`test_plan` do movimento. Num golpe de janela única e relógio comum, os
limites propostos são `startup_ticks` e `startup_ticks + active_ticks`.
Exemplo didático: [3,5) pode atravessar dois desenhos consecutivos. Um
print de uma dessas poses não informa em qual tick houve contato. Em golpe
de múltiplas janelas, use as fronteiras específicas do TDD. No disparo,
o evento de emissão e a atividade do projétil têm cronologias distintas.

## Exercício de decisão com Master of Fighters

- **Hayato:** o contrato v4 e a coreografia documentam carga da perna traseira,
  condução pelo quadril, arma rígida e absorção. Usar essa sequência como
  controle de atuação e timing apenas no recorte aceito. Para produzir uma
  defesa ou outra ação, voltar à intenção, aos apoios e ao adversário.
- **J.J.:** o contrato v5 do disparo separa gesto do corpo e evento da arma.
  No confronto, observar emissão única, trajetória e encerramento do objeto,
  inclusive se ele sobreviver ao retorno do emissor. A duração das poses do
  corpo por si só deixa a vida e o contato do pulso em aberto.
- **Alis:** o roteiro da estocada registra 24 composições estáticas, máximo
  de 53 objetos totais e oito por linha. O seletor indica interseção geométrica.
  A b12 exercitou acerto a 66 px, erro a 67 px e punição após guarda.
  Para escolher o reteste, consulte o confronto e o SHA da candidata na
  [memória do duelo](../../../../SMS_projects/master_of_fighters/doc/10-memory-bank.md).
  Vincule ponta apresentada, contato, bloqueio e retomada ao alcance e ao
  comando definidos para essa revisão.
- **Dr. Social:** a decisão de congelamento preserva o concept e a referência
  de tamanho. O estado impede usar sprites in-game históricos como matéria
  de produção. Consultar o registro vigente antes de qualquer tarefa futura.

Fontes do exercício no consumidor:
[contrato do Hayato](../../../../SMS_projects/master_of_fighters/doc/hayato_animation_contract_v4.json),
[coreografia do corte](../../../../SMS_projects/master_of_fighters/doc/hayato_short_cut_choreography_v2.json),
[contrato do J.J.](../../../../SMS_projects/master_of_fighters/doc/jj_zillion_single_shot_animation_contract_v5.json),
[roteiro da estocada](../../../../SMS_projects/master_of_fighters/doc/alis_strong_thrust_round1_qa.md)
e [decisão sobre o Dr. Social](../../../../SMS_projects/master_of_fighters/doc/dr_social_ingame_freeze_20261104.md).
Esses caminhos são exemplos da fábrica central. Em projeto materializado,
consultar a raiz central do SMSForge para abrir o exercício.

## Continuidade do lutador

Use este recorte ao retomar um lutador ou estrear uma ação. Resolva primeiro
uma troca completa junto de um rival. Conserve para a próxima revisão o
mesmo enquadramento, a mesma distância inicial e os mesmos bytes de entrada.
Abra a [régua de desenho](../skills/sms-fighter-direction.md#quando-agachar-parece-aumentar-o-corpo),
o [teste de pressão](../skills/sms-fight-input-proof.md#quando-um-forte-parece-carregar)
e a [prova de texto e cor](../skills/sms-visual-excellence.md#texto-fonte-e-páginas-do-mesmo-mundo)
conforme a dúvida. No fechamento use a [revisão de experiência](../skills/sms-gameplay-experience-review.md#revisão-de-luta).

O perfil `sms_fighter_continuity_v1` tem dois recortes independentes.
Na raiz do checkout, com o ambiente do wrapper, reproduza os
[exemplos de Alis](../../../../doc/curation/evidence/2026-12-15_alis)
se os artefatos locais do consumidor estiverem disponíveis.

```sh
w=tools/sms_wrapper
d=doc/curation/evidence/2026-12-15_alis
p=SMS_projects/master_of_fighters
"$w/run_host.sh" rtk proxy python3 "$w/audit_fighter_continuity.py" --self-check
"$w/run_host.sh" rtk proxy python3 "$w/audit_fighter_continuity.py" --project-root "$p" --require poses --manifest "$d/poses.json"
"$w/run_host.sh" rtk proxy python3 "$w/audit_fighter_continuity.py" --project-root "$p" --require strikes --manifest "$d/toques.json"
```

| Recorte | Como preparar a próxima prova | O que volta ao produtor |
|---|---|---|
| S6, `poses` | Defina canvas e regiões na vista aprovada. Em cada PNG com SHA, mude só a origem [x,y] de cada janela. Use [largura,altura] fixas, RGB opaco e intervalos inclusivos para quantidade, largura, altura ou última linha. Separe planos, rostos encobertos e poses aéreas. | Aumento na largura local, perda de cor ou sola deslocada. Cores vizinhas iguais contaminam a medida. Isole o material e confira a imagem composta. |
| S8, `strikes` | Exporte a sessão encerrada, entrada binária P1/P2 intercalada por campo e eventos de pressão de uma porta. Em Alis use `tools/fighters_title/conferir_toque.py` do consumidor. Defina no contrato os casos e intervalos de início e pose ativa relativos à borda zero-based. Para contato observado, fixe também `active_minus_contact`. | Comando perdido, repetido ou trocado, leve indevido, ordem incorreta ou atraso. Valor positivo indica pose depois do contato. Sem amostra, a coincidência fica sem prova. |

O formato da porta usa bits 16 e 32 para os botões. O exportador lista
uma borda por transição de nenhum botão para algum, mantém os tempos em
campos VDP e registra `moves`, `attack`, `windup`, `active`, `contact`,
`premature` e `wrong_light`. O legado sem `port` refere-se a P1. Use
o perfil só em golpes simples de preparação distinta. Separe as magias,
multihits e antecipações intencionalmente compartilhadas. O auditor confere
os eventos exportados e os bytes de entrada. Ainda é preciso rever a sonda,
o framebuffer, o estado do defensor e a janela ativa com `audit_duel_contacts.py`
nos consumidores compatíveis. A primeira pose ativa pode anteceder o toque.

Na calibração, `antes.json` deve apontar a prévia incorreta e
`depois.json` e `atalho.json` devem acusar respectivamente +2 e +5 na
espada. `toques.json` cobre só a decisão e apresentação de 13 pressões.
Revise o motivo exato de cada reprovação. Uma falha de arquivo não reproduz
o defeito. Os limites desses exemplos descrevem o material arquivado.
Registre as metas da próxima revisão antes de capturar a candidata.

No handoff do consumidor, registre uma linha por problema com pose ou
comando, fonte e SHA, ROM e sessão, campo da primeira divergência, resultado
esperado e observado, causa confirmada ou hipótese, correção e próximo
teste. Preserve uma amostra boa e uma ruim. Se o botão for reconhecido e
a pose atrasar, investigue a publicação antes de redesenhar ou mexer no
limiar. Leve as janelas de FPS e o pior VBlank ao checkpoint de produto.

## Ensaio de uma troca completa

Direção escolhe um ataque do GDD e especifica o que o jogador deve perceber
ao acertar, bloquear ou errar. O executor registra comando, face, distância e
primeiro tick livre de cada lado. Arte, áudio e QA usam os mesmos três casos.
Para cada linha aplicável abaixo, anote na ficha do golpe a decisão vigente,
o responsável, o controle que deve passar e a variação que deve falhar.
Uma mecânica em estudo volta à direção antes de entrar no orçamento da cena.

| Decisão do recorte | Exercício e critério de revisão |
|---|---|
| Comando e conflitos | No reconhecedor do modo, exercitar pressão e soltura em n−1/n/n+1, acorde, virada, L+R e U+D. Registrar máscara recebida, candidatos, comando consumido e decisão do resolvedor inclusive em contato simultâneo. |
| Fases e caixas | Na tabela usada pelo combate, observar antes, primeiro e último tick ativo e primeiro livre. Testar último pixel dentro, primeiro fora, canto e espelho. Um overlay de treino autorizado lê a mesma caixa consumida pelo resolvedor. |
| Contato e relógios | No tick que altera vida ou guarda, juntar posição, caixa, reação e pose solicitada/residente/submetida ao framebuffer. Para hitstop autorizado, escrever quais relógios avançam durante a pausa e testar o primeiro input livre. A receita de impacto abaixo inclui um caso de dano com pose atrasada. |
| Reação, queda e retomada | No mudo e a 1×, verificar se a postura distingue hit, block e whiff. Se houver tremor, manter a caixa física no lugar previsto. Para queda autorizada, seguir lançamento, chão e primeiro tick vulnerável. Exercitar erro sem faísca e tentativa de atingir durante a levantada. |
| Âncora e materiais | Comparar pé de apoio, ponta da arma, caixa e cor por material antes, durante e após o golpe nas duas faces. Na composição que divide o ator entre BG e sprites, conferir P0 e P1 sobre o pior fundo com o HUD visível. |
| Câmera e cenário | Levar os dois atores do centro ao canto. Quando houver reação ambiental, verificar gatilho, oclusão, fim e reset ao trocar de round. Medir SAT, pico por linha e pior VBlank na composição mais cara. |
| Recurso, defesa e abuso | Registrar saldo antes/depois de hit, guarda, erro e reset. Testar custo exato, insuficiente, saturação e evento repetido. Para combo ou juggle aprovado, demonstrar a saída defensiva e a fronteira que encerra a sequência. |
| Áudio | Repetir hit/guarda/erro com música e SFX disputando canal. Capturar início, prioridade e restauração na interrupção, pausa e fim do round. Conferir se a reação visual ainda comunica o resultado com o som desligado. |
| HUD, rematch e treino | Aplicar o menor dano autorizado perto de uma fronteira da barra. Confrontar vida, barra e feedback transitório. No rematch, verificar limpeza de input e primeira ação legal. Se houver dummy, o replay passa pelo reconhecedor do jogo. |
| CPU | Partir da mesma posição, estado visível e semente, variar só o input oculto do rival. Comparar decisão e tick de reação até o primeiro estímulo perceptível. Repetir por dificuldade autorizada. |
| Repetição e restauração | Repetir a entrada por tick a partir da mesma configuração e comparar o estado autoritativo a cada tick. Localizar o primeiro campo divergente. Se o GDD pedir restauração, exercitar salvar, avançar, restaurar e reexecutar, incluindo parser, timers e objetos. |

Os exercícios vieram da [auditoria dos 35 aspectos e seus controles](../../../../SMS_projects/master_of_fighters/doc/curation_candidates/2026-11-21_auditoria_impacto_sistemas_pipeline.md).
Para executar o caso de regressão dos recibos, siga a
[receita de impacto](../skills/sms-recipe-animacao-impacto.md#comparar-os-contatos-de-duas-gravações).

## Completar o repertório quando o mesmo personagem ocupa os dois controles

Parta da lista de ações autorizada pelo GDD. Abra uma linha por postura,
botão e força, mais uma por reação exigida da vítima. Registre a versão
em que cada linha teve arte, entrada e resultado observados. Ao passar
de um golpe-piloto para o repertório, mantenha as linhas ainda vazias
visíveis até a revisão final. Um chute já demonstrado vira controle de
regressão. Uma guarda que evita dano ainda precisa mostrar o impacto.

No duelo espelhado, o ID do personagem pode se repetir. Separe os estados
por jogador. Teste entrada simultânea, troca de lado e inversão de papéis.
Confira ambos os trajes no mesmo framebuffer com a paleta compartilhada.
No agarrão, use uma folha de exposição com duas trilhas no mesmo relógio.
Marque o ponto de pega, o quadro de soltura, a queda e o primeiro comando
aceito de cada ator. Reproduza também o erro por distância.

Compare o primeiro uso após boot com o golpe repetido e com uma sequência
de movimento. Para cada divergência, localize entrada consumida, lógica,
pose pedida, residente e submetida, pivô e pixels de ambos os atores.
Compare gravação contínua e avanço por quadros no mesmo SHA. O recorte de
áudio editado precisa identificar o original e o deslocamento aplicado.
Revalide a matriz na ROM candidata e registre qualquer linha aberta.
Veja a [aplicação em Alis](../../../../doc/curation/2026-11-21_alis_espelho.json).

## Fechamento e passagem ao próximo agente

Na matriz por contato do espelho, confira as duas atrizes. Para os recibos
de `report_alis_mirror.py`, execute `audit_duel_contacts.py --actor-matrix
MATRIZ --scenario CENARIO --rom-sha256 SHA`. O diagnóstico lista por tick
as diferenças entre pose pedida, residente e publicada da atacante e entre
pedida e publicada da vítima. Comprove no framebuffer a pose prevista pelo
roteiro, inclusive quando todos os IDs coincidem. Numa troca simultânea,
confira as duas fases ofensivas no contato e as reações no tick contratado.
Em um bloqueio, confira o impacto do escudo mesmo com a vida intacta.

Quando o jogador relata que um botão falha, acompanhe o mesmo gesto do
lançador à porta do emulador e da porta até a ação da ROM. Teste botão
isolado e acordes com cima e baixo. Abra o jogo pelo atalho de uso normal,
troque o foco para um componente interno e repita com o controle e a tecla
equivalente. Ajustes do filtro de foco pertencem ao perfil dedicado do
lançador. Registre separadamente injeção direta,
dispositivo virtual e teste físico. Para salto com ataque, observe pressão
na compressão, primeira preparação visível no voo, escolha de intensidade
e fim da caixa ativa no pouso. Fixe os tempos pelo GDD do consumidor.

Se o jogador relata perda de resposta, meça a última leitura no ar, a
primeira no chão, o estado da caixa e o primeiro comando consumido. Teste
o botão anterior mantido, solto e rearmado, e um botão diferente pressionado
exatamente no pouso. Distinga o tick da pressão do tick em que o golpe por
soltura começa. Refaça o caso com os dois controles. Em plataforma, aplique
o mesmo ensaio ao pouso seguido do próximo salto ou disparo previsto.

Para um golpe que conecta, escreva o destino da vítima no roteiro: impacto
com recuo, bloqueio ou queda, duração, deslocamento e primeiro tick livre.
Um teste que só lê o dano deixa passar uma queda indevida. No agarrão,
registre o lado, o apoio dos pés, a pega, o impacto, o comportamento junto
à parede e a última pose **das duas atrizes**. Compare a recuperação da
atacante com o quadro da vítima já no chão. Em poses móveis compostas
por sprites e fundo, registre o custo de reposicionar o fundo a cada passo.
Com cadência baixa e envio nulo em parte dos intervalos atrasados, meça
lógica e preparação antes de atribuir a perda ao VBlank.

Para uma transição de queda, meça em separado a primeira pose no ar até o chão e o chão até a retomada ou resultado. Conte publicações por quadro VDP e confira trajetória, ponto de pouso e tempo no chão. Repita a luta com entrada mista no mesmo SHA. Na R9d de Alis, as duas fases publicaram seis vezes em seis quadros, enquanto o duelo misto continuou abaixo de 58 FPS com zero estouros em 3.000 apresentações. Nessa condição, localize o atraso entre leitura de entrada, lógica, preparação e início da publicação. [Memória e recibos de Alis](../../../../SMS_projects/master_of_fighters/doc/10-memory-bank.md)

O [estudo b39–b49](../../../../doc/curation/2026-11-21_alis_espelho_revisao.json)
mostra como reproduzir os contrastes. Uma relincagem de arte permite rever
o delta no binário identificado. Recompile pelo wrapper e repita o roteiro
sob carga com janelas válidas antes de atribuir aceite à candidata final.

Entregar uma linha por caso com **esperado, observado, veredito, ROM SHA,
sessão, caminho da mídia/trace e pendência**. Uma captura em stepping decide
ordem e composição; a prova de cadência usa execução contínua. Para o aceite
SMS_GLOBAL §133, o objetivo é 60 FPS, mínimo de 58 em **cada** janela válida,
sem arredondamento, com pelo menos duas janelas, dispersão ≤2, input/lógica/
apresentação coerentes e pior frame medido. PAL50 serve ao diagnóstico regional.
Fechar a sessão e conferir limpeza por ID. Os comandos e os contratos de
evidência vêm de [sessão isolada](emulator-isolated-session.md) e
[checkpoint de qualidade](product-quality-checkpoint.md).

**Instrução de retomada para o executor:** “Localize o último controle aceito
e o primeiro elo sem prova. Reproduza esse elo com um par e uma ação do GDD.
Se falhar, corrija no owner da causa e repita o caso. Depois amplie por estado
e confronto. Registre precisamente o que outro agente conseguirá reproduzir.”
