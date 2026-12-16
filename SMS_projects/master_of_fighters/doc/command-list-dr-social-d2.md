# Dr. Ferdinand Social · Master of Darkness · Plano de luta D2

Proposta de 15/12/2026. O plano preserva as seis ações da D1 e propõe 18 novas. O congelamento dos sprites de 04/11 continua vigente. Sem encomenda de arte, implementação ou prova em ROM.

[Word editável](ficha_tecnica_dr_social_d2.docx) · [PDF local](../out/qa/social_plano_d2/ficha_tecnica_dr_social_d2.pdf) · [Plano anterior](command-list-dr-social-d1.md) · [Índice do elenco](planos-de-luta-elenco.md)

Social mede o espaço pelo som da bengala. Quando o rival erra por um passo, ele decide entre ocupar o corredor e aguardar a próxima intenção. A defesa de quem percebe o truque é simples. Basta mudar o tempo do ataque.

A 32 px, o toque de bengala ainda alcança. Um passo além e ele erra. Até 45 px, a estocada cobre a distância, mas a recuperação passa de 14 para 24 quadros. Um rival que induza o erro ganha tempo para entrar.

**24 ações.** Doze normais, um agarrão, seis técnicas derivadas das duas famílias de especiais, uma esquiva, duas utilidades e dois Supers. O repertório de outubro continua identificável por P01, B01, P02, E01, E02 e S01. O dono ainda precisa avaliar a ampliação e a leitura dos comandos.

## Comandos e tempos

P em pé, B agachado, A no ar. Os tempos indicam preparação, atividade e retorno no vazio, nessa ordem. PV é dano. MP é custo, exceto +1 de ganho na provocação. Página indica a ficha completa em Word e PDF.

| Pág. | ID | Ação | Direita | Esquerda | PV | MP | Tempos | Área ou evento |
|---|---|---|---|---|---|---|---|---|
| 6 | P01 | Jab de luva | 1 breve | 1 breve | 4 | 0 | 3 / 2 / 8 | X 4–17   Y 27–40 |
| 7 | P02 | Toque de bengala | 2 breve | 2 breve | 8 | 0 | 7 / 3 / 14 | X 8–32   Y 20–39 |
| 8 | P03 | Ombro de Whitechapel | 1 longo | 1 longo | 10 | 0 | 8 / 3 / 16 | X 3–22   Y 19–43 |
| 9 | P04 | Badalada do Big Ben | 2 longo | 2 longo | 12 | 0 | 15 / 4 / 22 | X 10–34   Y 12–52 |
| 10 | B01 | Bota de contenção | ↓ + 1 breve | ↓ + 1 breve | 5 | 0 | 4 / 3 / 11 | X 6–21   Y 2–12 |
| 11 | B02 | Sinal da ponte | ↓ + 2 breve | ↓ + 2 breve | 6 | 0 | 5 / 3 / 11 | X 9–29   Y 15–29 |
| 12 | B03 | Sino da capela | ↓ + 1 longo | ↓ + 1 longo | 9 | 0 | 7 / 4 / 17 | X 2–17   Y 36–69 |
| 13 | B04 | Ronda do Tâmisa | ↓ + 2 longo | ↓ + 2 longo | 10 | 0 | 10 / 4 / 23 | X 8–35   Y 0–11 |
| 14 | A01 | Luva de encontro | 1 breve | 1 breve | 4 | 0 | 2 / 3 / 7 | X 4–17   Y 19–34 |
| 15 | A02 | Toque suspenso | 2 breve | 2 breve | 6 | 0 | 4 / 3 / 10 | X 9–30   Y 14–29 |
| 16 | A03 | Queda do investigador | 1 longo | 1 longo | 10 | 0 | 6 / 4 / 13 | X 3–23   Y 1–32 |
| 17 | A04 | Arco da torre | 2 longo | 2 longo | 12 | 0 | 8 / 4 / 15 | X 10–36   Y 3–36 |
| 18 | G01 | Troca de cavalheiros | → + 1+2 | ← + 1+2 | 16 | 0 | 7 / 3 / 32 | X 0–13   Y 16–44 |
| 19 | E01 | Estocada de rapieira | ↓↘→ + 1 | ↓↙← + 1 | 14 | 0 | 11 / 3 / 24 | X 14–45   Y 25–38 |
| 20 | E02 | Bumerangue de aço | ↓↘→ + 2 | ↓↙← + 2 | 10 | 0 | 15 / 1 / 21 | X 12–92   Y 24–44 |
| 21 | E03 | Arco do campanário | →↓↘ + 1 | ←↓↙ + 1 | 12 | 0 | 8 / 5 / 22 | X 16–36   Y 43–84 |
| 22 | E04 | Arco da margem | ↓↙← + 2 | ↓↘→ + 2 | 8 | 1 | 17 / 1 / 23 | X 12–72   Y 4–10 |
| 23 | E05 | Intervalo de Westminster | ↓↙← + 1 | ↓↘→ + 1 | 13 | 2 | 17 / 3 / 23 | X 16–39   Y 20–36 |
| 24 | E06 | Órbita da meia-noite | →↓↘ + 2 | ←↓↙ + 2 | 18 | 4 | 19 / 1 / 27 | X 16–112   Y 18–78 |
| 25 | D01 | Passo de neblina | ↓↓ + 2 | ↓↓ + 2 | 0 | 1 | 5 / 7 / 16 | Y 0–30 em f6–12 |
| 26 | U01 | Acertar o relógio | ←← + 2 | →→ + 2 | 0 | +1 | 19 / 1 / 15 | Crédito em f20 |
| 27 | U02 | Contradição | →←→ + 1 | ←→← + 1 | 0 | 0 | 5 / 3 / 14 | X 0–32   Y 12–51 |
| 28 | S01 | Laudo Final | Neutro + 1+2 | Neutro + 1+2 | 26 | 8 | 4 / 6 / 32 | X 1–22   Y 19–57 |
| 29 | S02 | O último álibi | ↓↘→↓↘→ + 2 | ↓↙←↓↙← + 2 | KO | 8 | 6 / 24 / 22 | Até 10 px por f |

