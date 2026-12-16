# Guerreiro · Golden Axe Warrior · G1

O Guerreiro conquista terreno em passos curtos. A parte mais tensa do duelo acontece quando o escudo cobre o peito e o adversário precisa escolher entre esperar, saltar e interceptar os pés.

Proposta G1. As nove joias orientam o clímax. O kit preserva espada e escudo da prancha V2 aprovada. Machado, montaria e magia ficam fora desta edição.

[Word local](ficha_tecnica_guerreiro_g1.docx) · [PDF local](../out/qa/planos_elenco_20261214/ficha_tecnica_guerreiro_g1.pdf) · [GDD](11-gdd.md) · [Identidade](../data/source_art/concept_art/ga_warrior/ga_warrior_concept_sheet_v2_sms_palette.png)

## Duelo

Conceito V2. Elmo azul com chifres dourados, capa de pelo azul e escudo redondo. Corpo jovem, ágil e esguio. Espada visível atrás do disco.

Atravessar o corredor de um disparo com D01 ou usar E01 para ocupar o ponto onde o adversário vai pousar. A defesa interrompe um projétil simples e concede terreno, sem dano automático.

Ele examina uma passagem, testa o apoio e levanta o disco. Na vitória os chifres recortam o brilho dos cristais. Na derrota a capa assenta depois do joelho.

O Guerreiro ocupa a passagem com o disco e desloca o rival pelo peso do passo. Na Porta dos Nove, o reflexo corre pela borda e termina num único choque.

Clique curto no aro, nota grave no passo e resposta aguda no cristal. A capa termina o arco depois do tronco.

## Comandos e tempos

Virada para cada lado. P em pé, B agachado, A no ar. Os três tempos em quadros de lógica indicam preparação, atividade e retorno. PV é dano, MP é custo.

| ID | Ação | Direita | Esquerda | PV | MP | Tempos | Área ou evento |
|---|---|---|---|---|---|---|---|
| P01 | Aro curto | 1 breve | 1 breve | 4 | 0 | 3 / 2 / 7 | X 5–19   Y 29–42 |
| P02 | Corte do vale | 1 longo | 1 longo | 9 | 0 | 8 / 3 / 14 | X 9–36   Y 26–48 |
| P03 | Bota de trilha | 2 breve | 2 breve | 6 | 0 | 4 / 3 / 9 | X 4–24   Y 16–30 |
| P04 | Passo da muralha | 2 longo | 2 longo | 12 | 0 | 12 / 3 / 19 | X 10–32   Y 20–48 |
| B01 | Borda baixa | ↓ + 1 breve | ↓ + 1 breve | 4 | 0 | 3 / 2 / 8 | X 4–18   Y 4–13 |
| B02 | Crescente da gruta | ↓ + 1 longo | ↓ + 1 longo | 10 | 0 | 7 / 4 / 16 | X 6–27   Y 21–65 |
| B03 | Rastejo da trilha | ↓ + 2 breve | ↓ + 2 breve | 5 | 0 | 5 / 2 / 10 | X 5–24   Y 0–10 |
| B04 | Varredura de pedra | ↓ + 2 longo | ↓ + 2 longo | 10 | 0 | 10 / 4 / 21 | X 8–31   Y 1–13 |
| A01 | Disco no ar | 1 breve | 1 breve | 4 | 0 | 2 / 3 / 7 | X 4–18   Y 21–37 |
| A02 | Arco do penhasco | 1 longo | 1 longo | 11 | 0 | 7 / 4 / 12 | X 9–34   Y 5–38 |
| A03 | Joelho do viajante | 2 breve | 2 breve | 6 | 0 | 3 / 3 / 8 | X 3–18   Y 12–26 |
| A04 | Queda do portão | 2 longo | 2 longo | 12 | 0 | 8 / 3 / 14 | X 6–26   Y 0–30 |
| G01 | Giro do portal | → + 1+2 | ← + 1+2 | 16 | 0 | 7 / 3 / 32 | X 0–13   Y 16–44 |
| E01 | Passo do labirinto | ↓↘→ + 1 | ↓↙← + 1 | 11 | 0 | 9 / 4 / 17 | X 12–34 Y 20–46 |
| E02 | Arco da passagem | →↓↘ + 1 | ←↓↙ + 1 | 12 | 0 | 7 / 5 / 21 | X 5–24 Y 43–83 |
| D01 | Escudo de partida | ↓↙← + 2 | ↓↘→ + 2 | 0 | 1 | 5 / 8 / 15 | X 5–18 Y 18–49 |
| E03 | Investida da fortaleza | ↓↘→ + 2 | ↓↙← + 2 | 17 | 4 | 14 / 5 / 24 | X 6–25 Y 16–52 |
| S01 | Porta dos Nove | ↓→↓→ + 1 | ↓←↓← + 1 | 25 | 8 | 17 / 5 / 28 | X 8–54 Y 6–62 |
| U01 | Saudação do vale | ←← + 2 | →→ + 2 | 0 | +1 | 19 / 1 / 15 | Ganho em f20 |
| U02 | Som do cristal | →←→ + 1 | ←→← + 1 | 0 | 0 | 5 / 3 / 14 | X 0–32   Y 12–51 |
| S02 | Os nove cristais | ↓↘→↓↘→ + 2 | ↓↙←↓↙← + 2 | KO | 8 | 6 / 24 / 22 | Até 10 px/f |

