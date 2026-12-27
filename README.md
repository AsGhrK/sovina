<p align="center"><img src="docs/img/banner.pt.svg" alt="sovina: custo por tarefa 15% menor no Sonnet 5.6, só com a linha no CLAUDE.md, Claude Code 2.1.358" width="900"></p>

<p align="center"><b>Português</b> · <a href="README.en.md">English</a></p>

**sovina** é uma skill para o Claude Code que gasta menos tokens sem cortar verificação. Vem com um painel local para você conferir o seu próprio consumo, e com o teste que produziu cada número desta página.

- [Resultado](#resultado) · [Como funciona](#como-funciona) · [Instalação](#instalação) · [Uso](#uso) · [Painel](#painel) · [Chat novo](#chat-novo-automático-opcional) · [O que você perde](#o-que-você-perde) · [Limites](#onde-o-ganho-é-menor) · [Como foi medido](#como-foi-medido) · [Perguntas](#perguntas-frequentes) · [Segurança](#segurança-e-privacidade)

## Resultado

Só a linha no `CLAUDE.md`, contra nada. Claude Code 2.1.358 (a versão mais nova em 27/12/2026), modo headless, esforço `high`, 8 tarefas de programação, 20 repetições (duas rodadas de 10, somadas):

| | Sonnet 5.6 | Haiku 5.5 |
|---|---|---|
| Custo médio por tarefa (US$), sem → com | 0,0867 → 0,0732 | 0,0068 → 0,0055 |
| **Mudança no custo** (intervalo de 95%) | **−15%** (−19 a −12) | **−20%** (−23 a −17) |
| Tokens de resposta | −30% | −25% |
| Pedidos ao modelo | −17% | −26% |
| Tokens relidos do cache | −20% | −30% |
| Linhas novas de código | −50% | −39% |
| Passaram nos testes ocultos, sem · com (de 160) | 160 · 160 | 160 · 160 |

**Quanto você vai poupar depende da tarefa.** No Sonnet, o ganho veio mais das 4 tarefas escritas depois do ajuste (−25%, de −30 a −20) do que das 4 usadas no ajuste (−7%, de −12 a −2). Tarefa a tarefa, foi de +6% (mais caro) a −43%. No Haiku foi o contrário: −23% nas do ajuste e −14% nas novas. Opus não foi medido nesta versão.

**Uma rodada só engana.** O mesmo teste, repetido no mesmo dia e na mesma versão, deu −12% e depois −18% no Sonnet, −22% e depois −17% no Haiku. Os números acima somam as duas. A maior diferença foi no Haiku, nas 4 tarefas novas: −21% numa rodada e −8% na outra. Não sabemos por quê, e o intervalo de 95% da soma não cobre bem essa variação entre rodadas.

![O que muda em cada tarefa](docs/img/metrics.pt.svg)

![Custo por tarefa](docs/img/tasks.pt.svg)

## Como funciona

![Como funciona](docs/img/how.pt.svg)

Uma tarefa de programação faz vários pedidos ao modelo, e cada um reenvia as instruções do sistema, as ferramentas e a conversa. Com a linha, o modelo junta leituras no mesmo pedido, escreve menos e constrói só o que foi pedido: menos pedidos, menos releitura, menos saída.

**1. Uma linha no `CLAUDE.md`**

```
Be concise and follow YAGNI: batch independent tool calls, and build only what was asked. Reply in the user's language.
```

É ela que produz os números acima. No primeiro uso, `/sovina` pergunta antes de gravar; se você escolher `full`, grava essa linha com o prefixo `sovina: full.`. A última frase mantém a resposta no seu idioma.

**2. Opcional: tirar o `Artifact`, no `.claude/settings.json` do projeto**

```json
{"permissions": {"deny": ["Artifact"]}}
```

Só serve se a sua sessão carrega a ferramenta `Artifact`, que ocupa cerca de 10 mil tokens por pedido no 2.1.358 (20 mil no 2.1.268). Nos nossos testes, um terminal headless comum não a carregava, nem no 2.1.268 nem no 2.1.358; ela apareceu em sessões iniciadas pelo app de desktop, e nem em todas, e em 1 de 2 sessões interativas de terminal (2.1.268) que conferimos. O `/sovina perfil` confere antes de mexer.

## Instalação

Precisa do Claude Code. O painel precisa de Python 3 (testado com 3.11, no Windows).

Baixe o repositório (botão **Code** > **Download ZIP**, ou `git clone`) e, dentro da pasta:

Windows (PowerShell):

```powershell
New-Item -ItemType Directory -Force "$HOME\.claude\skills"
Copy-Item -Recurse -Force skills\sovina "$HOME\.claude\skills\"
```

macOS e Linux:

```bash
mkdir -p ~/.claude/skills && cp -r skills/sovina ~/.claude/skills/
```

Para o Codex, copie para `~/.agents/skills/` (lá só valem a linha e a lista de atalhos).

Depois, rode `/sovina`, responda à pergunta do primeiro uso e abra uma sessão nova. O perfil (`/sovina perfil`) é opcional.

## Uso

No primeiro uso, a sovina pergunta se deve ficar **sempre ligada** e em qual nível. A resposta vira uma linha `sovina:` no `~/.claude/CLAUDE.md` (Codex: `~/.codex/AGENTS.md`), e ela não pergunta de novo. Só o nível `full` foi medido.

| Nível | O que muda |
|---|---|
| `lite` | faz como você pediu e aponta a opção menor em uma linha |
| `full` (padrão) | faz só o que foi pedido |
| `ultra` | além disso, propõe cortar o que não se justifica e espera sua resposta |

Num teste com um pedido exagerado (exportar em quatro formatos para quem só usa Excel), o `ultra` sempre parou e propôs cortar. `lite`, `full` e até a sovina em `off` fizeram os quatro e sugeriram o CSV: nesse caso, quase não há diferença entre eles. Como o `ultra` espera resposta, não o use em execução automática.

| Comando | O que faz |
|---|---|
| `/sovina` | aplica a economia na sessão atual |
| `/sovina lite`, `full` ou `ultra` | usa esse nível só nesta sessão, sem mudar arquivo |
| `/sovina nível` | pergunta de novo se fica sempre ligada e em qual nível |
| `/sovina perfil` | explica o que você perde, mostra o JSON e só aplica no projeto depois do seu sim |
| `/sovina perfil off` | desfaz o perfil no projeto |
| `/sovina painel` | gera o painel de consumo |
| `/sovina debt` | lista os atalhos marcados no código com `shortcut:`, com o limite de cada um e quando trocar |
| `stop sovina` | desliga |

Para desinstalar: apague a pasta `skills/sovina`, tire a linha `sovina:` do `CLAUDE.md` e a entrada `Artifact` do `settings.json` (ou rode `/sovina perfil off` antes).

## Painel

![Painel com dados de exemplo](docs/img/panel.pt.png)

<sub>Captura com dados inventados, gerados por `docs/demo_panel.py`.</sub>

Um arquivo HTML, gerado no seu computador a partir dos registros do Claude Code. Mostra custo estimado, pedidos, sessões, contexto no primeiro pedido, custo por dia e por tipo de token, gasto por modelo, ferramentas mais usadas, a estimativa do que o perfil teria poupado (só vale se o `Artifact` era carregado) e a comparação antes e depois de uma data.

Conta subagentes e consultas ao `advisor`. Nas rodadas em Sonnet 5, o custo calculado por ele bateu com o do próprio Claude Code.

```powershell
python "$HOME\.claude\skills\sovina\panel.py" --days 30
```

| Opção | Para que serve |
|---|---|
| `--days 30` | período; `0` é tudo |
| `--split 2026-12-24` | compara antes e depois da data |
| `--lang en` | painel em inglês |
| `--exclude TEXTO` | ignora pastas cujo caminho tenha o texto (pode repetir) |
| `--out arquivo.html` | onde gravar |

A comparação antes e depois é só observação: suas tarefas mudam de um período para outro.

## Chat novo automático (opcional)

Não faz parte da sovina. É o mod [claude-auto-handoff](https://github.com/alexknowshtml/claude-auto-handoff) (MIT), de outro autor. Quando o contexto passa de um limite, o Haiku escreve um resumo, o chat é limpo e continua sozinho. Precisa de um Claude Code com suporte a mods: funcionou no app de desktop (2.1.358); o terminal 2.1.268 não tem.

Um teste no app, com Sonnet 5.6, lendo seis arquivos grandes em ordem, limite de 140 mil:

| | sem a troca | com a troca |
|---|---|---|
| Trocas de chat | 0 | 2 |
| Pedidos ao modelo | 9 | 15 |
| Tokens gravados no cache | 206 mil | 327 mil |
| Tokens relidos do cache | 1,25 milhão | 1,17 milhão |
| Tokens de resposta | 1,8 mil | 3,6 mil |
| Os seis códigos e a palavra combinada | certos | certos |

**Nesta tarefa curta a troca custou cerca de 40% a mais**, sem contar os resumos do Haiku: cada chat novo grava o contexto base de novo e relê arquivos. É uma execução de cada, em pastas diferentes. A economia em conversas longas **não foi medida**.

Antes de usar:

- Ele também substitui a compactação automática. Um chat já acima do limite é limpo na próxima mensagem; a conversa antiga continua no disco.
- Por padrão ele abre um servidor de páginas (`tailscale:3846`). Deixe o campo `viewer` vazio para desligar.
- O limite vem de `AUTO_HANDOFF_TOKENS`. Depois de duas trocas seguidas sem mensagem sua, ele pausa.

A instalação está no README do mod.

## O que você perde

A linha no `CLAUDE.md` não tira função nenhuma. O perfil tira uma só, e só no projeto em que você aplicar:

| Situação | Publicar artifacts | Sincronizar design |
|---|---|---|
| Sem o perfil | funciona | funciona |
| Com o perfil | **não funciona** | funciona |

- **Se você publica artifacts neste projeto, não aplique o perfil.** A linha continua valendo.
- **Para voltar atrás:** `/sovina perfil off` e uma sessão nova.
- **Não dá para ter os dois** (testado no 2.1.268): a economia vem justamente de a definição da ferramenta não ir no pedido. Testamos adiar o carregamento (`ENABLE_TOOL_SEARCH`) e o pedido não encolheu.

## Onde o ganho é menor

- **Depende da tarefa.** No Sonnet 5.6, um grupo de tarefas deu −25% e o outro −7%.
- **Sessões longas** e projetos com muitos plugins e servidores MCP não foram medidos.
- **Assinatura (Pro, Max).** Os valores são preço de API. Não sabemos quanto isso muda no seu limite de uso.
- **Não medido:** custo no terminal interativo, a linha no app de desktop, Opus no 2.1.358, Codex, Fable.
- **A skill em si não foi medida.** O que se mediu foi a linha no `CLAUDE.md`, sozinha ou junto com o `settings.json`. Versões longas da skill, em testes anteriores, custaram o mesmo ou mais.

## Como foi medido

![Todas as medições](docs/img/results.pt.svg)

- **Ambiente:** modo headless, sem MCP, sem plugins nem instruções pessoais do usuário; cache aquecido antes de medir. Nas rodadas do 2.1.358 as variáveis de ambiente do app de desktop foram removidas, para valer como um terminal comum. São duas rodadas: uma com o executável que vem no app, outra com o do terminal depois de atualizado.
- **Projeto:** loja fictícia em Python, 45 módulos, gerada pelo próprio script.
- **Tarefas:** quatro usadas enquanto a skill era ajustada e quatro escritas depois, para conferir. Os pedidos foram em português.
- **Correção:** cada tarefa tem um teste oculto que o modelo não vê.
- **Comparação:** pareada por repetição, na mesma janela de tempo, com intervalo de 95% (t de Student).
- **Custo:** tokens dos registros, a preço de tabela da API, incluindo subagentes.

| Modelo | Tarefas | Variante | Custo contra não usar nada | Corretas |
|---|---|---|---|---|
| Sonnet 5.6 | 8 (20 repetições) | **só a linha** | **−15%** (±1,8) | 160/160 |
| Sonnet 5.6 | 4 de desenvolvimento | só a linha | −7% (±2,5) | 80/80 |
| Sonnet 5.6 | 4 novas | só a linha | −25% (±2,5) | 80/80 |
| Haiku 5.5 | 8 (20 repetições) | **só a linha** | **−20%** (±1,4) | 160/160 |

`±` é o erro padrão.

### Com o `Artifact` carregado

Daqui até o fim desta seção, tudo foi medido no 2.1.268 iniciado de dentro do app de desktop. Essas rodadas herdaram variáveis do app, que fazem o `Artifact` carregar. Os cortes maiores só valem para sessões assim. Nas 8 tarefas o perfil negou `Artifact` e `DesignSync`; negar só o `Artifact` dá o mesmo tamanho de pedido.

| Modelo | Tarefas | Variante | Custo contra não usar nada | Corretas |
|---|---|---|---|---|
| Sonnet 5.6 | 8 (4 repetições) | linha e perfil | −21% (±2,5) | 32/32 |
| Sonnet 5.6 | 4 de desenvolvimento | linha e perfil | −18% (±4,4) | 16/16 |
| Sonnet 5.6 | 4 novas | linha e perfil | −24% (±2,2) | 16/16 |
| Sonnet 5 | 4 de desenvolvimento (6 repetições) | só a linha | −10% (±3,6), fraco | 24/24 |
| Sonnet 5 | 4 de desenvolvimento | só o perfil | −8% (±3,3), não comprovado | 24/24 |
| Sonnet 5 | 4 de desenvolvimento | linha e perfil | −24% (±2,4) | 24/24 |
| Sonnet 5 | 4 novas | linha e perfil | −29% (±2,8) | 24/24 |

No último caso, uma rodada sem a sovina abriu um subagente; sem ela, o ganho é de 25%.

### Por modelo e esforço

![Mudança no custo por modelo e esforço](docs/img/models.pt.svg)

As mesmas 8 tarefas, 4 repetições, linha e perfil contra nada. Com o `Artifact` carregado. `high` é o esforço que o Claude Code 2.1.268 usou por padrão aqui; `medium` e `low` foram pedidos com `--effort`.

**Como ler a tabela:**

- **US$ por tarefa, sem → com:** custo médio de uma tarefa sem a sovina e com ela.
- **Custo com a sovina:** a diferença entre os dois, com o intervalo de 95%.
- **Corretas, sem · com:** quantas das 32 rodadas passaram no teste oculto, sem a sovina e com ela. `32 · 32` quer dizer que as duas acertaram tudo.

Tantos `32 · 32` mostram que estas 8 tarefas são fáceis: elas medem custo, mas quase não servem para comparar qualidade. Para isso há as [tarefas difíceis](#tarefas-difíceis).

| Modelo | Esforço | US$ por tarefa, sem → com | Custo com a sovina (IC de 95%) | Corretas, sem · com |
|---|---|---|---|---|
| Haiku 5.5 | high | 0,0076 → 0,0056 | **−26%** (−32 a −21) | 32 · 32 |
| Haiku 5.5 | medium | 0,0065 → 0,0050 | **−22%** (−34 a −11) | 31 · 32 |
| Haiku 5.5 | low | 0,0056 → 0,0047 | **−16%** (−21 a −12) | 31 · 32 |
| Sonnet 5.6 | high | 0,112 → 0,089 | **−21%** (−29 a −13) | 32 · 32 |
| Sonnet 5.6 | medium | 0,101 → 0,083 | **−18%** (−22 a −14) | 32 · 32 |
| Sonnet 5.6 | low | 0,102 → 0,083 | **−19%** (−28 a −10) | 32 · 32 |
| Opus 5.6 | high | 0,169 → 0,144 | **−15%** (−23 a −7) | 32 · 32 |
| Opus 5.6 | medium | 0,172 → 0,128 | **−25%** (−30 a −20) | 32 · 32 |
| Opus 5.6 | low | 0,167 → 0,129 | **−22%** (−37 a −8) | 32 · 32 |

**Qual esforço usar** com a sovina, contra o `high`, pelo que foi medido em tarefas curtas:

| Modelo | Sugestão | Custo contra `high` (IC de 95%) |
|---|---|---|
| Sonnet 5.6 | `medium` | −6% (−13 a 0): ganho pequeno, perto do ruído |
| Opus 5.6 | `medium` | −11% (−20 a −2) |
| Haiku 5.5 | `low` | −17% (−23 a −10), numa tarefa que custa menos de um centavo |

- **Para tarefa longa ou difícil, fique no `high`:** nada disso foi medido nelas, e em esforço baixo o modelo confere menos o próprio trabalho.
- **Os níveis de Haiku e Opus rodaram em horários diferentes**; os do Sonnet, ao mesmo tempo.
- **Uma primeira rodada do Sonnet foi descartada.** Os nomes longos das pastas do teste faziam o modelo gravar fora do projeto, o que inflava o custo e criava falhas. As pastas passaram a ter nome curto, o Sonnet foi medido de novo nos três níveis e nenhuma chamada saiu do projeto. Haiku e Opus não tinham esse problema nessas rodadas. Na segunda rodada do 2.1.358, 9 chamadas citaram um caminho fora do projeto: a própria pasta escrita no formato do Git Bash, ou um script de conferência na pasta temporária.
- **Fable 5.2 não foi medido:** no plano usado ele exige créditos de uso.

### Tarefas difíceis

Para ver se a sovina piora a qualidade, escrevemos 4 tarefas mais exigentes, com regras cruzadas e casos de borda: formato de preço ambíguo, regras de cupom com validade, reserva de estoque com expiração e frete por peso. Cada teste oculto foi conferido antes: falha no projeto intacto e passa com uma solução correta.

| Modelo | US$ por tarefa, sem → com | Custo com a sovina (IC de 95%) | Corretas, sem · com (de 16) |
|---|---|---|---|
| Haiku 5.5 | 0,0102 → 0,0083 | **−18%** (−27 a −9) | 16 · 16 |
| Sonnet 5.6 | 0,146 → 0,116 | **−21%** (−23 a −18) | 16 · 16 |

Medidas com o `Artifact` carregado. **Todas passaram, com e sem.** A sovina não piorou nada nestas tarefas, mas também não sabemos o que acontece numa tarefa em que o modelo costuma errar: nenhuma delas foi difícil a esse ponto. Opus não foi medido aqui.

Para repetir (usa a sua conta do Claude Code e gasta uso):

```bash
cd bench
python bench.py run dev dev.json 10 none line=line.md
python bench.py run holdout new.json 10 none line=line.md
```

`SOVINA_BENCH_MODEL` escolhe o modelo, `SOVINA_BENCH_EFFORT` o esforço e `SOVINA_BENCH_CLI` outra instalação do Claude Code. O script remove as variáveis `CLAUDE*` do ambiente, por isso não repete as rodadas com o `Artifact` carregado. Os resultados brutos estão em [bench/results.csv](bench/results.csv), e `python docs/charts.py` refaz os gráficos a partir deles.

## Perguntas frequentes

**A qualidade cai?** Das 1424 rodadas do arquivo de resultados, 1422 passaram; as 2 que falharam eram do Haiku sem a sovina, por erro no código. São tarefas pequenas, então isso não garante o mesmo em um projeto grande.

**Por que não pedir só para o modelo falar menos?** Porque a resposta é uma parte pequena do custo. A linha também pede leituras em lote e só o que foi pedido, e é isso que reduz o número de pedidos.

**Por que o perfil tira só o `Artifact`?** É a definição que pesa. Tirar o `DesignSync` e outras quase não mudou o tamanho do pedido.

**Funciona com Opus?** Só foi medido com o `Artifact` carregado (de −15% a −25%). A linha sozinha não foi medida em Opus.

**Ela manda algum dado para fora?** Não. Nem a skill nem o painel acessam a rede.

## Segurança e privacidade

Só texto e scripts da biblioteca padrão do Python: sem hooks, sem MCP, sem telemetria, sem instalador. O painel usa apenas datas, modelos, números de uso e nomes de ferramentas; não copia texto de conversa, caminho de arquivo nem nome de projeto. Detalhes em [SECURITY.md](SECURITY.md) e [PRIVACY.md](PRIVACY.md) (LGPD).

## O que tem no repositório

```
skills/sovina/   a skill: SKILL.md, profile.md, debt.md, panel.py
bench/           teste e resultados brutos
docs/            imagens e os scripts que as geram
tests/           teste do painel (python tests/test_panel.py)
```

## Licença e créditos

MIT. A sovina aproveita ideias e trechos de outros projetos abertos, listados em [NOTICE.md](skills/sovina/NOTICE.md). Mudanças em [CHANGELOG.md](CHANGELOG.md).
