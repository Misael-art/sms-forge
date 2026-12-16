# Dr. Ferdinand Social · Master of Darkness · D1

O Dr. Ferdinand Social observa até o rival errar a distância. O toque de bengala estabelece a fronteira. O perigo está no espaço que parece livre logo além dela.

D1 reúne o repertório aprovado em outubro. Comandos da proposta V2, tempos, consequências e custo exato aguardam decisão. Sprites congelados desde 04/11. Estudo exclusivo de design.

[Word local](ficha_tecnica_dr_social_d1.docx) · [PDF local](../out/qa/planos_elenco_20261214/ficha_tecnica_dr_social_d1.pdf) · [GDD](11-gdd.md) · [Identidade](../data/source_art/concept_art/dr_social/dr_social_model_sheet_cps2_alpha_cel_v4.png)

## Duelo

Model sheet CPS2 V4 preservado. Cabelo grisalho, óculos de latão, casaco azul e gesto contido. Humano, psicólogo e investigador. Violeta reservado ao rastro breve do bumerangue.

Aguardar o fim de uma extensão e responder com alcance ou arriscar uma barra inteira para ler o próximo contato. Quem permanece parado leva Social a gastar o Laudo no vazio.

O olhar se detém antes de o corpo girar. Um toque no chão mede a sala. Após a vitória, Social verifica as horas. Nenhuma produção visual está autorizada por este texto.

O Laudo precisa que o rival ofereça um contato elegível. Quando a leitura acerta, o som do relógio volta sobre o pivô. Sem contato, o silêncio denuncia o erro.

Dois timbres de madeira separam o chão da defesa. Um apito curto acompanha a volta do bumerangue. O relógio silencia quando a leitura falha.

## Comandos e tempos

Virada para cada lado. P em pé, B agachado, A no ar. Os três tempos em quadros de lógica indicam preparação, atividade e retorno. PV é dano, MP é custo.

| ID | Ação | Direita | Esquerda | PV | MP | Tempos | Área ou evento |
|---|---|---|---|---|---|---|---|
| P01 | Jab de luva | 1 | 1 | 4 | 0 | 3 / 2 / 8 | X 4–17 Y 27–40 |
| B01 | Bota de contenção | ↓ + 1 | ↓ + 1 | 5 | 0 | 4 / 3 / 11 | X 6–21 Y 2–12 |
| P02 | Toque de bengala | 2 | 2 | 8 | 0 | 7 / 3 / 14 | X 8–32 Y 20–39 |
| E01 | Estocada de rapieira | ↓↘→ + 1 | ↓↙← + 1 | 14 | 0 | 11 / 3 / 24 | X 14–45 Y 25–38 |
| E02 | Bumerangue de aço | ↓↘→ + 2 | ↓↙← + 2 | 10 | 0 | 15 / 1 / 21 | X 12–92 Y 24–44 |
| S01 | Laudo Final | 1+2 | 1+2 | 26 | 8 | 4 / 6 / 32 | X 1–22 Y 19–57 |

## Controles

**Leitura**
1 chama o jab, 2 a bengala. Uma pressão por ação. Com 8 MP, 1+2 simultâneos têm prioridade. Sem barra, o acorde dá jab. Um botão antes do outro mantém a primeira ação. Não há agarrão nesse acorde.

**Direções**
Frente aponta para o rival. Fixar a face durante a ação e limpar o histórico ao virar. Até 16 f entre etapas de um gesto. Andar com o direcional, baixo agacha e cima salta. Soltar na compressão de 3 f para salto curto.

**Ordem**
Laudo com barra, quarto de círculo completo e normal. A diagonal parada com 1 dá a bota. Testar a ordem da proposta V2 em separado do leitor geral.

**Tempo e espaço**
f mede lógica desde a aceitação, fora das pausas. A barra de ritmo mostra preparação, atividade e retorno no vazio. X avança a partir do apoio. Y sobe da sola, em pixels. Bordas inclusivas. Emissão usa relógio próprio.