## Controles

**Leitura**
Botão 1 ou 2 conforme a tabela. Soltar antes da sexta leitura no chão ou quarta no ar dá o breve. Sustentar até o limiar dá o longo. Duas bordas novas juntas formam o acorde. Soltar para repetir.

**Direções**
Frente aponta para o rival. Fixar a face durante a ação e limpar o histórico ao virar. Até 16 f entre etapas de um gesto. Andar com o direcional, baixo agacha e cima salta. Soltar na compressão de 3 f para salto curto.

**Ordem**
Finalização, Super, atordoamento, agarrão, técnica e normal. O gesto completo vence o sufixo. Sem recurso, recusar a ação sem convertê-la. Super 1 admite até 18 f na dupla entrada.

**Tempo e espaço**
f mede lógica desde a aceitação, fora das pausas. A barra de ritmo mostra preparação, atividade e retorno no vazio. X avança a partir do apoio. Y sobe da sola, em pixels. Bordas inclusivas. Emissão usa relógio próprio.

**Defesa**
Trás protege em pé e no ar. Baixo e trás cobre médios e baixos. Guarda precisa nos 2 f iniciais evita dano residual. Quatro normais fortes bloqueados na mesma pressão abrem 20 f.

**Energia**
100 PV e 0 a 8 MP por lutador. Debitar custo na entrada salvo reserva explícita. Contato ofensivo válido dá 1 MP ao autor, inclusive na guarda. Sofrer dano direto concede 1 MP. Sem ganho em finta, captura de leitura ou atordoamento.

**Resolução**
Um contato por ação. Primeiro quadro livre ou bloqueio encerra o combo. Do quinto contato físico comum em diante, limitar reação a 8 f. O oitavo derruba. A queda comum admite retomada ao pousar.

**Condição**
U02 exige 1–25 PV, medidor cheio e rival livre em pé. Uma tentativa por round. S02 exige round que pode encerrar a luta, 1–25 PV, 8 MP e rival tonto com 1–24 PV. Pode partir de qualquer distância.

## Atuação e respostas

**P01 · Aro curto**
Fechar cotovelo → Mostrar aro → Baixar disco. Médio. Interromper a entrada. Clique curto no aro, nota grave no passo e resposta aguda no cristal. A capa termina o arco depois do tronco. P01 limpo permite nova pressão de 2 breve na pausa para P03. Cancelar apenas o retorno após a atividade. Até 10 PV. P02 isolado permite E01 no primeiro quadro de retorno após acerto, até 20 PV. Guarda encerra a ligação. 4 PV. Pausa de 4 f, reação de 10 f, recuo de 3 px. Guarda alta ou baixa. Bloqueio de 5 f, recuo de 2 px. Zero dano. Exposição de 7 f após a extensão. Sem cancelamento no vazio. Conferir X a 18, 19 e 20 px e a borda Y de 42 px. Testar em pé, agachado e na transição da guarda.