## Controle e prioridade

**Botões e duração**
1 e 2 selecionam ações conforme a postura. No chão, soltar antes da 6ª leitura dá o breve. No ar, o limite é a 4ª leitura. Sustentar até o limite dá o longo. Uma pressão por ação. A escolha de postura fica fixa na entrada.

**Dois botões juntos**
Exigir duas pressões novas na mesma leitura. Em pé, frente exata pede G01, mesmo com a barra cheia. Em neutro, 8 MP dão S01 e abaixo disso sai P01. Outra direção ou postura recusa o acorde. Com 1 f de diferença, manter o primeiro botão.

**Gestos**
Frente acompanha o rival. Espelhar as horizontais e limpar o histórico ao virar. Até 16 f por etapa, 18 f entre os dois quartos de S02. Soltar entre toques iguais. Os gestos exigem a sequência completa e uma nova pressão final.

**Prioridade**
Verificar estado livre ou ligação válida. Resolver o acorde primeiro. Com um botão, ler S02, U02, o gesto mais longo que termina na direção atual e enfim o normal. Sem recurso, recusar o gesto completo, sem ativar o sufixo.

**Direcional e guarda**
Andar, recuar, agachar e saltar. Soltar cima nos 3 f de compressão dá salto curto. Trás protege em pé ou no ar. Baixo e trás cobre baixo e médio. Guarda precisa nos 2 f iniciais elimina dano residual. Quatro fortes normais bloqueados na mesma pressão abrem 20 f.

**Energia**
100 PV e 0–8 MP. Cobrar na entrada, exceto a reserva de S02. Um contato ofensivo válido rende 1 MP ao autor, inclusive bloqueado. Sofrer acerto direto rende 1 MP. Sem crédito ofensivo pelo Laudo, U02 ou S02. U01 tem crédito próprio.

**Medidas**
f conta lógica a partir da aceitação. Pausas suspendem a ação. X avança desde o apoio e Y sobe da sola atual, em pixels com extremos inclusivos. Em voo, uma ação por salto. Pousar encerra o ataque e impõe 4 f de recuperação.

**Impacto**
Na ausência de valor próprio, usar pausa de 4 f para normais breves e 11 f para longos. Normais defendidos tiram zero PV. Guarda, erro, reação livre ou queda encerram a ligação. Um único contato por ação.

## Atuação e leitura

**Identidade**
Conceito CPS2 V4. Cabelo grisalho, óculos de latão, casaco azul e ciano. O violeta identifica apenas o rastro do bumerangue de aço.

**Entrada e saída**
Observar um indício no chão, alinhar o olhar ao rival e marcar a distância com um toque. Na vitória, ajustar a luva e consultar as horas. Na derrota, a mão procura os óculos e o gesto fica pela metade.

**Som**
Madeira marca distância. A nota de metal identifica a família da rapieira. O bumerangue sobe de tom na ida e desce na volta. O tique do relógio distingue os dois finais. Todo sinal sonoro precisa de uma pista visual equivalente.

