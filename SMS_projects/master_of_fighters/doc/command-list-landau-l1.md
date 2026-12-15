# Landau · Lord of the Sword · L1

Landau lê a distância pelos pés do rival. A espada ganha a linha média, mas quem recua fica no caminho da flecha. A escolha é visível porque Landau precisa se plantar antes da emissão.

Proposta L1 de Landau. As provas da árvore, do vale e da estátua organizam o final. A alternância de alcance vem do jogo. Comandos, limite de um objeto e efeitos de duelo são decisões desta ficha.

[Word local](ficha_tecnica_landau_l1.docx) · [PDF local](../out/qa/planos_elenco_20261214/ficha_tecnica_landau_l1.pdf) · [GDD](11-gdd.md) · [Identidade](../data/source_art/concept_art/lord_of_the_sword/lord_of_the_sword_concept_sheet_v1.png)

## Duelo

Conceito V1. Túnica verde, faixa e cabelo ao vento, aljava diagonal. Jovem do norte, sem coroa ou escudo. Distinguir o perfil do arco da linha da espada.

O original associa arco ao botão 1 e espada ao 2. Conservar essa memória nos especiais. No solo o arco tem duas alturas. Durante o salto, o botão 1 aciona gestos físicos. Soltar o direcional de marcha ao assumir o ataque.

Ele verifica a distância até uma árvore fora de quadro, prende o pé e vira o olhar. Na vitória, baixa o braço e observa o vento na faixa. Na derrota, um joelho toca o chão.

A pausa do vale denuncia o lado escolhido. A mão aberta mede espaço e a troca de perfil anuncia a entrada. O adversário pode avançar antes do novo apoio.

Duas notas de corda para a linha alta e uma grave para a baixa. O ruído da folha cessa na imobilidade. A espada ganha som curto e claro.

## Comandos e tempos

Virada para cada lado. P em pé, B agachado, A no ar. Os três tempos em quadros de lógica indicam preparação, atividade e retorno. PV é dano, MP é custo.

| ID | Ação | Direita | Esquerda | PV | MP | Tempos | Área ou evento |
|---|---|---|---|---|---|---|---|
| P01 | Palma do norte | 1 breve | 1 breve | 4 | 0 | 3 / 2 / 8 | X 4–18   Y 22–39 |
| P02 | Ombro de Balala | 1 longo | 1 longo | 9 | 0 | 8 / 3 / 15 | X 6–24   Y 20–45 |
| P03 | Corte de trilha | 2 breve | 2 breve | 6 | 0 | 5 / 3 / 10 | X 7–30   Y 17–33 |
| P04 | Arco do norte | 2 longo | 2 longo | 12 | 0 | 11 / 4 / 19 | X 9–41   Y 16–46 |
| B01 | Mão na relva | ↓ + 1 breve | ↓ + 1 breve | 4 | 0 | 4 / 2 / 8 | X 3–17   Y 5–14 |
| B02 | Ombro da encosta | ↓ + 1 longo | ↓ + 1 longo | 9 | 0 | 7 / 3 / 15 | X 4–20   Y 21–49 |
| B03 | Fio da margem | ↓ + 2 breve | ↓ + 2 breve | 5 | 0 | 5 / 3 / 12 | X 7–27   Y 2–11 |
| B04 | Vale de Balala | ↓ + 2 longo | ↓ + 2 longo | 10 | 0 | 10 / 3 / 21 | X 9–36   Y 1–12 |
| A01 | Mão do viajante | 1 breve | 1 breve | 4 | 0 | 3 / 2 / 7 | X 4–18   Y 19–32 |
| A02 | Ombro em queda | 1 longo | 1 longo | 9 | 0 | 6 / 3 / 13 | X 4–23   Y 5–31 |
| A03 | Corte no vento | 2 breve | 2 breve | 6 | 0 | 4 / 3 / 9 | X 8–27   Y 14–31 |
| A04 | Arco da copa | 2 longo | 2 longo | 12 | 0 | 8 / 4 / 13 | X 8–38   Y 0–32 |
| G01 | Volta do vale | → + 1+2 | ← + 1+2 | 16 | 0 | 7 / 3 / 32 | X 0–13   Y 16–44 |
| E01 | Flecha da copa | ↓↘→ + 1 | ↓↙← + 1 | 8 | 0 | 11 / 1 / 19 | X 14–110 Y 48–51 |
| E02 | Flecha da raiz | ↓↙← + 1 | ↓↘→ + 1 | 9 | 0 | 15 / 1 / 22 | X 14–94 Y 6–10 |
| E03 | Encosta de Marill | →↓↘ + 2 | ←↓↙ + 2 | 12 | 0 | 8 / 5 / 20 | X 9–33 Y 42–82 |
| D01 | Passo entre árvores | ↓↙← + 2 | ↓↘→ + 2 | 0 | 1 | 5 / 7 / 15 | Y 0–32 em f6–12 |
| E04 | Corrente de Balala | ↓↘→ + 2 | ↓↙← + 2 | 16 | 4 | 12 / 5 / 22 | X 10–36 Y 14–42 |
| S01 | Juramento de Baljinya | ↓→↓→ + 1 | ↓←↓← + 1 | 25 | 8 | 18 / 1 / 32 | X 16–136 Y 20–37 |
| U01 | Promessa do norte | ←← + 2 | →→ + 2 | 0 | +1 | 19 / 1 / 15 | Ganho em f20 |
| U02 | Eco de Marill | →←→ + 1 | ←→← + 1 | 0 | 0 | 5 / 3 / 14 | X 0–32   Y 12–51 |
| S02 | As três provas | ↓↘→↓↘→ + 2 | ↓↙←↓↙← + 2 | KO | 8 | 6 / 24 / 22 | Até 10 px/f |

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