**P02 · Corte do vale**
Abrir capa → Traçar arco → Repor a base. Médio. Punir a distância média. Clique curto no aro, nota grave no passo e resposta aguda no cristal. A capa termina o arco depois do tronco. P01 limpo permite nova pressão de 2 breve na pausa para P03. Cancelar apenas o retorno após a atividade. Até 10 PV. P02 isolado permite E01 no primeiro quadro de retorno após acerto, até 20 PV. Guarda encerra a ligação. 9 PV. Pausa de 11 f, reação de 20 f, recuo de 7 px. Guarda alta ou baixa. Bloqueio de 9 f, recuo de 5 px. Zero dano. Exposição de 14 f após a extensão. Sem cancelamento no vazio. Conferir X a 35, 36 e 37 px e a borda Y de 48 px. Testar em pé, agachado e na transição da guarda.

**P03 · Bota de trilha**
Apoiar calcanhar → Elevar bota → Firmar sola. Médio. Parar corrida curta. Clique curto no aro, nota grave no passo e resposta aguda no cristal. A capa termina o arco depois do tronco. Encerrar a ação e recompor a guarda. Sem cancelamento por contato. 6 PV. Pausa de 4 f, reação de 10 f, recuo de 3 px. Guarda alta ou baixa. Bloqueio de 5 f, recuo de 2 px. Zero dano. Exposição de 9 f após a extensão. Sem cancelamento no vazio. Conferir X a 23, 24 e 25 px e a borda Y de 30 px. Testar em pé, agachado e na transição da guarda.

**P04 · Passo da muralha**
Girar quadril → Fechar passagem → Reequilibrar. Médio. Tomar o centro. Clique curto no aro, nota grave no passo e resposta aguda no cristal. A capa termina o arco depois do tronco. Encerrar a ação e recompor a guarda. Sem cancelamento por contato. 12 PV. Pausa de 11 f, reação de 20 f, recuo de 7 px. Guarda alta ou baixa. Bloqueio de 9 f, recuo de 5 px. Zero dano. Exposição de 19 f após a extensão. Sem cancelamento no vazio. Conferir X a 31, 32 e 33 px e a borda Y de 48 px. Testar em pé, agachado e na transição da guarda.

**B01 · Borda baixa**
Dobrar joelho → Inclinar disco → Erguer borda. Baixo. Checar o pé adiantado. Clique curto no aro, nota grave no passo e resposta aguda no cristal. A capa termina o arco depois do tronco. Encerrar a ação e recompor a guarda. Sem cancelamento por contato. 4 PV. Pausa de 4 f, reação de 10 f, recuo de 3 px. Guarda baixa. Bloqueio de 5 f, recuo de 2 px. Zero dano. Exposição de 8 f após a extensão. Sem cancelamento no vazio. Conferir X a 17, 18 e 19 px e a borda Y de 13 px. Testar em pé, agachado e na transição da guarda.

**B02 · Crescente da gruta**
Olhar acima → Abrir crescente → Baixar ombro. Médio. Ameaçar salto curto. Clique curto no aro, nota grave no passo e resposta aguda no cristal. A capa termina o arco depois do tronco. Encerrar a ação e recompor a guarda. Sem cancelamento por contato. 10 PV. Pausa de 11 f, reação de 20 f, recuo de 7 px. Guarda alta ou baixa. Bloqueio de 9 f, recuo de 5 px. Zero dano. Exposição de 16 f após a extensão. Sem cancelamento no vazio. Conferir X a 26, 27 e 28 px e a borda Y de 65 px. Testar em pé, agachado e na transição da guarda.