**Bengala e bota**
P02 testa o corredor. Se o rival recuar além de 32 px, escolher entre esperar ou arriscar E01. B01 testa os pés. P04 pune a guarda baixa com uma preparação que o adversário consegue ver.

**Três leituras da rapieira**
E01 pune em linha. E03 protege do salto distante. E05 cede espaço e sai com atraso mesmo no vazio. O único movimento que exige um ataque rival para responder é S01.

**Três trajetórias de aço**
E02 força decisão na linha média. E04 ocupa o piso. E06 ameaça o pouso. As três dividem um único objeto e recusam novo lançamento até a recepção. O retorno nunca causa outro acerto.

**Dois desfechos**
S01 consome a barra na tentativa e só responde a contato físico elegível. S02 pede primeiro a tontura de U02. O museu de cera aparece apenas quando a entrada é confirmada no round decisivo.

**O risco de esperar**
Alis pode simular a entrada e lançar Fire. Reiki alterna a altura no curto alcance. Landau pode aguardar a volta do objeto e atacar por baixo. Usar essas três respostas para avaliar a leitura de Social.

## Ligações e respostas

**Jab → toque**
P01 limpo. Registrar 2 breve na pausa de 4 f. Trocar o retorno pela preparação de P02 após a última atividade. Até 12 PV. A ligação termina no toque, mesmo com nova entrada.

**Toque → estocada**
P02 isolado. Completar E01 até o fim da pausa de 8 f. Entrar no primeiro f de retorno. Até 22 PV. A janela permite o teste temporal. Ainda é preciso alcançar o alvo após 6 px de recuo.

**Sem cadeia garantida**
Bloqueio, erro ou falta de alcance devolvem a decisão ao rival. Sem ligação direta para o Laudo. Nenhuma sequência autorizada supera dois acertos.

**Atordoamento → fechamento**
U02 exige 8 MP e Social com 1–25 PV. Preserva a barra e gasta a tentativa. S02 só entra com o rival ainda tonto, vivo entre 1 e 24 PV, em round que possa encerrar a luta. A defesa volta com o fim da tontura.

**Objeto em trânsito**
E02, E04 e E06 usam apenas uma vaga. Ao tocar, bloquear ou chegar ao limite, iniciar retorno sem dano até a mão atual. Interromper antes da emissão cancela o objeto. Depois dela, a trajetória já emitida segue. Limpar no KO ou fim de round.

**Sinais de leitura**
O violeta segue apenas o aço. Pistas de defesa, acerto e erro devem continuar legíveis com o som desligado. A 1×, conferir se o gesto altera a silhueta antes da atividade.

## Fichas de ação

### P01 · Jab de luva

Médio · Sair da pressão. O cotovelo abre a manga antes da luva. Um toque abafado distingue o jab do estalo da bengala.

Conter manga (f1–3) → Mostrar luva (f4–5) → Voltar à lapela (f6–13).

- **Acerto ou ganho** — Reação de 10 f e recuo de 3 px. Admite P02 após acerto limpo.
- **Defesa** — Ambas, 5 f. Sem dano.
- **Erro ou interrupção** — Braço recolhe em 8 f. Ceder um passo deixa o jab curto.
- **Regra** — Aceitar o 2 breve durante a pausa. P02 só substitui o retorno. Não liberar E01 por essa rota.
- **Teste** — Testar a 17 e 18 px, e confirmar que o segundo botão fora da pausa não estende o jab.

### P02 · Toque de bengala

Médio · Controlar a distância. A ponta entra primeiro no espaço vazio. O som de madeira só ocorre no contato. A postura quase vertical separa o toque da estocada.

Suspender o tique (f1–7) → Toque curto (f8–10) → Repor apoio (f11–24).

- **Acerto ou ganho** — Pausa 8 f, reação 16 f e recuo 6 px. Admite E01 se iniciou a sequência.
- **Defesa** — Ambas, 8 f. Dano zero e sem acesso à estocada.
- **Erro ou interrupção** — O retorno expõe a frente durante 14 f. O rival pode entrar por dentro.
- **Regra** — Apenas o toque isolado confirmado permite E01. O acerto depois de P01 encerra o combo.
- **Teste** — Comparar a 32 e 33 px. Recuo do alvo pode levar a estocada para fora da faixa.

### P03 · Ombro de Whitechapel

Médio forte · Separar os corpos. O ombro encobre a gravata por um instante. O casaco termina o giro depois do tronco com som de tecido pesado.

Girar lapela (f1–8) → Fechar ombro (f9–11) → Soltar o casaco (f12–27).