**P01 · Palma do norte**
Fixar pé → Abrir palma → Repor mão. Médio. Recuperar a iniciativa. Duas notas de corda para a linha alta e uma grave para a baixa. O ruído da folha cessa na imobilidade. A espada ganha som curto e claro. P01 limpo permite P03 com 2 breve durante a pausa, até 10 PV. Cancelar o retorno após a atividade. P02 isolado admite E01 na primeira leitura da recuperação. Medir se os 20 f permitem contato. Nenhuma rota sobre guarda. 4 PV. Pausa de 4 f, reação de 10 f, recuo de 3 px. Guarda alta ou baixa. Bloqueio de 5 f, recuo de 2 px. Zero dano. Exposição de 8 f após a extensão. Sem cancelamento no vazio. Conferir X a 17, 18 e 19 px e a borda Y de 39 px. Testar em pé, agachado e na transição da guarda.

**P02 · Ombro de Balala**
Rodar túnica → Fechar ombro → Parar peso. Médio. Abrir distância. Duas notas de corda para a linha alta e uma grave para a baixa. O ruído da folha cessa na imobilidade. A espada ganha som curto e claro. P01 limpo permite P03 com 2 breve durante a pausa, até 10 PV. Cancelar o retorno após a atividade. P02 isolado admite E01 na primeira leitura da recuperação. Medir se os 20 f permitem contato. Nenhuma rota sobre guarda. 9 PV. Pausa de 11 f, reação de 20 f, recuo de 7 px. Guarda alta ou baixa. Bloqueio de 9 f, recuo de 5 px. Zero dano. Exposição de 15 f após a extensão. Sem cancelamento no vazio. Conferir X a 23, 24 e 25 px e a borda Y de 45 px. Testar em pé, agachado e na transição da guarda.

**P03 · Corte de trilha**
Firmar sola → Linha curta → Recolher braço. Médio. Impedir passo livre. Duas notas de corda para a linha alta e uma grave para a baixa. O ruído da folha cessa na imobilidade. A espada ganha som curto e claro. Encerrar a ação e recompor a guarda. Sem cancelamento por contato. 6 PV. Pausa de 4 f, reação de 10 f, recuo de 3 px. Guarda alta ou baixa. Bloqueio de 5 f, recuo de 2 px. Zero dano. Exposição de 10 f após a extensão. Sem cancelamento no vazio. Conferir X a 29, 30 e 31 px e a borda Y de 33 px. Testar em pé, agachado e na transição da guarda.