**B03 · Rastejo da trilha**
Encurtar base → Alongar bota → Recolher pé. Baixo. Furar guarda alta. Clique curto no aro, nota grave no passo e resposta aguda no cristal. A capa termina o arco depois do tronco. Encerrar a ação e recompor a guarda. Sem cancelamento por contato. 5 PV. Pausa de 4 f, reação de 10 f, recuo de 3 px. Guarda baixa. Bloqueio de 5 f, recuo de 2 px. Zero dano. Exposição de 10 f após a extensão. Sem cancelamento no vazio. Conferir X a 23, 24 e 25 px e a borda Y de 10 px. Testar em pé, agachado e na transição da guarda.

**B04 · Varredura de pedra**
Rodar apoio → Varrer chão → Parar o giro. Baixo. Derrubar no limite. Clique curto no aro, nota grave no passo e resposta aguda no cristal. A capa termina o arco depois do tronco. Encerrar a ação e recompor a guarda. Sem cancelamento por contato. 10 PV. Pausa de 11 f e queda abrupta. 38 f no chão, sem levantar antes. Guarda baixa. Bloqueio de 9 f, recuo de 5 px. Zero dano. Exposição de 21 f após a extensão. Sem cancelamento no vazio. Conferir X a 30, 31 e 32 px e a borda Y de 13 px. Testar em pé, agachado e na transição da guarda.

**A01 · Disco no ar**
Cobrir peito → Oferecer disco → Abrir braço. Médio. Disputar subida. Clique curto no aro, nota grave no passo e resposta aguda no cristal. A capa termina o arco depois do tronco. Encerrar a ação e recompor a guarda. Sem cancelamento por contato. 4 PV. Pausa de 4 f, reação de 10 f, recuo de 3 px. Guarda alta ou baixa. Bloqueio de 5 f, recuo de 2 px. Zero dano. Pousar encerra a caixa. Um ataque por salto. Ao tocar o chão, recuperar em 4 f. Conferir X a 17, 18 e 19 px e a borda Y de 37 px. Comparar subida, ápice e último quadro antes do chão.

**A02 · Arco do penhasco**
Recolher capa → Descer em arco → Estancar queda. Por cima. Surpreender na descida. Clique curto no aro, nota grave no passo e resposta aguda no cristal. A capa termina o arco depois do tronco. Encerrar a ação e recompor a guarda. Sem cancelamento por contato. 11 PV. Pausa de 11 f, reação de 20 f, recuo de 7 px. Guarda alta. Bloqueio de 9 f, recuo de 5 px. Zero dano. Pousar encerra a caixa. Um ataque por salto. Ao tocar o chão, recuperar em 4 f. Conferir X a 33, 34 e 35 px e a borda Y de 38 px. Comparar subida, ápice e último quadro antes do chão.

**A03 · Joelho do viajante**
Curvar perna → Projetar joelho → Soltar perna. Médio. Proteger a aproximação. Clique curto no aro, nota grave no passo e resposta aguda no cristal. A capa termina o arco depois do tronco. Encerrar a ação e recompor a guarda. Sem cancelamento por contato. 6 PV. Pausa de 4 f, reação de 10 f, recuo de 3 px. Guarda alta ou baixa. Bloqueio de 5 f, recuo de 2 px. Zero dano. Pousar encerra a caixa. Um ataque por salto. Ao tocar o chão, recuperar em 4 f. Conferir X a 17, 18 e 19 px e a borda Y de 26 px. Comparar subida, ápice e último quadro antes do chão.

**A04 · Queda do portão**
Suspender perna → Descer bota → Dobrar base. Por cima. Ameaçar guarda baixa. Clique curto no aro, nota grave no passo e resposta aguda no cristal. A capa termina o arco depois do tronco. Encerrar a ação e recompor a guarda. Sem cancelamento por contato. 12 PV. Pausa de 11 f, reação de 20 f, recuo de 7 px. Guarda alta. Bloqueio de 9 f, recuo de 5 px. Zero dano. Pousar encerra a caixa. Um ataque por salto. Ao tocar o chão, recuperar em 4 f. Conferir X a 25, 26 e 27 px e a borda Y de 30 px. Comparar subida, ápice e último quadro antes do chão.