- **Acerto ou ganho** — Reação 20 f e recuo de 10 px. Devolve a luta ao alcance de P02.
- **Defesa** — Ambas, 9 f. Recuo de 4 px.
- **Erro ou interrupção** — Um salto curto vence o compromisso. O eixo permanece no chão.
- **Regra** — Sem cancelamento. O afastamento oferece espaço para uma nova decisão.
- **Teste** — Medir o recuo no canto. Não atravessar o adversário quando faltar espaço.

### P04 · Badalada do Big Ben

Por cima, forte · Abrir guarda baixa. Um brilho sobe no aro dos óculos. A silhueta alta anuncia a descida, acompanhada por uma única badalada.

Erguer manga (f1–15) → Arco marcado (f16–19) → Assentar o peso (f20–41).

- **Acerto ou ganho** — Reação 20 f, recuo de 7 px. Rival permanece de pé.
- **Defesa** — Alta, 11 f. Sem dano.
- **Erro ou interrupção** — A preparação longa deixa entrar jab ou baixo. Sem rastrear o alvo.
- **Regra** — A badalada marca a primeira atividade. A barra de guarda conta só um forte.
- **Teste** — Testar troca da guarda baixa para alta entre f15 e f16.

### B01 · Bota de contenção

Baixo · Frear o avanço. O casaco abre perto do chão. A bota aparece por baixo da barra e produz um som curto de sola.

Ceder no joelho (f1–4) → Bota rente (f5–7) → Recompor (f8–18).

- **Acerto ou ganho** — Reação 10 f e recuo de 4 px. Sem queda.
- **Defesa** — Baixa, 6 f. Sem dano.
- **Erro ou interrupção** — Quem salta evita o contato e pode punir os 11 f de retorno.
- **Regra** — Também aceita a diagonal baixa parada com 1. O quarto de círculo completo tem prioridade.
- **Teste** — Distinguir diagonal mantida, quarto de círculo e descida tardia da guarda.

### B02 · Sinal da ponte

Médio · Conter quem agacha. A mão enluvada aparece entre os joelhos e a gola. O toque de madeira é mais agudo que o de P02.

Abaixar ombro (f1–5) → Traço curto (f6–8) → Voltar ao eixo (f9–19).

- **Acerto ou ganho** — Reação 10 f e recuo de 5 px. Alcança corpos agachados.
- **Defesa** — Ambas, 6 f. Sem dano.
- **Erro ou interrupção** — O espaço junto ao corpo fica livre para um ataque curto.
- **Regra** — Mantém a postura baixa se o jogador continuar segurando a direção.
- **Teste** — Comparar com B01 a 25 px. B02 alcança, mas a guarda alta também protege.

### B03 · Sino da capela

Antiaéreo forte · Proteger o espaço interno. A gola fecha, o ombro sobe junto com o olhar e a barra do casaco permanece perto do piso. Uma nota curta acompanha a elevação.

Baixar a gola (f1–7) → Erguer ombro (f8–11) → Recuar manga (f12–28).

- **Acerto ou ganho** — Queda comum no ar. Em pé, reação 18 f e recuo 4 px.
- **Defesa** — Alta ou aérea, 9 f. Sem dano.
- **Erro ou interrupção** — Ameaça baixa ou salto pelas costas escapa. Sem imunidade.
- **Regra** — Atende ao salto já próximo. E03 cobre a aproximação mais distante.
- **Teste** — Usar a borda inferior do rival em Y 69 e 70. Verificar a transição entre B03 e E03.

### B04 · Ronda do Tâmisa

Baixo forte · Derrubar no limite. O tecido azul abre em semicírculo, seguido pelo pé. O som arrastado termina quando a sola reencontra o chão.

Girar quadril (f1–10) → Varredura baixa (f11–14) → Parar o giro (f15–37).

- **Acerto ou ganho** — Queda abrupta de 38 f. Sem recuperação antecipada.
- **Defesa** — Baixa, 11 f. Sem dano.
- **Erro ou interrupção** — Alvo fora do chão evita a faixa. Punir na volta com aproximação curta.
- **Regra** — Sem novo golpe no adversário caído. Preservar o eixo na parede.
- **Teste** — Conferir o 38º quadro de queda e a primeira leitura livre depois dele.

### A01 · Luva de encontro

Médio aéreo · Contestar a subida. O punho claro se separa da manga azul no início da subida. A gola atrasa até o ápice.

Dobrar braço (f1–2) → Mostrar luva (f3–5) → Cobrir peito (f6–12).

- **Acerto ou ganho** — Reação 10 f, recuo de 3 px no solo. Rival no ar cai normalmente.
- **Defesa** — Ambas ou aérea, 5 f.
- **Erro ou interrupção** — Perde para um adversário que ficou abaixo da mão.
- **Regra** — Um ataque por salto. A manga não mantém a caixa ativa depois de f5.
- **Teste** — Conferir o contato na subida e a ausência de segunda tentativa na descida.