**P04 · Arco do norte**
Torcer faixa → Traçar meia-lua → Refazer perfil. Médio. Punir o fim de um avanço. Duas notas de corda para a linha alta e uma grave para a baixa. O ruído da folha cessa na imobilidade. A espada ganha som curto e claro. Encerrar a ação e recompor a guarda. Sem cancelamento por contato. 12 PV. Pausa de 11 f, reação de 20 f, recuo de 7 px. Guarda alta ou baixa. Bloqueio de 9 f, recuo de 5 px. Zero dano. Exposição de 19 f após a extensão. Sem cancelamento no vazio. Conferir X a 40, 41 e 42 px e a borda Y de 46 px. Testar em pé, agachado e na transição da guarda.

**B01 · Mão na relva**
Dobrar joelho → Abrir mão → Elevar pulso. Baixo. Marcar a base adiantada. Duas notas de corda para a linha alta e uma grave para a baixa. O ruído da folha cessa na imobilidade. A espada ganha som curto e claro. Encerrar a ação e recompor a guarda. Sem cancelamento por contato. 4 PV. Pausa de 4 f, reação de 10 f, recuo de 3 px. Guarda baixa. Bloqueio de 5 f, recuo de 2 px. Zero dano. Exposição de 8 f após a extensão. Sem cancelamento no vazio. Conferir X a 16, 17 e 18 px e a borda Y de 14 px. Testar em pé, agachado e na transição da guarda.

**B02 · Ombro da encosta**
Assentar base → Subir ombro → Parar impulso. Médio. Cortar pressão próxima. Duas notas de corda para a linha alta e uma grave para a baixa. O ruído da folha cessa na imobilidade. A espada ganha som curto e claro. Encerrar a ação e recompor a guarda. Sem cancelamento por contato. 9 PV. Pausa de 11 f, reação de 20 f, recuo de 7 px. Guarda alta ou baixa. Bloqueio de 9 f, recuo de 5 px. Zero dano. Exposição de 15 f após a extensão. Sem cancelamento no vazio. Conferir X a 19, 20 e 21 px e a borda Y de 49 px. Testar em pé, agachado e na transição da guarda.

**B03 · Fio da margem**
Baixar braço → Passar rente → Fechar base. Baixo. Vencer defesa em pé. Duas notas de corda para a linha alta e uma grave para a baixa. O ruído da folha cessa na imobilidade. A espada ganha som curto e claro. Encerrar a ação e recompor a guarda. Sem cancelamento por contato. 5 PV. Pausa de 4 f, reação de 10 f, recuo de 3 px. Guarda baixa. Bloqueio de 5 f, recuo de 2 px. Zero dano. Exposição de 12 f após a extensão. Sem cancelamento no vazio. Conferir X a 26, 27 e 28 px e a borda Y de 11 px. Testar em pé, agachado e na transição da guarda.

**B04 · Vale de Balala**
Rodar quadril → Varrer a linha → Recolher braço. Baixo. Derrubar na distância média. Duas notas de corda para a linha alta e uma grave para a baixa. O ruído da folha cessa na imobilidade. A espada ganha som curto e claro. Encerrar a ação e recompor a guarda. Sem cancelamento por contato. 10 PV. Pausa de 11 f e queda abrupta. 38 f no chão, sem levantar antes. Guarda baixa. Bloqueio de 9 f, recuo de 5 px. Zero dano. Exposição de 21 f após a extensão. Sem cancelamento no vazio. Conferir X a 35, 36 e 37 px e a borda Y de 12 px. Testar em pé, agachado e na transição da guarda.

