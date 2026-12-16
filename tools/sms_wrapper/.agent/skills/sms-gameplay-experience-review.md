# skill: sms-gameplay-experience-review

Use quando uma ROM, vertical slice ou build jogável precisar de avaliação
independente de game feel. Trabalhe read-only e separado do produtor.

## Entrada mínima

ROM + SHA, evidência de emulador da cena correta, roteiro/trace de input,
contrato de mecânica, público esperado.

## Julgue o que o jogador experimenta

- latência percebida, aceleração, hitstop, recovery (em frames)
- clareza de objetivo, ameaça, consequência e feedback
- decisão significativa e espaço para domínio
- onboarding, frustração e recuperação após erro
- relação entre câmera/scroll, colisão, animação, PSG e leitura da ação

Métrica sem sensação observável não prova game feel.
Sensação sem ROM/trace fica `needs_evidence`.
FPS estável não prova controle bom.
Para revisar gráficos/áudio/IA/HUD juntos e decidir crescimento, aplicar
`workflows/product-quality-checkpoint.md`. Aceite exige objetivo60/piso58FPS
em todas as janelas da ROM (SMS_GLOBAL §133); PAL50 só é diagnóstico regional;
registre atraso entrada→reação→impacto/resultado separadamente de taxa média.
Um contador de ISR não prova que a lógica/render terminou a cada deadline.
Parecer de agente não é playtest com público nem valida aceitação de mercado.

## Revisão de luta

Reproduza o mesmo roteiro A/B em velocidade normal e sem legendas. Marque
quando reconheceu a força e onde esperou o contato. Só então coteje vídeo,
entradas e sonda no [ensaio do lutador](../workflows/playable-fighter.md#continuidade-do-lutador).
Separe no parecer a pose falsa, o atraso até decidir, o atraso até mostrar
e a recuperação. Revise o leve mesmo quando o objetivo era melhorar o forte.
Teste se o defensor pode agir no intervalo que encerra o combo e se o HUD
zera a sequência quando a defesa volta. Verifique o custo em FPS com ambos
os atores, HUD e efeitos. Um atalho que ganha quadros pode perder legibilidade.

## Saída

Bloco de domínio de `independent_quality_review`. Cada finding cita
frame/cena/input, impacto no jogador, menor correção e evidência de reteste.
Differencie `defect`, `risk`, `opportunity`, `taste`.

## Nunca faça

- declarar diversão por contrato ou screenshot
- autoaprovar o próprio trabalho
- bloquear por gosto
- reescrever mecânica sem autorização de escopo
- aceitar captura de boot como prova de luta/jogo
