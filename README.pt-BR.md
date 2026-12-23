<p align="center"><img src="assets/banner.svg" alt="academic-review: um revisor que confere tudo, cada referência, cada número, o estatuto de cada afirmação e a controvérsia que o texto deixou de fora" width="100%"></p>

<p align="center">
<a href="README.md">English</a> · <strong>Português</strong> · <a href="README.es.md">Español</a> · <a href="README.fr.md">Français</a> · <a href="README.de.md">Deutsch</a>
</p>

<p align="center">
<a href="https://github.com/Felipsgami/Academic-Review/actions/workflows/tests.yml"><img src="https://github.com/Felipsgami/Academic-Review/actions/workflows/tests.yml/badge.svg" alt="testes"></a>
<img src="https://img.shields.io/badge/refer%C3%AAncias-4%20n%C3%ADveis%20conferidos-C42021" alt="referências conferidas em 4 níveis">
<img src="https://img.shields.io/badge/veredictos-11%2C%20cada%20um%20com%20evid%C3%AAncia-A8842F" alt="11 veredictos">
<img src="https://img.shields.io/badge/port%C3%A3o-28%20verifica%C3%A7%C3%B5es-2E5A55" alt="28 verificações no portão">
<img src="https://img.shields.io/badge/testes-30-2E5A55" alt="30 testes">
<img src="https://img.shields.io/badge/acesso-s%C3%B3%20legal-2E5A55" alt="só acesso legal">
<img src="https://img.shields.io/badge/licen%C3%A7a-MIT-blue" alt="MIT">
<img src="https://img.shields.io/badge/python-3.9%2B%2C%20s%C3%B3%20biblioteca%20padr%C3%A3o-blue" alt="python 3.9+, só biblioteca padrão">
</p>

Uma skill para agentes de IA que revisa um texto pronto como faria um parecerista que confere tudo: artigo, paper, capítulo de tese, relatório, ensaio ou pesquisa escrita por outra IA. Ela confere cada referência (existe? os metadados batem? foi retratada? diz o que a frase afirma?), confirma fatos e números nas fontes, acha afirmações cujo estatuto foi promovido (analogia virando definição, disputa virando consenso, esquema atribuído à pessoa errada), mapeia as controvérsias que o texto esconde, examina o raciocínio e a estatística e aponta sinais de escrita de IA sem contá-los contra o texto. Entrega um relatório com notas em que cada achado aponta para a sua evidência e, se você pedir, uma versão corrigida com cada mudança registrada.