**A01 · Mão do viajante**
Firmar cotovelo → Abrir mão → Virar ombro. Médio. Contestar a subida. Duas notas de corda para a linha alta e uma grave para a baixa. O ruído da folha cessa na imobilidade. A espada ganha som curto e claro. Encerrar a ação e recompor a guarda. Sem cancelamento por contato. 4 PV. Pausa de 4 f, reação de 10 f, recuo de 3 px. Guarda alta ou baixa. Bloqueio de 5 f, recuo de 2 px. Zero dano. Pousar encerra a caixa. Um ataque por salto. Ao tocar o chão, recuperar em 4 f. Conferir X a 17, 18 e 19 px e a borda Y de 32 px. Comparar subida, ápice e último quadro antes do chão.

**A02 · Ombro em queda**
Inclinar eixo → Descer de lado → Endireitar. Por cima. Cruzar guarda baixa. Duas notas de corda para a linha alta e uma grave para a baixa. O ruído da folha cessa na imobilidade. A espada ganha som curto e claro. Encerrar a ação e recompor a guarda. Sem cancelamento por contato. 9 PV. Pausa de 11 f, reação de 20 f, recuo de 7 px. Guarda alta. Bloqueio de 9 f, recuo de 5 px. Zero dano. Pousar encerra a caixa. Um ataque por salto. Ao tocar o chão, recuperar em 4 f. Conferir X a 22, 23 e 24 px e a borda Y de 31 px. Comparar subida, ápice e último quadro antes do chão.

**A03 · Corte no vento**
Erguer punho → Cruzar frente → Dobrar braço. Médio. Conter encontro aéreo. Duas notas de corda para a linha alta e uma grave para a baixa. O ruído da folha cessa na imobilidade. A espada ganha som curto e claro. Encerrar a ação e recompor a guarda. Sem cancelamento por contato. 6 PV. Pausa de 4 f, reação de 10 f, recuo de 3 px. Guarda alta ou baixa. Bloqueio de 5 f, recuo de 2 px. Zero dano. Pousar encerra a caixa. Um ataque por salto. Ao tocar o chão, recuperar em 4 f. Conferir X a 26, 27 e 28 px e a borda Y de 31 px. Comparar subida, ápice e último quadro antes do chão.

**A04 · Arco da copa**
Fechar cotovelo → Traçar diagonal → Firmar joelhos. Por cima. Ameaçar o pouso distante. Duas notas de corda para a linha alta e uma grave para a baixa. O ruído da folha cessa na imobilidade. A espada ganha som curto e claro. Encerrar a ação e recompor a guarda. Sem cancelamento por contato. 12 PV. Pausa de 11 f, reação de 20 f, recuo de 7 px. Guarda alta. Bloqueio de 9 f, recuo de 5 px. Zero dano. Pousar encerra a caixa. Um ataque por salto. Ao tocar o chão, recuperar em 4 f. Conferir X a 37, 38 e 39 px e a borda Y de 32 px. Comparar subida, ápice e último quadro antes do chão.

**G01 · Volta do vale**
Passo curto → Prender o rival → Separar os corpos. Agarrão. Prender o eixo dos dois apoios antes de girar. O adversário cede no contato, e o som do piso fecha a separação. Uma captura. Congelar a trajetória na parede. Liberar as duas caixas ao cair. 16 PV e queda comum a 22 px. Sem troca de lado no canto. Vence guarda terrestre. Salto e afastamento escapam. Braços recolhem durante 32 f. Sem travar a vítima. Ensaiar a 13 e 14 px e com os pés fora do chão.

**E01 · Flecha da copa**
Firmar pés → Emitir no alto → Baixar arco. Linha alta. A aljava permanece estável. A faixa para no instante em que o corpo assume o perfil alto e volta a mover-se na recuperação. Duas notas anunciam a linha alta. Travar E02 e S01 até o objeto sair de cena. Conservar só o percurso restante na reflexão. 4 px por f durante 24 f. 8 PV, pausa 4 f, reação 12 f, recuo 5 px. Em pé, zero dano e 8 f. Agachar deixa passar. Refletível uma vez. Após 96 px desaparece. Sem segundo disparo simultâneo. Testar Y 47 e 48 e volta após reflexão. Impedir disparo em voo.