**G01 · Giro do portal**
Passo curto → Prender o rival → Separar os corpos. Agarrão. Prender o eixo dos dois apoios antes de girar. O adversário cede no contato, e o som do piso fecha a separação. Uma captura. Congelar a trajetória na parede. Liberar as duas caixas ao cair. 16 PV e queda comum a 22 px. Sem troca de lado no canto. Vence guarda terrestre. Salto e afastamento escapam. Braços recolhem durante 32 f. Sem travar a vítima. Ensaiar a 13 e 14 px e com os pés fora do chão.

**E01 · Passo do labirinto**
Ler o vão → Avançar 12 px → Alinhar pés. Avanço médio. O peito avança primeiro. O escudo muda de perfil apenas quando o pé alcança o novo apoio. Ler dois sons separados, sola no início e aro só no contato. Contar os 12 px uma vez. 11 PV, pausa 11 f, reação 20 f e recuo 8 px. Ambas as guardas, zero dano e 10 f de bloqueio. Rival pode saltar. O passo para na parede. Testar ponta final a 46 e 47 px da origem.

**E02 · Arco da passagem**
Abaixar disco → Arco alto → Expor flanco. Antiaéreo. O olhar sobe antes do elmo. A mão livre abre espaço para o arco, e a capa prolonga a parada. O ponto alto coincide com a nota aguda. Fechar a caixa antes de a capa voltar. 12 PV, pausa 11 f e queda comum. De pé ou no ar, 1 PV e 10 f de bloqueio. Salto tardio ou ataque baixo vence. Sem proteção na subida. Repetir com o rival atrás e cruzando o topo.

**D01 · Escudo de partida**
Rodar disco → Reter um tiro → Passo ou falha. Interceptação. A borda cobre o tronco, mas a bota continua exposta. No sucesso, um brilho corre no aro durante o passo. Consumir o primeiro disparo elegível e encerrar a proteção na mesma leitura. Sem ganho de MP por absorção. Anular um projétil frontal simples. Andar até 12 px nos 6 f seguintes dentro do retorno. Sem dano nem reflexão. Golpes físicos passam. No vazio, ficar parado. Segundo tiro pode atingir. Comparar Fire simples, duplo e ataque físico.

**E03 · Investida da fortaleza**
Fixar aro → Passo de 25 px → Frear na sola. Pressão frontal. Fechar a capa em torno do torso. O aro gira para a câmera e o calcanhar arrasta no fim da corrida. Congelar o brilho por 6 imagens antes de partir. O rastro acaba no primeiro contato. Pausa de ativação 6 imagens no aro. Avançar 5 px/f. 17 PV, queda comum. Ambas as guardas, 2 PV, 12 f e recuo 12 px. Pular antes do contato abre o retorno. Sem defesa durante avanço. Repetir no canto e verificar que não há segunda colisão.

**S01 · Porta dos Nove**
Cruzar a capa → Fechar portão → Retomar o ar. Choque frontal. O espaço entre o disco e o elmo desaparece. Nove reflexos percorrem a moldura, convergindo em um acorde grave. A moldura é de fundo. Marcar o limite de 54 px no piso. Só a área frontal tem colisão. Pausa de 10 imagens ao fechar o disco. 25 PV e queda comum. Nove reflexos, um contato. Alta ou baixa, 3 PV, 15 f. Salto por trás escapa. Antecipar a entrada ou esperar a queda do disco. Testar o último reflexo com o adversário fora da faixa.

**U01 · Saudação do vale**
Baixar defesa → Saudação do vale → Retomar guarda. Provocação. Ao sair da guarda, manter o gesto de saudação do vale até o ganho. O sinal visual precisa sobreviver à interrupção após f20. Recarga de 120 f desde a entrada, inclusive na falha. +1 MP para o autor em f20. Limite 8. Sinal agudo só se ganhar. Sem ataque. Avançar e interromper. Antes de f20 perde o ganho. Depois conserva o ponto. Interromper em f19 e f21. Repetir com 7 e 8 MP.