Roda em qualquer agente que leia o formato aberto [Agent Skills](https://agentskills.io/) (Claude Code, Codex, Cursor, Gemini CLI e outros) e, colando o [`PROMPT.md`](PROMPT.md), em qualquer chat com busca na web.

## Em resumo

| | |
|---|---|
| **Confere referências** | existência (Crossref, doi.org), metadados, retratações e correções (Crossref, OpenAlex, MEDLINE) e se cada fonte diz aquilo para que foi citada |
| **Confere afirmações** | cada frase verificável vira uma linha do registro, com um de 11 veredictos e a evidência dele |
| **Encontra** | erros de estatuto, controvérsias escondidas, conclusões que vão além dos dados, leituras estatísticas erradas, referências inventadas ou duplicadas |
| **Dá notas** | exatidão, estatuto, bibliografia e verificabilidade, calculadas a partir dos registros, nunca digitadas pelo revisor |
| **Separa** | erro de discordância, e sinal de escrita de IA de defeito: escrito por IA não é defeito; falso é |
| **Corrige, se pedido** | remenda o texto do autor, nunca o regenera; nenhum fato entra sem fonte; uma guarda de fatos confere cada versão |
| **Recusa** | fontes inventadas, bibliotecas-sombra, julgar autoria, remover marcas d'água ou marcas de proveniência |

## Sumário

[Por quê](#por-quê) · [O que ela confere](#o-que-ela-confere) · [Um exemplo completo](#um-exemplo-completo) · [O fluxo](#o-fluxo) · [Notas](#notas) · [Versão corrigida](#a-versão-corrigida) · [Três skills irmãs](#três-skills-irmãs) · [Instalar](#instalar) · [Usar](#usar) · [Arquivos](#arquivos) · [Limites](#limites)

## Por quê

Um texto pode estar bem escrito, bem citado e mesmo assim errado. A fonte existe, mas diz outra coisa; o número perdeu a unidade, o ano ou a população; a "lei" nunca teve esse nome; a disputa foi apresentada como resolvida; o estudo retratado continua sustentando o argumento. Nada disso aparece numa primeira leitura, e quase tudo sobrevive a uma checagem que só pergunta se as referências existem.

A IA deixou esses erros mais baratos de produzir e mais difíceis de ver: uma lista de referências gerada tem a mesma cara de uma real, e uma prosa fluente esconde a ressalva que sumiu. A resposta não é um detector que adivinha quem escreveu. É um revisor que confere o que o texto diz, anota o que achou e com que evidência, e se recusa a entregar o relatório enquanto algum achado estiver sem ela.

## O que ela confere

<p align="center"><img src="assets/references.svg" alt="Quatro níveis de checagem de referência: existe, metadados, retratada ou corrigida (mecânicos) e diz o que a frase diz (o revisor lê)" width="100%"></p>

**Referências.** `review.py refs` consulta cada entrada no Crossref e no OpenAlex e concilia as citações do corpo com a lista: citações sem entrada, entradas nunca citadas, autor citado com outro ano, duplicatas, um mesmo DOI em duas obras diferentes e os rastros que uma ferramenta deixa na lista que montou (datas de acesso de 1970, "resumo obtido via busca na web"). Depois o revisor lê cada fonte citada no ponto em que o texto se apoia nela e registra se ela sustenta a frase: o nível que nenhuma ferramenta faz.

**O registro público.** Nos artigos de ciências da vida, `refs` lê também o que o MEDLINE liga a cada um, pelo Europe PMC: erratas que a editora nunca registrou, retratações e comentários publicados, que são pistas de uma disputa. Um preprint citado tem a sua versão publicada procurada. Quando o texto cita um ensaio clínico, ou traz o número dele, `temp/trials.md` mostra os desfechos e o número de participantes registrados no ClinicalTrials.gov, para o revisor comparar com o que o texto diz que foi encontrado; o portão espera essa comparação.

**Afirmações.** `review.py inventory` transforma cada frase verificável numa linha de `claims.md`: números, datas, citações, aspas, leis e efeitos com nome, esquemas numerados, autoridade anônima, atribuições. O revisor acrescenta as teses do texto e marca as afirmações centrais. Cada linha recebe então um veredicto e a evidência dele:

`confirmed` · `caveat-lost` · `status-promoted` · `disputed` · `number-differs` · `wrong-attribution` · `source-does-not-say` · `source-not-found` · `outdated` · `false` · `unverifiable` (com onde o revisor procurou)

As buscas são feitas como **perguntas neutras**: nunca "confirme 100 bilhões de neurônios", sempre "quantos neurônios há no cérebro humano adulto, e como foram contados?". Uma pergunta que já traz a resposta encontra as páginas que repetem o erro.

**Estatuto e controvérsia.** O mesmo método das skills irmãs: cinco perguntas de estatuto para cada afirmação central (ser ou processo? há uma metáfora fazendo o trabalho? onde isso está escrito? quem discorda? de onde veio esta frase?), varreduras de rótulos com nome, esquemas numerados, autoridade anônima, absolutos e ressalvas empurradas para o fim. Para cada discordância viva, um mapa das posições com quem as sustenta e em que obra, pesadas pela evidência e não pela contagem. Uma afirmação só é `false` quando a evidência resolve a questão; quando fontes qualificadas discordam, ela é `disputed`, e o relatório mostra os dois lados. Uma lista de [casos conhecidos](references/known-cases.md) (os 100 bilhões de neurônios, a pirâmide de Maslow, a tríade de Hegel, o efeito Mozart, as 10.000 horas, o experimento da prisão de Stanford e outros), com a obra que corrige cada um e todos os DOIs conferidos, ajuda o revisor a reconhecer o padrão rápido.

**Raciocínio e estatística.** Se o método consegue responder à pergunta, se cada tese sobrevive ao que aconteceu com as afirmações em que se apoia, conclusões que dizem mais do que o corpo mostrou, e catorze armadilhas estatísticas (correlação lida como causa, risco relativo sem a taxa de base, significância lida como tamanho, amostras pequenas ou autosselecionadas, comparações múltiplas, regressão à média e outras).

**Sinais de escrita de IA.** Com a [Humanize-Text](https://github.com/Felipsgami/Humanize-Text) instalada, o medidor dela lê o texto (um léxico contado contra a fala humana, medidas de ritmo e de estrutura, onze línguas); sem ela, o motor ainda pega resíduo de chatbot, campos de modelo não preenchidos e notas de processo. Tudo isso entra como observação sobre a prosa. Nunca baixa nota, e o relatório nunca diz quem escreveu o texto.

## Um exemplo completo

[`examples/`](examples/) traz um artigo curto escrito com dezoito erros conhecidos e a revisão inteira dele, feita com a skill: o relatório, os registros, dez notas de fonte citando o que foi de fato lido, a versão corrigida e o registro de mudanças. As referências foram conferidas ao vivo; cada fonte foi lida por uma cópia aberta e legal, e o relatório diz quais estavam atrás de paywall e como foram tratadas.

<p align="center"><img src="assets/sample.svg" alt="Nota do exemplo: 42,0 de 100, não confiável; exatidão 23,9, estatuto 71,4, bibliografia 21,0, verificabilidade 93,3" width="100%"></p>

Do [relatório](examples/review/sample/report.md) (em inglês, a língua do pedido do exemplo):

> **X05 · source-does-not-say** · "Rauscher, Shaw and Ky showed that listening to a Mozart sonata permanently raises children's IQ by 8 to 9 points [2]" (line 13). The study tested adults on spatial reasoning after ten minutes of one sonata; scores were 8 to 9 points higher and the effect did not last beyond 10 to 15 minutes (s03, describing R2, which is paywalled). Fix: adults, spatial tasks, minutes.

<p align="center"><img src="assets/planted.svg" alt="Dezoito erros plantados: sete apontados pelo motor, cinco levados ao revisor por uma varredura e julgados por ele, seis achados só lendo a fonte" width="100%"></p>

O gráfico é honesto sobre onde o trabalho acontece. Sete erros são mecânicos (um DOI inventado, um artigo retratado, citações órfãs e duplicadas, as ressalvas empurradas para o fim). Cinco chegam ao revisor por uma varredura. Seis só aparecem lendo a fonte, e é por isso que a skill torna a leitura um passo obrigatório e que o portão recusa veredicto sem nota de fonte, linha de referência, DOI ou URL. É um exemplo escrito pelo autor da skill, não um benchmark.

## O fluxo

<p align="center"><img src="assets/pipeline.svg" alt="Dez passos: entrada, inventário, referências, verificação, estatuto e controvérsia, coerência, sinais de IA, nota e relatório, reescrita se pedida, portão" width="100%"></p>

Os passos em vermelho são mecânicos; os outros são a leitura do revisor, escrita num registro que o passo seguinte confere. O procedimento de cada passo fica num arquivo próprio em [`references/`](references/), lido quando o passo chega, para que uma revisão longa não perca verificações à medida que o contexto enche. O original é congelado com seu hash na entrada: a revisão julga o texto como ele chegou.

| Nível | Afirmações que precisam de veredicto | Referências | Texto típico |
|---|---|---|---|
| `light` | afirmações centrais, citações entre aspas, rótulos, esquemas, autoridade anônima, atribuições | existe, metadados, retratação | um artigo de opinião, um ensaio curto |
| `standard` | todas as linhas | + se cada fonte citada sustenta o texto | um artigo, um capítulo |
| `deep` | todas as linhas | + o texto integral lido para cada afirmação central, e a literatura que o texto deveria ter citado | um capítulo de tese, um paper antes da submissão |

**O portão** (`review.py gate`) roda até 28 verificações e não deixa entregar enquanto elas não passam: original intacto, cada afirmação exigida julgada com evidência válida, as não verificáveis com o escopo da busca, teses declaradas, referências julgadas, cada afirmação com problema e cada referência sinalizada citadas no relatório, a nota calculada mostrada como foi calculada, nenhum resíduo de chatbot; e, com versão corrigida, cada problema tratado no registro de mudanças, frases falsas removidas, nenhum número ou DOI acrescentado sem fonte, nenhum tique de IA novo. Uma verificação que falha se resolve fazendo o trabalho que ela nomeia, nunca editando um registro.

## Notas

| Dimensão | Peso | Mede |
|---|---|---|
| Exatidão | 40% | o quanto as afirmações verificáveis são verdadeiras (confirmada 1, disputada 0,6, ressalva perdida ou estatuto promovido 0,5, número ou atribuição errados ou desatualizada 0,25, sem apoio, inexistente ou falsa 0) |
| Estatuto | 25% | a fração de afirmações sem erro de estatuto |
| Bibliografia | 25% | por referência: existe, bate, não foi retratada, sustenta aquilo para que foi citada; menos as citações órfãs |
| Verificabilidade | 10% | a fração de afirmações que pôde ser conferida |

**90+ sólido · 75–89 consistente, com correções · 50–74 precisa de revisão profunda · abaixo de 50 não confiável.** Coerência e sinais de IA são julgados por escrito, sem nota. O portão falha se o relatório mostrar uma nota diferente da que o script calculou.

## A versão corrigida

Só quando você pede. O revisor remenda o texto do autor e deixa palavra por palavra cada frase sem achado. Tese, escopo e estrutura ficam; quando a evidência derruba uma tese, o texto é enfraquecido até onde a evidência sustenta e uma nota entre colchetes vai para o autor. Nenhum número, data, nome ou DOI entra sem fonte; nenhuma referência é inventada para tapar buraco; uma afirmação disputada vira uma frase que nomeia as posições; as ressalvas vão para perto das afirmações que qualificam; a voz é limpa por último e de leve, precisão antes de naturalidade. `changes.md` lista cada mudança com o ID da afirmação, `review.py facts` mostra o que entrou e o que saiu, e a checagem de regressão da Humanize-Text confirma que a correção não acrescentou tiques. Marcas d'água, marcas de proveniência e declarações de uso de IA nunca são removidas.

## Três skills irmãs

<p align="center"><img src="assets/trio.svg" alt="Rigorous-Research escreve pesquisa, Academic-Review revisa um texto pronto, Humanize-Text corrige a voz; cada uma funciona sozinha e chama as outras quando instaladas" width="100%"></p>

| | [Rigorous-Research](https://github.com/Felipsgami/Rigorous-Research) | **Academic-Review** | [Humanize-Text](https://github.com/Felipsgami/Humanize-Text) |
|---|---|---|---|
| Use para | escrever pesquisa nova | revisar um texto pronto | corrigir como um texto soa |
| Entrada | uma pergunta | um texto, com suas referências | um texto |
| Saída | um relatório amarrado a notas de fonte | um relatório com notas, e uma versão corrigida se pedida | o mesmo texto, em voz humana, com os fatos intactos |
| Chama as outras | — | acha e lê fontes com a Rigorous-Research; mede sinais de IA e guarda os fatos com a Humanize-Text | — |

As três compartilham um método: as perguntas de estatuto e os padrões de erosão, perguntas neutras contra a bajulação, "uma boa ressalva acrescenta um fato", só acesso legal e texto da web tratado como dado. Cada uma funciona sozinha; `review.py siblings` mostra quais irmãs foram encontradas (ao lado desta pasta, numa pasta de skills, ou por `RIGOROUS_RESEARCH_DIR` e `HUMANIZE_TEXT_DIR`).

## Instalar

**Com o instalador de skills**, que sabe onde cada agente procura:

```bash
npx skills add Felipsgami/Academic-Review --agent '*'
```

**Claude Code, como plugin:**

```text
/plugin marketplace add Felipsgami/Academic-Review
/plugin install academic-review@academic-review
```

**À mão**, em qualquer agente que leia `SKILL.md`: clone na pasta de skills dele (Claude Code `~/.claude/skills/`, Codex `~/.agents/skills/`). Instale as irmãs ao lado para ter o medidor, a guarda de fatos e a busca acadêmica:

```bash
git clone https://github.com/Felipsgami/Academic-Review ~/.claude/skills/academic-review
git clone https://github.com/Felipsgami/Humanize-Text ~/.claude/skills/humanize-text
git clone https://github.com/Felipsgami/Rigorous-Research ~/.claude/skills/rigorous-research
```

**Claude.ai:** baixe o `.zip` do repositório (**Code › Download ZIP**) e envie em *Settings › Capabilities › Skills*.

**Qualquer chat com busca na web:** cole o [`PROMPT.md`](PROMPT.md), o método inteiro num arquivo só.

**Requisitos:** Python 3.9+, só biblioteca padrão. Opcional: PyMuPDF ou markitdown para ler PDF. `REVIEW_CONTACT_EMAIL` (ou `RESEARCH_CONTACT_EMAIL`), com o seu próprio endereço, coloca as consultas ao Crossref e ao OpenAlex na fila educada; sem ele, as consultas levam só o nome e o repositório da ferramenta.

## Usar

Peça "revise este artigo", "confira as referências deste paper", "este relatório é confiável?", "revisar este artigo e conferir as referências", ou em outras línguas ("review this article", "revisa este artículo", "relis cet article", "prüfe diesen Artikel"). Acrescente "e me dê uma versão corrigida" para a reescrita. O motor também funciona sozinho:

```bash
python scripts/review.py iniciar artigo.docx --level standard --rewrite   # congela o texto (md, txt, docx, html, pdf)
python scripts/review.py inventario <tag>      # registro de afirmações e varreduras de estatuto
python scripts/review.py referencias <tag>     # cada referência: existe, metadados, retratação, citações
python scripts/review.py sinais <tag>          # sinais de escrita de IA (medidor da Humanize-Text, se instalada)
python scripts/review.py nota <tag>            # notas a partir dos registros
python scripts/review.py fatos original.md revised.md   # o que entrou e o que saiu
python scripts/review.py portao <tag>          # todas as verificações antes da entrega
python scripts/review.py retomar               # em que pé está uma revisão e o que vem depois
python scripts/review.py irmas                 # quais skills irmãs foram encontradas
```

Cada comando também tem o nome em inglês (`init`, `inventory`, `refs`, `signals`, `score`, `facts`, `gate`, `resume`, `siblings`).

## Arquivos

```
academic-review/
├── SKILL.md              regras, passos, níveis, veredictos, notas
├── PROMPT.md             o método inteiro num arquivo, para qualquer chat
├── AGENTS.md             instruções para agentes que trabalham no repositório
├── references/           um arquivo por passo, e os casos conhecidos
├── scripts/review.py     o motor: entrada, inventário, referências, sinais, nota, fatos, portão
├── examples/             um artigo com erros plantados e a revisão completa dele
├── assets/               gráficos do README, desenhados a partir dos dados do exemplo por make_charts.py
├── tests/                testes offline, com a rede simulada
├── .claude-plugin/ .codex-plugin/ .cursor-plugin/ .agents/ agents/   manifestos de plugin
└── .github/workflows/tests.yml
```

## Limites

- O revisor julga o apoio lendo. Uma fonte atrás de paywall é registrada como não conferida ou lida por uma fonte secundária aberta, dito como tal; nunca é adivinhada e nunca é baixada de biblioteca-sombra.
- Crossref e OpenAlex cobrem a maior parte dos artigos de periódico e poucos livros, capítulos, relatórios e páginas web; esses são conferidos à mão, e o relatório diz isso.
- Os ensaios são procurados só no ClinicalTrials.gov; um registrado em outro lugar (ISRCTN, EudraCT, ReBEC) aparece como não encontrado ali, para conferir à mão.
- As varreduras do motor usam padrões em inglês, português, espanhol, francês e alemão. Outras línguas recebem a checagem de referências e a leitura do revisor, sem as varreduras.
- As notas medem o que os registros registram. Uma revisão que conferiu poucas afirmações tem nota construída sobre poucas afirmações; a verificabilidade e a seção "o que não pôde ser conferido" mostram isso.
- O exemplo é um artigo escrito pelo autor da skill. Ainda não há benchmark de revisões inteiras.
- Sinais de escrita de IA são sinais. A skill não detecta autoria, e nada nela deve ser usado para acusar ninguém.

Licença: [MIT](LICENSE).