**E02 · Flecha da raiz**
Ajoelhar → Emitir rente → Erguer corpo. Linha baixa. O joelho toca o solo antes de a faixa cruzar o ombro. A altura da cabeça permite reconhecer a troca de linha. Uma nota grave substitui o par agudo. Travar E01 e S01 enquanto o objeto existir. 4 px por f durante 20 f. 9 PV e reação de 15 f. Recuo 6 px. Baixa, zero dano e bloqueio de 9 f. Salto escapa. Sair da linha antes da emissão. Um objeto compartilhado com E01. Verificar a troca de postura e que E01 continua indisponível.

**E03 · Encosta de Marill**
Curvar corpo → Arco ascendente → Fechar guarda. Antiaéreo. O cabelo perde altura com o tronco, depois a linha do arco se abre de uma vez diante da subida rival. Som ascendente breve. A extremidade superior tem de ficar visível até f13. 12 PV, pausa de 11 f e queda comum. Alta ou aérea, 1 PV e 10 f. Curto demais ou por trás vence o arco. Testar contato a 8 e 9 px e ataque na volta.

**D01 · Passo entre árvores**
Dobrar joelho → Baixar perfil → Reerguer. Esquiva alta. A aljava inclina junto com a coluna. O rosto acompanha a queda da caixa sem reduzir o desenho inteiro. O pano toca o chão na primeira leitura baixa. Em f13 restaurar o perfil normal. Reduz a altura do corpo. Sem avanço ou contra-ataque. Ataque alto pode passar por cima. Baixos e agarrões atingem. A volta é vulnerável. Sem reflexão ou imunidade. Comparar ameaça em Y 32 e 33 durante a janela.

**E04 · Corrente de Balala**
Plantar sola → Arco projetado → Repor peso. Travessia. A faixa indica a partida. O passo ganha extensão enquanto o arco da espada ocupa a frente sem mudar a escala do tronco. O apoio final interrompe o som. Parar no rival ou parede. Nunca transportar o alvo para o outro lado. Pausa 6 imagens na faixa. Deslocar 4 px por f. 16 PV e queda comum. Alta ou baixa, 2 PV e bloqueio de 11 f. Pular a faixa ou esperar o fim do passo. Testar alcance total de 56 px e freio na parede.

**S01 · Juramento de Baljinya**
Firmar o norte → Traçar luz → Soltar o ar. Faixa frontal. As três folhas da promessa se alinham no centro. A luz se prolonga até a posição em que o rival precisa decidir. A terceira nota libera a onda. O sinal de fundo não cria acerto nas costas. Pausa de 10 imagens no arco. Onda de 6 px por f por 20 f, um contato de 25 PV e queda. Alta ou baixa, 3 PV e 14 f. Saltar cedo vence. Recusar com objeto ocupado antes de debitar. Vulnerável após emissão. Testar salto no início e fim. Uma passagem, sem retorno.

**U01 · Promessa do norte**
Baixar defesa → Promessa do norte → Retomar guarda. Provocação. Ao sair da guarda, manter o gesto de promessa do norte até o ganho. O sinal visual precisa sobreviver à interrupção após f20. Recarga de 120 f desde a entrada, inclusive na falha. +1 MP para o autor em f20. Limite 8. Sinal agudo só se ganhar. Sem ataque. Avançar e interromper. Antes de f20 perde o ganho. Depois conserva o ponto. Interromper em f19 e f21. Repetir com 7 e 8 MP.