### A02 · Toque suspenso

Médio aéreo · Vencer o encontro lateral. O braço se destaca da cauda do casaco. Um estalo leve corta o som do salto no contato lateral.

Estabilizar eixo (f1–4) → Marcar a frente (f5–7) → Fechar linha (f8–17).

- **Acerto ou ganho** — Reação 11 f e recuo 5 px no solo. Queda comum no ar.
- **Defesa** — Ambas ou aérea, 6 f.
- **Erro ou interrupção** — A linha passa sobre quem espera no chão. Não corrige a altura.
- **Regra** — Mantém a trajetória original. O pouso extingue a caixa.
- **Teste** — Comparar dois saltos iguais com distância de 30 e 31 px.

### A03 · Queda do investigador

Por cima, forte · Entrar na vertical. O ombro entra na frente e os óculos recebem luz no início da descida. O som grave vem do pouso.

Juntar pernas (f1–6) → Descer de lado (f7–10) → Abrir o casaco (f11–23).

- **Acerto ou ganho** — Reação 18 f e recuo de 4 px no chão. Queda comum no ar.
- **Defesa** — Alta ou aérea, 10 f.
- **Erro ou interrupção** — A defesa antecipada permite responder ao pouso. Sem troca automática de lado.
- **Regra** — O peso é visual. Não alterar a curva do salto.
- **Teste** — Ativar pouco antes do chão. Confirmar o cancelamento da caixa no pouso.

### A04 · Arco da torre

Por cima, forte · Cobrir a diagonal. O casaco desenha a primeira metade da curva. A linha da bengala termina o arco, seguida por um acento grave.

Abrir silhueta (f1–8) → Arco em queda (f9–12) → Retomar base (f13–27).

- **Acerto ou ganho** — Reação 20 f, recuo 8 px no solo. Queda comum no ar.
- **Defesa** — Alta ou aérea, 11 f.
- **Erro ou interrupção** — A faixa interna permite passar por baixo. A direção permanece fixa.
- **Regra** — Uma colisão no arco. Nada atinge atrás do personagem depois do cruzamento.
- **Teste** — Conferir salto curto e longo. A distância interna de 9 px deve ficar livre.

### G01 · Troca de cavalheiros

Agarrão · Abrir a guarda próxima. O ombro vira antes do casaco. A silhueta dos dois se separa com dois sons de passo. O olhar retorna ao adversário.

Oferecer o passo (f1–7) → Girar os dois (f8–10) → Separar apoios (f11–42).

- **Acerto ou ganho** — Queda comum a 22 px. Inverter os lados apenas com espaço para os dois corpos.
- **Defesa** — Vence a guarda terrestre. Salto e afastamento evitam o contato.
- **Erro ou interrupção** — Fora do alcance, o giro abre a guarda por 32 f. Não acionar o Laudo.
- **Regra** — Direção frontal exata no acorde. Capturar uma vez. No canto, conservar os lados e limitar o recuo.
- **Teste** — A 13 e 14 px, testar com 7 e 8 MP. Em nenhum caso a tentativa consome a barra do Laudo.

### E01 · Estocada de rapieira

Médio · Punir uma extensão vazia. A cauda do casaco risca uma linha horizontal. O perfil longo e uma nota metálica distinguem a ação do toque de madeira.

Firmar eixo (f1–11) → Linha frontal (f12–14) → Recolher peso (f15–38).

- **Acerto ou ganho** — Pausa 11 f, reação 20 f e recuo de 9 px. Pode concluir P02.
- **Defesa** — Ambas, 1 PV residual e bloqueio de 10 f.
- **Erro ou interrupção** — Um passo para trás expõe os 24 f de volta. Sem correção de altura.
- **Regra** — O alcance de 33 a 45 px é a zona que P02 não alcança. Sem cancelamento de saída.
- **Teste** — Confirmar a punição de uma ação vazia a 45 px. Repetir a 46 px.

### E02 · Bumerangue de aço

Médio à distância · Forçar uma resposta. O aço claro precede o fio violeta. A mão de recepção aparece antes do retorno. O som de ida sobe e o da volta desce.

Marcar o arco (f1–15) → Emitir em f16 (f16) → Esperar a volta (f17–37).