**U02 · Som do cristal**
Firmar apoio → Som do cristal → Reabrir guarda. Atordoamento. Um sinal curto antecede a tentativa. Marcar as estrelas somente depois do contato. Apagar o indicador quando o rival recuperar o controle. Exige 8 MP. Usa a tentativa do round na entrada, conserva a barra. Sem dano. Até 84 f de tontura. Exibir estrelas. Um golpe comum encerra o estado. Guarda alta ou baixa evita. Sem dano. Salto evita a captura terrestre. Fora da faixa, recuperar por 14 f. Sem perseguição. Testar vida 25 e 26, barra 7 e 8, alvo livre e alvo já em reação.

**S02 · Os nove cristais**
Fixar direção → Avançar ao toque → Retomar a base. Finalização. A aproximação termina no primeiro contato elegível. Preservar a orientação até a confirmação. O primeiro reflexo nasce no centro do escudo. O adversário permanece do outro lado do quadro. Reservar 8 MP. Pausa de 12 imagens antes da ação. Avançar até 240 px. Encerrar ao tocar. Revalidar no contato terrestre a até 12 px, debitar e exibir os 100 quadros. Atribuir uma vitória. Escapar da tontura ou sair da linha impede a confirmação. Soltar reserva sem custo. Sem corte ou mudança no placar. Retorno de 22 f. Testar ambos os cantos, 24 e 25 PV no rival e fim da tontura um quadro antes do toque.

## Finalização em 100 imagens após o contato

**12 f · Os nove cristais**
O primeiro reflexo nasce no centro do escudo. O adversário permanece do outro lado do quadro.

**20 f · Labirinto**
As paredes de pedra fecham dois corredores. Uma linha de luz revela a passagem restante.

**18 f · Nove sinais**
Três grupos de três cristais acendem ao som do tema. O Guerreiro reconhece a saída.

**18 f · Portão**
A capa atravessa o recorte. A sombra do disco cobre o último cristal.

**16 f · Arena**
O mesmo disco ocupa a mesma posição no duelo. Um passo fecha a distância.

**16 f · Ressonância**
Choque no portal e um único acorde. A luz se apaga na ordem inversa até a queda.

## Ensaios

**Primeiro ensaio**
Alis lança Fire simples a 48 px. Medir D01 com contato em f5, f6, f13 e f14. O Guerreiro ganha até 12 px só nas duas leituras internas. Repetir com Fire duplo e golpe baixo.

**Resposta ao plano**
Alis pode segurar o Fire e castigar o fim da defesa. Reiki pode tocar os pés antes do avanço. Saltar cedo convida o arco ascendente.

**Ligações**
P01 limpo permite nova pressão de 2 breve na pausa para P03. Cancelar apenas o retorno após a atividade. Até 10 PV. P02 isolado permite E01 no primeiro quadro de retorno após acerto, até 20 PV. Guarda encerra a ligação.

**Leitura**
O escudo gira de perfil para frente antes da defesa. Expor a bota durante o passo. A ponta descreve o arco depois do movimento do ombro.

**Colisão**
Propor corpo X −9 a 9 e Y 0 a 65 em pé. Agachado, X −11 a 11 e Y 0 a 42. No ar, X −9 a 9 e Y 0 a 51. Rever as bordas pela arte e medir o par em sobreposição. Em projéteis, um objeto por autor, encerrar no fim do round.

**Prova futura**
Medir reação após defesa, contato e erro nos dois lados e no canto. Gravar SHA, comandos, vídeo e áudio isolado no Emulicious. Medir pior VBlank e três janelas NTSC, alvo 60 e piso 58 FPS em cada uma. Até 8 sprites por linha e 64 na SAT.

## Referências de origem

**[Guia de Golden Axe Warrior para SMS](https://gamefaqs.gamespot.com/sms/588075-golden-axe-warrior/faqs/64050)**
Nove cristais escondidos por Death Adder. O escudo inicial intercepta ameaças simples. A conquista de espaço e o limite de uma interceptação são adaptações.

**[Percurso dos labirintos no Master System](https://gamefaqs.gamespot.com/sms/588075-golden-axe-warrior/faqs/2914)**
A sucessão de travessias inspira a direção do movimento e os recortes do cenário final. As joias não formam um medidor adicional.
