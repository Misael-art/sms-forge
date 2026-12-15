# Chefes de campanha · primeira proposta de combate

[Elenco e pendências do GDD](11-gdd.md) · [Direção de atuação](12-roteiro.md) · [Cobertura do elenco](planos-de-luta-elenco.md)

Os quatro chefes ficam fora da seleção padrão. Cada encontro ensina uma leitura diferente. As ações abaixo são propostas de IA para o Versus de teste. Nenhum conceito visual, nome alternativo, desbloqueio ou fase adicional foi aprovado por esta ficha.

## Regras de leitura e resposta

- Começar com 100 PV para os dois lados. O chefe decide no fim da recuperação pela distância entre apoios. Não consultar o comando do jogador nem mudar a direção depois do sinal. Toda ameaça tem preparação visível mesmo com som desligado.
- Os três tempos são preparação, atividade e retorno em quadros de lógica, separados da pausa. Usar X para distância frontal e Y para altura acima do chão, em pixels, com extremos inclusivos. A faixa sinalizada deve coincidir com o alcance real. Um contato máximo por ação.
- Golpe comum congela por 4 f e causa 10 f de reação. A partir de 12 PV, usar 11 f de pausa e 20 f de reação. Recuo de 5 ou 8 px, respectivamente. Defesa correta custa zero PV e segura por 7 ou 10 f. Trás cobre médios e altos. Baixo e trás cobre médios e baixos. Proteger no ar contra ameaças médias ou altas.
- A IA pode trocar uma decisão de ataque por guarda de 12 f, seguida de 8 f de saída vulnerável. Alternar alta e baixa de forma determinística. Sem duas guardas seguidas. Nenhum dano de contato passivo. Congelar a seleção de ação durante queda, pausa e reação.

## B1 · Ninja Master — ler a altura