- **Acerto ou ganho** — Pausa 8 f, reação 16 f, recuo 6 px. Iniciar volta inerte ao primeiro contato.
- **Defesa** — Ambas, 1 PV residual e bloqueio de 9 f. O retorno não atinge.
- **Erro ou interrupção** — No vazio, voltar após percorrer 80 px. O corpo fica livre em f38, mesmo com o objeto visível.
- **Regra** — Ida de 20 f a 4 px por f. Centro sobe de Y 26 a 42 em 10 f e volta a 26. Retorno inerte de 20 f.
- **Teste** — Tentar E04 durante a volta. Interromper antes e depois de f16. Verificar remoção no fim do round.

### E03 · Arco do campanário

Rapieira · antiaéreo · Interceptar salto distante. O tecido comprime no primeiro apoio. Uma linha de luz sobe na diagonal e some antes de o casaco voltar à posição inicial.

Inclinar a gola (f1–8) → Desenhar arco (f9–13) → Voltar à base (f14–35).

- **Acerto ou ganho** — Pausa 11 f e queda comum. Um contato mesmo quando o rival cai sobre o arco.
- **Defesa** — Alta ou aérea, 1 PV residual e 10 f de bloqueio.
- **Erro ou interrupção** — Aproximação rente ao piso ou a menos de 16 px escapa. Retorno de 22 f.
- **Regra** — A altura vem do arco. Social mantém os pés apoiados. B03 é a alternativa próxima.
- **Teste** — Comparar a 15, 16 e 36 px. Inverter a orientação enquanto o adversário cruza pelo alto.

### E04 · Arco da margem

Bumerangue · baixo · Obrigar a agachar. A barra do casaco aponta para a faixa baixa. O reflexo no piso acompanha a ida. O som perde altura antes da volta.

Abaixar eixo (f1–17) → Emitir em f18 (f18) → Recompor altura (f19–41).

- **Acerto ou ganho** — Pausa 6 f, reação 13 f, recuo de 4 px. Volta inerte no primeiro contato.
- **Defesa** — Baixa, 1 PV residual e bloqueio de 8 f.
- **Erro ou interrupção** — Um salto vence a faixa e pode alcançar a volta do corpo. O custo permanece.
- **Regra** — Centro em Y 7, meia-altura de 3 px. Percorre 60 px em 15 f a 4 px por f. Volta inerte de 15 f.
- **Teste** — Conferir 0 e 1 MP. Comparar guarda em pé, guarda baixa e aterrissagem no último quadro.

### E05 · Intervalo de Westminster

Rapieira · atraso · Punir quem avança cedo. Dois tiques separam o recuo da linha de luz. A lapela continua vulnerável. A ação termina mesmo quando ninguém tenta atacar.

Ceder o passo (f1–17) → Pausa e resposta (f18–20) → Recuperar eixo (f21–43).

- **Acerto ou ganho** — Pausa 10 f, reação de 18 f e recuo de 8 px. O movimento ocorre sempre no mesmo tempo.
- **Defesa** — Ambas, 1 PV residual e 11 f de bloqueio.
- **Erro ou interrupção** — Aguardar o segundo tique ou ocupar o espaço interno vence. Qualquer acerto interrompe o preparo.
- **Regra** — Recuar até 8 px de f2 a f5. Medir a área a partir do novo apoio. Sem captura, invulnerabilidade ou gatilho de contra-ataque.
- **Teste** — No centro, testar alcance final a 31 e 32 px da origem. Na parede, o recuo pode ser zero.

### E06 · Órbita da meia-noite

Bumerangue · arco alto · Cobrir o pouso distante. No brilho do aço, suspender a ação por 6 imagens. A curva surge acima do olhar. Um apito descendente avisa a chegada ao ponto marcado.

Buscar reflexo (f1–19) → Emitir em f20 (f20) → Receber o eco (f21–47).

- **Acerto ou ganho** — Pausa 11 f e queda comum. Um único contato. A sombra no piso não causa dano.
- **Defesa** — Alta ou aérea, 2 PV residuais e 12 f. Correr para dentro da curva também evita a descida.
- **Erro ou interrupção** — O alvo pode deixar a marca. Volta inerte por 24 f. Sem mudar a trajetória após a emissão.
- **Regra** — Em 24 f avançar 96 px. Centro em Y 38, 74 e 22 nos tempos 0, 12 e 24. Interpolar os trechos. Meia-altura 4 px.
- **Teste** — Comparar 3 e 4 MP. Testar alguém debaixo do ápice e outro no fim do arco. Apenas um alvo e um débito.

### D01 · Passo de neblina

Esquiva · Sair da linha alta. O casaco dobra sobre os joelhos. Os óculos continuam visíveis. Um som de tecido assinala o início, e o apoio no piso sinaliza a saída.