**Defesa**
Trás protege em pé e no ar. Baixo e trás cobre médios e baixos. Guarda precisa nos 2 f iniciais evita dano residual. Quatro normais fortes bloqueados na mesma pressão abrem 20 f.

**Energia**
100 PV e 0 a 8 MP por lutador. Debitar custo na entrada salvo reserva explícita. Contato ofensivo válido dá 1 MP ao autor, inclusive na guarda. Sofrer dano direto concede 1 MP. Sem ganho em finta, captura de leitura ou atordoamento.

**Resolução**
Um contato por ação. Primeiro quadro livre ou bloqueio encerra o combo. Do quinto contato físico comum em diante, limitar reação a 8 f. O oitavo derruba. A queda comum admite retomada ao pousar.

**Condição**
O Laudo é a única técnica de Super prevista. Tentativa, acerto e erro pertencem ao mesmo comando. Este estudo mantém os seis IDs, a decisão de outubro e o congelamento de novembro.

## Atuação e respostas

**P01 · Jab de luva**
Apoiar sola → Projetar luva → Repor mão. Médio. A manga cede antes da luva e volta sem deslocar o apoio. O olhar permanece na distância curta. No acerto limpo, testar P02 com nova pressão na pausa. Na guarda, encerrar. social_light_jab. Recuo 3 px, pausa 4 f, reação 10 f. Alta ou baixa, zero dano e 5 f. Sem reação no vazio. Exposição 8 f. Conferir alcance curto e que 2 no quadro seguinte não vira Laudo.

**B01 · Bota de contenção**
Dobrar apoio → Bota rente → Repor sola. Baixo. O casaco afasta-se da perna dobrada. A ponta da bota aparece primeiro abaixo da bainha. Um toque grave identifica a linha baixa. Retomar o chão antes de agir. Sem lançamento. social_low_boot_check. Pausa 4 f, reação 10 f e recuo 4 px. Sem queda. Baixa, zero dano e 6 f. Saltos vencem. Punir o retorno. Comparar diagonal baixa parada com quarto de círculo completo.

**P02 · Toque de bengala**
Recuar ombro → Toque curto → Recompor. Médio. O brilho dos óculos permanece estável. O movimento curto da bengala distingue o toque do gesto prolongado do Laudo. Se veio do jab, encerrar aqui. Isolado e confirmado, testar a ligação com E01. basic_cane_tap. Pausa 8 f, reação 16 f e recuo 6 px. Alta ou baixa, zero dano e 8 f. Sem confirmação. Retorno inteiro no erro. Sem rastrear o alvo. Provar o limite de 32 px e o segundo contato apenas em acerto limpo.

**E01 · Estocada de rapieira**
Fixar eixo → Linha frontal → Fechar base. Punição média. O casaco desenha uma linha longa e o apoio dianteiro limita o alcance. A pausa no fim denuncia o erro. Um som breve marca o limite. A linha de efeito termina no contorno da ação. rapier_lunge. Pausa 11 f, reação 20 f e recuo 9 px. Alta ou baixa, 1 PV e 10 f. O oponente que ficou fora ganha tempo para responder. Separar a zona entre 33 e 45 px do espaço coberto por P02.

**E02 · Bumerangue de aço**
Preparar arco → Emitir objeto → Retomar postura. Arco frontal. A silhueta de aço precede o rastro violeta. A mão de recepção volta a aparecer antes do retorno do arco. Usar um som curto na volta. Sem nova colisão após a ida. Interromper o round remove a instância. boomerang_throw. Ida 4 px por f por 20 f. Auge no décimo. Pausa 8 f, reação 16 f. Recuo 6 px. Alta ou baixa, 1 PV e 9 f. Ao acertar ou bloquear, iniciar volta inerte. Retornar em 20 f no vazio, sem colisão. Até a recepção, sem novo objeto. Interrupção antes da saída cancela. Recusar duplicação. Testar recuperação corporal antes da chegada e fim de round.

