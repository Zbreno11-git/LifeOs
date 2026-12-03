# O painel do Viking no PC — briefing

> Fechado com o dono em 2026-12-03, em duas rodadas de perguntas (skill `briefing-de-design`). A decisão
> é a **D77** (`docs/decisoes.md`); a marca, em `marca.md`; os tokens, em `tokens.css`; as etapas, nas
> sessões P1–P6 de `sessoes.md`.

## Os seis campos

1. **O que é e para quem.** O painel pessoal do Viking, para o dono, numa janela do PC (o Chrome como
   app). Web local: um servidor Python no WSL que escuta **só em 127.0.0.1**. O mesmo front serve o
   iPhone depois (Sessão 17).
2. **O único trabalho.** Mostrar num olhar o dia (agenda, lembretes, tarefas), a casa e o estado da voz,
   e "me ajudar e não complicar" (o dono).
3. **Adjetivos.** Minimalista, moderno, acessível, prático.
4. **Anti-adjetivos** (cortados pelo dono): telemetria decorativa (números e gráficos que não dizem
   nada); texto pequeno e apagado; fantasia de Jarvis (o painel fala português simples); brilho neon em
   tudo (o brilho fica só na esfera).
5. **Referências e o que pegar.** As 10 imagens do dono ficam **fora do repo** (`~/viking-painel/referencias/`
   no PC; o repo é público e as imagens são de terceiros). Pegar: a **esfera** viva no centro; as
   **molduras de HUD** (cantos em colchete, linha fina, rótulo em maiúsculas espaçadas); a **fonte larga**
   "tecno", só nos números e títulos. Não pegar: o azul. O Viking é **verde-escuro**, de natureza, e o dono
   escolheu a paleta **Líquen** entre três (2026-12-03).
6. **Estrutura: a "esfera calma".** A esfera grande ocupa a tela; embaixo, uma faixa de 4 resumos de uma
   linha: o próximo evento · lembretes e tarefas · a casa · o aparelho (e, a partir da P4, o que espera
   aprovação). O detalhe abre ao clicar.

## A esfera e a voz

- Muda de cor **e** de movimento por estado: pronto, ouvindo, pensando, falando, erro, desligado. Embaixo
  dela, a palavra do estado (nunca só a cor).
- Enquanto o Viking fala, ela se mexe com o **volume** do áudio que a ponte toca (o envelope, nunca o
  texto). **A tela não mostra o texto falado** (o dono).
- Com `prefers-reduced-motion`, ela fica parada, e a cor e a palavra continuam.

## O que ele faz (e quando)

| O que | Quando |
|---|---|
| Ver a agenda, os lembretes, as tarefas (= os lembretes **sem prazo**; nada novo no banco), a casa e o aparelho | V1, **só leitura** (P1 com dados de demonstração, P2 com os de verdade) |
| A esfera ligada à voz do estúdio | P3, depois do C5 da W1 |
| Concluir lembrete, os switches ON/OFF da casa, **aprovar pela tela** (D52) | P4 |
| "Os e-mails de hoje que importam", em tópicos curtos, filtrados pelo Viking; saldo e fatura, escondidos até o clique | P5 |
| O controle do PC (Windows-MCP, reativado pelo dono em 2026-12-03) | P6 |

## Suposições do agente (ditas ao dono, que pode derrubar)

- Tema escuro só.
- Clima e chat por texto ficam fora: não foram escolhidos.
- O painel nunca alcança o modelo: ele lê os dados, e a partir da P4 age com o clique do dono, numa lista
  fechada de ações.