Fechar casaco (f1–5) → Abaixar perfil (f6–12) → Recuperar altura (f13–28).

- **Acerto ou ganho** — Apenas reduzir a altura da caixa corporal de f6 a f12. Sem ganho de barra ou dano.
- **Defesa** — Golpes que cruzam Y 0–30, baixos e agarrões continuam válidos.
- **Erro ou interrupção** — Recuperar altura em f13. Sem bloqueio automático durante os 16 f finais.
- **Regra** — Pés fixos e largura original. Nenhuma transformação ou contra-ação. A esquiva depende da altura real.
- **Teste** — Comparar as linhas Y 30 e 31 em f5, f6, f12 e f13. Conferir contra a flecha baixa de Landau.

### U01 · Acertar o relógio

Provocação · Recuperar um ponto. O reflexo dos óculos passa ao relógio. Um único tique agudo confirma o ganho, e a corrente assenta depois da manga.

Tirar o relógio (f1–19) → Ajustar o ponteiro (f20) → Guardar a corrente (f21–35).

- **Acerto ou ganho** — Conceder 1 MP ao próprio Social em f20. Máximo de 8. Sem outro ganho.
- **Defesa** — Sem ataque. A aproximação do rival interrompe o ganho se acertar a tempo.
- **Erro ou interrupção** — Interrompido antes do crédito, perde o ganho. Após o crédito, conserva o ponto.
- **Regra** — Recarga de 120 f a partir da entrada, inclusive se interrompido. Recusar com 8 MP. Se houver impacto em f20, resolver primeiro o impacto.
- **Teste** — Testar 7 e 8 MP e interrupção em f19, f20 e f21. Separar o ganho por sofrer dano do crédito da provocação.

### U02 · Contradição

Atordoamento · Abrir a finalização. Dois reflexos breves nos óculos anunciam o gesto. As estrelas só surgem no contato. A trilha perde uma nota enquanto o rival hesita.

Fixar o olhar (f1–5) → Marcar a pausa (f6–8) → Voltar à guarda (f9–22).

- **Acerto ou ganho** — Até 84 f de tontura sem dano. Preservar 8 MP. Golpe comum encerra o estado.
- **Defesa** — Guarda alta ou baixa e salto impedem a confirmação. Sem dano residual.
- **Erro ou interrupção** — Tentativa gasta no início. Fora da faixa, 14 f de retorno. Sem perseguição.
- **Regra** — Uma vez por round. Exigir Social com 1–25 PV e 8 MP, rival livre em pé. A tontura não congela a partida.
- **Teste** — Comparar 25 e 26 PV, 7 e 8 MP e o primeiro instante após o fim da tontura.

### S01 · Laudo Final

Contra-leitura · Ler o ataque físico. O relógio silencia ao travar a base. Leitura bem-sucedida devolve o tique no pivô. A manga cede no vazio, sem clarão.

LC · Observar (f1–4) → Ler o contato (f5–10) → LCW · Falha (f11–42).

- **Acerto ou ganho** — LCH após contato físico frontal alto ou médio entre f5 e f10. Aplicar uma queda e 26 PV uma vez. Ver página 30.
- **Defesa** — Baixo, agarrão, projétil, atraso e finta vencem. Na hipótese de captura válida, sem segunda defesa.
- **Erro ou interrupção** — Debitar 8 MP na entrada. Sem reembolso. No vazio, retornar em 32 f. Interrupção segue a reação normal.
- **Regra** — Não puxar alvo distante. Priorizar contato baixo simultâneo. A captura não dá MP ao autor. KO depende dos PV.
- **Teste** — Comparar f4, f5, f10 e f11. Testar também a 23 px. Frente com os dois botões deve pedir G01.

### S02 · O último álibi

Finalização · Encerrar a luta. Um reflexo passa pelos óculos em 12 imagens de pausa. Só o contato confirmado leva ao museu de cera. A luz retorna à mesma arena.

Reservar a barra (f1–6) → Avançar ao toque (f7–30) → Voltar se falhar (f31–52).

- **Acerto ou ganho** — Ao chegar a até 12 px do rival no chão, revalidar requisitos e debitar a reserva. Uma vitória após as 100 imagens da página 31.
- **Defesa** — O fim da tontura antes do contato impede a captura. O rival pode voltar a agir.
- **Erro ou interrupção** — Soltar a reserva na falha ou interrupção. Sem corte ou alteração no placar. No vazio, recuperar em 22 f.
- **Regra** — Partir de qualquer distância. Até 240 px em 24 f. Parar no contato. Limpar objetos ao confirmar. Não descontar PV duas vezes.
- **Teste** — Cruzar 24 e 25 PV do rival, 25 e 26 PV próprios e 7 e 8 MP. Conferir último f de tontura e o round que não encerra a luta.