**S01 · Laudo Final**
LC observar → Capturar contato → LCW sem alvo. Contra-leitura. O pêndulo cessa quando a base trava. A captura exige contato local. No erro, o peso desce e a manga denuncia o flanco. LC é a tentativa, LCH o sucesso e LCW a falha. Um acerto na captura. No erro, nenhum clarão. social_read_super. Físico frontal alto ou médio entre f5 e f10. LCH proposto com uma reação de queda e um dano. Aguardar, fingir ataque, usar baixo, agarrão ou projétil. Hipótese de sucesso sem nova defesa após captura. Debitar ao aceitar. Sem reembolso. No vazio, LCW de 32 f. Interrupção dá lugar à reação normal. Testar f4, f5, f10 e f11. Sem puxar alvo distante. Dar prioridade ao baixo simultâneo.

## Referência de 100 imagens após captura

**14 f · Relógio**
Captura local. O pêndulo para no mesmo quadro da confirmação, sem buscar um rival distante.

**18 f · Leitura**
A linha do olhar coincide com o contato. Surge o reflexo do Tâmisa no vidro dos óculos.

**16 f · Desvio**
O perfil do casaco ocupa o primeiro plano. O sinal de madeira substitui o tique.

**18 f · Pivô**
O quadro volta ao eixo da arena. O rival continua no lado confirmado.

**14 f · Conclusão**
O gesto final descreve uma linha clara e resolve o único impacto de LCH.

**20 f · Retorno**
Os dois recuperam escala normal. O relógio recomeça. A queda decide o estado seguinte, sem vitória automática.

## Ensaios

**Primeiro ensaio**
Ensaiar em papel P02 e E01 com alvo a 32, 33, 45 e 46 px. Verificar quando compensa esperar. Na retomada autorizada, medir o f livre do oponente no canto e o elo em guarda.

**Resposta ao plano**
Alis pode atrasar a estocada, usar um baixo ou lançar Fire. Os três vencem uma leitura prematura. Um toque físico frontal no tempo errado expõe o atacante.

**Ligações**
P01 limpo admite P02 com nova borda na pausa. P02 isolado admite E01 no primeiro instante de retorno após acerto. Encerrar cada rota no segundo contato e testar se a distância permite. Defesa e erro encerram.

**Leitura**
Evitar uma pose ambígua entre o toque curto e o Laudo. O primeiro entrega a intenção cedo. No segundo, a base trava e o olhar segue o adversário por uma janela curta.

**Colisão**
Propor corpo X −9 a 9 e Y 0 a 65 em pé. Agachado, X −11 a 11 e Y 0 a 42. No ar, X −9 a 9 e Y 0 a 51. Rever as bordas pela arte e medir o par em sobreposição. Em projéteis, um objeto por autor, encerrar no fim do round.

**Prova futura**
Medir reação após defesa, contato e erro nos dois lados e no canto. Gravar SHA, comandos, vídeo e áudio isolado no Emulicious. Medir pior VBlank e três janelas NTSC, alvo 60 e piso 58 FPS em cada uma. Até 8 sprites por linha e 64 na SAT.

## Referências de origem

**[Mapa de Master of Darkness para SMS](https://www.smspower.org/Maps/MasterOfDarkness-SMS)**
O Tâmisa e a casa de cera dão os motivos de investigação. A leitura de combate é criação de Master of Fighters.

**[Ficha de combate de outubro](dr_social_combat_design_proposal_v1.md)**
Manter três normais, dois especiais e a contra-leitura de bengala dentro do Laudo. Os desenhos antigos seguem congelados.

**[Tabela de comandos V2](dr_social_two_button_proposal_v2.json)**
Mapeamento candidato de dois botões. Respeita a prioridade do acorde. Conciliar com o leitor compartilhado antes de qualquer implementação.

**[Congelamento de novembro](dr_social_ingame_freeze_20261104.md)**
Usar só a prancha V4 para identidade. Nenhuma retomada da produção de sprites.