A [luta contra o Masked Ninja em Shinobi para SMS](https://retromaggedon.com/index.php/shinobi-sms-walkthrough/) alterna saltos protegidos, vento em alturas diferentes e corrida. O nome do hall é preservado. A proposta aproveita a alternância de alturas. O lutador de Shadow Dancer mantém identidade própria.

| Ação | Sinal | Tempos | Ameaça e dano | Resposta |
|---|---|---|---|---|
| N1 Pouso marcado | A sombra para no piso no f8 | 24 / 4 / 24 | Centro travado entre X 24 e 72, raio 10, Y 0–26. 12 PV, médio | Sair da sombra e punir a aterrissagem |
| N2 Vento alto | Manga sobe até a testa | 16 / 5 / 20 | X 14–72, Y 48–54. 9 PV, alto | Agachar e ganhar terreno |
| N3 Vento baixo | A manga aponta para o piso | 22 / 5 / 22 | X 14–72, Y 3–10. 9 PV, baixo | Saltar ou defender baixo |
| N4 Passagem | O apoio traseiro cede | 14 / 4 / 26 | X 4–34, Y 18–39. 13 PV, médio | Defender e responder na volta |

**Ciclo.** Começar com N2 e N3, separados pela recuperação inteira. Depois, a menos de 24 px usar N4, de 24 a 72 usar N1 e acima disso andar até 16 px, voltando à decisão. Alternar o primeiro vento do próximo ciclo. Nenhum clone nem acerto atrás da sombra.

**Prova.** Com Reiki, agachar contra N2, saltar N3 e usar P02 após N4. Testar a sombra com os pés 10 e 11 px além do centro. O vento não muda de altura em resposta ao salto.

## B2 · Count Dracula — conquistar o corredor

O [mapa de Master of Darkness](https://www.smspower.org/Maps/MasterOfDarkness-SMS) e a [divisão musical da batalha](https://www.smspower.org/Music/MasterOfDarkness-SMS-Playlist) inspiram a alternância de silêncio e pressão. Os sinais abaixo pertencem à nova arena. Não pressupõem transformação, bruma, cura ou invulnerabilidade.

| Ação | Sinal | Tempos | Ameaça e dano | Resposta |
|---|---|---|---|---|
| C1 Sino distante | Duas janelas se apagam | 26 / 5 / 25 | X 54–88, Y 0–52. 13 PV, médio | Entrar antes da segunda janela apagar |
| C2 Passo de cera | Reflexo rente ao piso | 19 / 4 / 24 | X 5–32, Y 0–12. 9 PV, baixo | Defender baixo e avançar |
| C3 Badalada | A sombra da arcada cresce | 21 / 5 / 30 | X 12–45, Y 40–79. 14 PV, alto | Ficar rente ao piso, esperar a volta |

**Ciclo.** Abrir em C1. Se a distância cair abaixo de 33 px usar C2, senão C3. Após essas duas ações fazer uma pausa desprotegida de 16 f. A mudança de frase musical ocorre no ciclo seguinte, sem reduzir o aviso. Um rival atrás do chefe não recebe dano até a próxima decisão.

**Prova.** Entrar com Alis pela faixa vazia de 33–53 px de C1. Comparar salto e avanço terrestre contra C3. Confirmar que o chefe permanece atingível durante os três avisos.

## B3 · Luter — distinguir ensaio de ataque

O [guia de Phantasy Star para Master System](https://www.pscave.com/ps1/walkthrough.shtml) descreve um adversário que se apresenta como sombra de Lassic antes do confronto no castelo. Manter “Luter” como rótulo do GDD até conciliar a edição e o nome. A sombra inspira uma finta sinalizada.

| Ação | Sinal | Tempos | Ameaça e dano | Resposta |
|---|---|---|---|---|
| L1 Ensaio | Marca vazada sob o apoio | 14 / 6 / 16 | Sem caixa ofensiva. Zero PV | Ocupar o centro |
| L2 Sentença | Marca cheia em frente | 20 / 4 / 26 | X 10–44, Y 15–45. 12 PV, médio | Defender e punir o retorno |
| L3 Decreto | A linha cheia se afasta | 25 / 6 / 29 | X 46–84, Y 0–14. 11 PV, baixo | Avançar para dentro da faixa ou saltar |

**Ciclo.** L1, pausa de 8 f, L2 se o jogador estiver até 44 px ou L3 se estiver além. No próximo ciclo inverter a ordem entre finta e golpe. Finta sempre vulnerável. O contorno vazado nunca produz colisão. Sem aceleração automática com pouca vida.

**Prova.** Usar a marca de gelo de Lucia a 44 px durante L1. Verificar que L1 não a consome. Repetir a 44, 45 e 46 px. A abertura de um pixel entre as duas faixas é intencional.

## B4 · Dark Force / Dark Falz — reconhecer o espaço seguro

**Identidade pendente em GD03.** O [desfecho de Phantasy Star I](https://www.pscave.com/ps1/walkthrough.shtml) documenta Darkfalz após Lassic. A nota antiga do GDD que excluía a presença no primeiro jogo precisa dessa ressalva. O projeto ainda pode escolher outra encarnação. Este ensaio descreve só áreas da arena. Não define corpo, escala, rosto, voz ou poderes definitivos.

| Ação | Sinal | Tempos | Ameaça e dano | Resposta |
|---|---|---|---|---|
| F1 Interior | Faixa estreita junto à origem | 23 / 5 / 24 | X 0–36, Y 0–50. 12 PV, médio | Recuar ou defender |
| F2 Exterior | Faixa distante | 27 / 5 / 27 | X 54–96, Y 0–50. 14 PV, médio | Ocupar o interior |
| F3 Travessia | Traço sob o intervalo | 29 / 4 / 31 | X 32–58, Y 0–10. 10 PV, baixo | Saltar ou proteger baixo |

**Ciclo.** Alternar F1 e F2. Aplicar F3 depois de duas alternâncias completas. Entre F2 e F3, deixar 12 f livres além do retorno. Não sobrepor áreas ativas. Recusar qualquer enquadramento em que o jogador fique sem saída na parede.

**Prova.** Caminhar com Hayato entre 37 e 53 px nos dois primeiros sinais. Bloquear o terceiro. Testar a posição espelhada e o canto antes de discutir forma ou ilustração.

## Critério para os quatro encontros

Reproduzir dois ciclos nos dois sentidos com ações anotadas. Testar borda interna, borda externa e um pixel além, sinal sem som, defesa antecipada, resposta atrasada, interrupção, KO e limpeza da arena. Aumentar o aviso se a saída depender de antecipar uma escolha invisível. A dificuldade pode mudar a ordem após revisão. Preservar a duração de cada sinal ensinado. Medir a composição em 256 × 192, pior VBlank, SAT, linhas e três janelas funcionais em sessão privada do Emulicious. Meta 60 FPS e piso 58 FPS em cada janela. Nenhuma dessas medições foi feita nesta proposta.