## Super 1 · Laudo Final

**1–14 · Relógio**
O pêndulo para junto do contato local. Nenhum ajuste artificial de distância.

**15–32 · Leitura**
O Tâmisa surge no vidro dos óculos. O olhar encontra o ponto de contato.

**33–48 · Desvio**
O perfil do casaco cobre o quadro. O som de madeira substitui o tique.

**49–66 · Pivô**
A composição retorna ao eixo do duelo. O rival permanece no mesmo lado.

**67–80 · Conclusão**
Um único acento acompanha o impacto da resposta. Reservar uma reação de queda.

**81–100 · Retorno**
O relógio recomeça. Aplicar o resultado uma vez e voltar à arena.

## Super 2 · O último álibi

**1–12 · O último álibi**
O reflexo do Tâmisa atravessa os óculos. Um ruído de corrente acompanha o olhar.

**13–30 · Galeria de cera**
A luz percorre três silhuetas imóveis. Só uma sombra muda com a batida do relógio.

**31–46 · Indício**
Uma gota de cera cai antes da badalada. O reflexo no chão denuncia qual figura se moveu.

**47–64 · Laboratório**
A chama da lâmpada se alinha à sombra. O círculo da lente fecha sobre o indício. Silêncio.

**65–82 · Caso encerrado**
Um corte liga a lente ao aro dos óculos. Voltar à arena e ao rival real para o único impacto.

**83–100 · Veredito**
O relógio fecha. A luz recua no casaco. A queda termina antes de conceder uma única vitória.

## Ensaios futuros

**Toque ou estocada**
Alis em guarda. Testar as bordas frontais a 32, 33, 45 e 46 px, com Y 30. O toque perde alcance primeiro. Verificar o alcance da estocada depois do recuo do rival.

**Altura e atraso**
Contra Reiki, comparar P04 com B04. Contra Landau, conferir D01 em Y 30 e 31. Repetir E05 no centro e junto à parede. O recuo limitado precisa mudar a distância final.

**Espaço aéreo**
Para um alvo em Y 55, B03 alcança X 15. E03 começa em X 16. Nas colunas 16 e 17 as duas ações disputam o salto. Conferir a saída de cada uma.

**Canto e espelho**
Comparar nas duas faces. Estudo de corpo em pé X −9 a 9, Y 0–65. Agachado X −11 a 11, Y 0–42. No ar X −9 a 9, Y 0–51. Revalidar medidas com eventual arte autorizada.

**Composição máxima**
Planejar dois lutadores, um objeto por lado, HUD e sobreposição em 256 × 192. Até 8 sprites por linha e 64 na SAT. Sem estimativa de orçamento aprovada.

**Aceite futuro**
A suspensão de 04/11 permanece vigente. Após autorização específica, registrar SHA, sessão privada no Emulicious, entradas, vídeo e áudio. Medir pior VBlank e três janelas de luta NTSC com alvo de 60 e mínimo de 58 FPS em cada uma, sem arredondar.

## Referências

**[Mapas de Master of Darkness para SMS](https://www.smspower.org/Maps/MasterOfDarkness-SMS)**
Tâmisa, museu de cera e laboratório inspiram os três indícios de O último álibi. A finalização foi criada para este duelo.

**[Sega-16 · Master of Darkness](https://www.sega-16.com/2015/10/master-of-darkness/)**
O papel de investigador do psicólogo dá origem à mecânica de leitura e ao tema do caso.

**[Direção autoral anterior](dr_social_combat_design_proposal_v1.md)**
Consultar os seis contratos de combate. As instruções antigas de produção visual estão suspensas.

**[Acorde da proposta V2](dr_social_two_button_proposal_v2.json)**
A D2 propõe limitar o atalho anterior ao neutro para abrir o agarrão frontal.

**[Lista D1 preservada](command-list-dr-social-d1.md)**
P01, B01, P02, E01, E02 e S01 preservam nomes, tempos, custos e dano. A duração dos normais e a prioridade do acorde são propostas novas.

**[Padrão de repertório do elenco](padrao_moveset_especiais.md)**
Medidor, respostas, dois Supers e finalização condicional.

**[Identidade V4](decisions/dr_social_model_sheet_cps2_alpha_cel_v04_owner_approval.json)**
A única figura incorporada nesta ficha é a prancha V4 aprovada.

**[Congelamento dos sprites](dr_social_ingame_freeze_20261104.md)**
O estudo de design preserva toda a produção in-game congelada.