**U02 · Eco de Marill**
Firmar apoio → Eco de Marill → Reabrir guarda. Atordoamento. Um sinal curto antecede a tentativa. Marcar as estrelas somente depois do contato. Apagar o indicador quando o rival recuperar o controle. Exige 8 MP. Usa a tentativa do round na entrada, conserva a barra. Sem dano. Até 84 f de tontura. Exibir estrelas. Um golpe comum encerra o estado. Guarda alta ou baixa evita. Sem dano. Salto evita a captura terrestre. Fora da faixa, recuperar por 14 f. Sem perseguição. Testar vida 25 e 26, barra 7 e 8, alvo livre e alvo já em reação.

**S02 · As três provas**
Fixar direção → Avançar ao toque → Retomar a base. Finalização. A aproximação termina no primeiro contato elegível. Preservar a orientação até a confirmação. A folha presa ao ombro voa para a frente. A silhueta da árvore de Marill aparece onde ela para. Reservar 8 MP. Pausa de 12 imagens antes da ação. Avançar até 240 px. Encerrar ao tocar. Revalidar no contato terrestre a até 12 px, debitar e exibir os 100 quadros. Atribuir uma vitória. Escapar da tontura ou sair da linha impede a confirmação. Soltar reserva sem custo. Sem corte ou mudança no placar. Retorno de 22 f. Testar ambos os cantos, 24 e 25 PV no rival e fim da tontura um quadro antes do toque.

## Finalização em 100 imagens após o contato

**14 f · As três provas**
A folha presa ao ombro voa para a frente. A silhueta da árvore de Marill aparece onde ela para.

**18 f · A árvore**
O vento aponta uma saída na copa. Landau segue com os olhos o ramo que cede.

**18 f · O vale**
Uma sombra de goblin fecha Balala. Uma linha de luz cruza o vale e abre a passagem.

**18 f · A estátua**
Uma fenda atravessa a pedra. O som grave da base responde à nota do arco.

**16 f · O norte**
A luz encontra a faixa do próprio Landau na arena. O adversário volta à mesma posição.

**16 f · A promessa**
O arco da espada completa o traço da fenda. Um impacto e a folha pousa.

## Ensaios

**Primeiro ensaio**
Usar Alis a 72 px. Comparar E01 em pé, agachada e com reflexão. Repetir com E02 e salto. Confirmar que a marcha termina antes da emissão e o objeto refletido conserva só o percurso restante.

**Resposta ao plano**
Contra Alis, a flecha alta pode voltar refletida. Contra o Guerreiro, a flecha baixa passa sob a defesa especial. O rival pode saltar cedo e ocupar o intervalo da troca.

**Ligações**
P01 limpo permite P03 com 2 breve durante a pausa, até 10 PV. Cancelar o retorno após a atividade. P02 isolado admite E01 na primeira leitura da recuperação. Medir se os 20 f permitem contato. Nenhuma rota sobre guarda.

**Leitura**
O perfil da aljava fica fixo às costas enquanto os ombros viram. Mostrar o apoio antes da mudança de linha. A faixa segue a cabeça com atraso, sem deslocar o rosto.

**Colisão**
Propor corpo X −9 a 9 e Y 0 a 65 em pé. Agachado, X −11 a 11 e Y 0 a 42. No ar, X −9 a 9 e Y 0 a 51. Rever as bordas pela arte e medir o par em sobreposição. Em projéteis, um objeto por autor, encerrar no fim do round.

**Prova futura**
Medir reação após defesa, contato e erro nos dois lados e no canto. Gravar SHA, comandos, vídeo e áudio isolado no Emulicious. Medir pior VBlank e três janelas NTSC, alvo 60 e piso 58 FPS em cada uma. Até 8 sprites por linha e 64 na SAT.

## Referências de origem

**[Manual de Lord of the Sword para SMS](https://www.smspower.org/seganotebook/lordswd/manual/lordswdm.html)**
O reino e as três provas dão a motivação. Marill, Balala e a estátua guiam o desfecho.

**[Lord of the Sword · controles no SMS](https://www.gamesdatabase.org/game/sega-master-system/lord-of-the-sword)**
Espada no botão 2, arco no 1 em pé ou ajoelhado, compromisso de parar para atacar. Os direcionais do duelo são originais.
