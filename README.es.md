<p align="center"><img src="assets/banner.svg" alt="academic-review: un revisor que lo comprueba todo, cada referencia, cada número, el estatus de cada afirmación y la controversia que el texto dejó fuera" width="100%"></p>

<p align="center">
<a href="README.md">English</a> · <a href="README.pt-BR.md">Português</a> · <strong>Español</strong> · <a href="README.fr.md">Français</a> · <a href="README.de.md">Deutsch</a>
</p>

<p align="center">
<a href="https://github.com/Felipsgami/Academic-Review/actions/workflows/tests.yml"><img src="https://github.com/Felipsgami/Academic-Review/actions/workflows/tests.yml/badge.svg" alt="tests"></a>
<img src="https://img.shields.io/badge/referencias-4%20niveles%20comprobados-C42021" alt="referencias comprobadas en 4 niveles">
<img src="https://img.shields.io/badge/veredictos-11%2C%20cada%20uno%20con%20evidencia-A8842F" alt="11 veredictos">
<img src="https://img.shields.io/badge/puerta-28%20comprobaciones-2E5A55" alt="28 comprobaciones">
<img src="https://img.shields.io/badge/tests-30-2E5A55" alt="30 tests">
<img src="https://img.shields.io/badge/acceso-solo%20legal-2E5A55" alt="solo acceso legal">
<img src="https://img.shields.io/badge/licencia-MIT-blue" alt="MIT">
<img src="https://img.shields.io/badge/python-3.9%2B%2C%20solo%20biblioteca%20est%C3%A1ndar-blue" alt="python 3.9+, solo biblioteca estándar">
</p>

Una skill para agentes de IA que revisa un texto terminado como lo haría un evaluador que lo comprueba todo: un artículo, un paper, un capítulo de tesis, un informe, un ensayo o una investigación escrita por otra IA. Comprueba cada referencia (¿existe?, ¿coinciden los metadatos?, ¿fue retractada?, ¿dice lo que afirma la frase?), confirma hechos y cifras en las fuentes, encuentra afirmaciones cuyo estatus fue promovido (una analogía convertida en definición, una disputa en consenso, un esquema atribuido a la persona equivocada), mapea las controversias que el texto oculta, examina el razonamiento y la estadística y señala los indicios de escritura de IA sin contarlos en contra del texto. Entrega un informe con calificaciones en el que cada hallazgo apunta a su evidencia y, si lo pides, una versión corregida con cada cambio registrado.

Funciona en cualquier agente que lea el formato abierto [Agent Skills](https://agentskills.io/) (Claude Code, Codex, Cursor, Gemini CLI y otros) y, pegando [`PROMPT.md`](PROMPT.md), en cualquier chat con búsqueda web.

## De un vistazo

| | |
|---|---|
| **Comprueba referencias** | existencia (Crossref, doi.org), metadatos, retractaciones y correcciones (Crossref, OpenAlex, MEDLINE) y si cada fuente dice aquello para lo que se cita |
| **Comprueba afirmaciones** | cada frase verificable se convierte en una fila del registro, con uno de 11 veredictos y su evidencia |
| **Encuentra** | errores de estatus, controversias ocultas, conclusiones que van más allá de los datos, lecturas estadísticas erróneas, referencias inventadas o duplicadas |
| **Califica** | exactitud, estatus, bibliografía y verificabilidad, calculadas a partir de los registros, nunca tecleadas por el revisor |
| **Separa** | un error de un desacuerdo, y un indicio de escritura de IA de un defecto: escrito por IA no es un defecto; falso sí |
| **Corrige, si se pide** | parchea el texto del autor, nunca lo regenera; ningún dato entra sin fuente; una guarda de hechos revisa cada versión |
| **Rechaza** | fuentes inventadas, bibliotecas en la sombra, juzgar la autoría, quitar marcas de agua o de procedencia |

## Contenido

[Por qué](#por-qué) · [Qué comprueba](#qué-comprueba) · [Un ejemplo completo](#un-ejemplo-completo) · [El proceso](#el-proceso) · [Calificaciones](#calificaciones) · [Versión corregida](#la-versión-corregida) · [Tres skills hermanas](#tres-skills-hermanas) · [Instalar](#instalar) · [Usar](#usar) · [Archivos](#archivos) · [Límites](#límites)

## Por qué

Un texto puede estar bien escrito, bien citado y aun así equivocado. La fuente existe, pero dice otra cosa; la cifra perdió su unidad, su año o su población; la «ley» nunca tuvo ese nombre; la disputa se presentó como resuelta; el estudio retractado sigue sosteniendo el argumento. Nada de esto se ve en una primera lectura, y casi todo sobrevive a una comprobación que solo pregunta si las referencias existen.

La IA abarató esos errores y los hizo más difíciles de ver: una lista de referencias generada se parece exactamente a una real, y una prosa fluida esconde la salvedad que desapareció. La respuesta no es un detector que adivine quién escribió el texto. Es un revisor que comprueba lo que el texto dice, anota lo que encontró y con qué evidencia, y se niega a entregar el informe mientras algún hallazgo no la tenga.

## Qué comprueba

<p align="center"><img src="assets/references.svg" alt="Cuatro niveles de comprobación de referencias: existe, metadatos, retractada o corregida (mecánicos) y dice lo que dice la frase (lo lee el revisor)" width="100%"></p>

**Referencias.** `review.py refs` consulta cada entrada en Crossref y OpenAlex y concilia las citas del cuerpo con la lista: citas sin entrada, entradas nunca citadas, un autor citado con otro año, duplicados, un mismo DOI en dos obras distintas y las huellas que deja una herramienta en la lista que construyó (fechas de acceso de 1970, «resumen obtenido mediante búsqueda web»). Después el revisor lee cada fuente citada donde el texto se apoya en ella y registra si sostiene la frase: el nivel que ninguna herramienta hace.

**El registro público.** En los artículos de ciencias de la vida, `refs` lee también lo que MEDLINE vincula con cada uno, a través de Europe PMC: erratas que la editorial nunca registró, retractaciones y comentarios publicados, que son pistas de una disputa. De un preprint citado se busca la versión publicada. Cuando el texto cita un ensayo clínico, o trae su número, `temp/trials.md` muestra los resultados y el número de participantes registrados en ClinicalTrials.gov, para que el revisor los compare con lo que el texto dice que se halló; la puerta espera esa comparación.

**Afirmaciones.** `review.py inventory` convierte cada frase verificable en una fila de `claims.md`: cifras, fechas, citas, citas textuales, leyes y efectos con nombre, esquemas numerados, autoridad anónima, atribuciones. El revisor añade las tesis del texto y marca las afirmaciones centrales. Cada fila recibe un veredicto y su evidencia:

`confirmed` · `caveat-lost` · `status-promoted` · `disputed` · `number-differs` · `wrong-attribution` · `source-does-not-say` · `source-not-found` · `outdated` · `false` · `unverifiable` (con dónde buscó el revisor)

Las búsquedas se formulan como **preguntas neutras**: nunca «confirma 100 mil millones de neuronas», siempre «¿cuántas neuronas tiene el cerebro humano adulto y cómo se contaron?». Una pregunta que ya contiene la respuesta encuentra las páginas que repiten el error.

**Estatus y controversia.** El mismo método de las skills hermanas: cinco preguntas de estatus para cada afirmación central (¿ser o proceso?, ¿hay una metáfora haciendo el trabajo?, ¿dónde está escrito?, ¿quién discrepa?, ¿de dónde salió esta frase?), barridos de etiquetas con nombre, esquemas numerados, autoridad anónima, absolutos y salvedades empujadas al final. Para cada desacuerdo vivo, un mapa de las posiciones con quién las sostiene y en qué obra, pesadas por la evidencia y no por el número. Una afirmación solo es `false` cuando la evidencia zanja la cuestión; cuando fuentes cualificadas discrepan es `disputed`, y el informe muestra ambos lados. Una lista de [casos conocidos](references/known-cases.md) (los 100 mil millones de neuronas, la pirámide de Maslow, la tríada de Hegel, el efecto Mozart, las 10.000 horas, el experimento de la prisión de Stanford y otros), con la obra que corrige cada uno y todos los DOI comprobados, ayuda a reconocer el patrón rápido.

**Razonamiento y estadística.** Si el método puede responder a la pregunta, si cada tesis sobrevive a lo que pasó con las afirmaciones en que se apoya, conclusiones que dicen más de lo que mostró el cuerpo, y catorce trampas estadísticas (correlación leída como causa, riesgo relativo sin la tasa base, significación leída como tamaño, muestras pequeñas o autoseleccionadas, comparaciones múltiples, regresión a la media y otras).

**Indicios de escritura de IA.** Con [Humanize-Text](https://github.com/Felipsgami/Humanize-Text) instalada, su medidor lee el texto (un léxico contado frente al habla humana, medidas de ritmo y estructura, once idiomas); sin ella, el motor sigue detectando restos de chatbot, campos de plantilla sin rellenar y notas de proceso. Todo ello se informa como observación sobre la prosa. Nunca baja una calificación, y el informe nunca dice quién escribió el texto.

## Un ejemplo completo

[`examples/`](examples/) contiene un artículo breve escrito con dieciocho errores conocidos y su revisión completa, hecha con la skill: el informe, los registros, diez notas de fuente que citan lo que realmente se leyó, la versión corregida y el registro de cambios. Las referencias se comprobaron en vivo; cada fuente se leyó a través de una copia abierta y legal, y el informe dice cuáles estaban tras un muro de pago y cómo se trataron.

<p align="center"><img src="assets/sample.svg" alt="Calificación del ejemplo: 42,0 de 100, no fiable; exactitud 23,9, estatus 71,4, bibliografía 21,0, verificabilidad 93,3" width="100%"></p>

Del [informe](examples/review/sample/report.md) (en inglés, el idioma de la petición del ejemplo):

> **X05 · source-does-not-say** · "Rauscher, Shaw and Ky showed that listening to a Mozart sonata permanently raises children's IQ by 8 to 9 points [2]" (line 13). The study tested adults on spatial reasoning after ten minutes of one sonata; scores were 8 to 9 points higher and the effect did not last beyond 10 to 15 minutes (s03, describing R2, which is paywalled). Fix: adults, spatial tasks, minutes.

<p align="center"><img src="assets/planted.svg" alt="Dieciocho errores plantados: siete señalados por el motor, cinco llevados al revisor por un barrido y juzgados por él, seis encontrados solo leyendo la fuente" width="100%"></p>

El gráfico es honesto sobre dónde se hace el trabajo. Siete errores son mecánicos (un DOI inventado, un artículo retractado, citas huérfanas y duplicadas, las salvedades empujadas al final). Cinco llegan al revisor por un barrido. Seis solo aparecen leyendo la fuente, y por eso la skill hace de la lectura un paso obligatorio y la puerta rechaza un veredicto sin nota de fuente, fila de referencia, DOI o URL. Es un ejemplo escrito por el autor de la skill, no un benchmark.

## El proceso

<p align="center"><img src="assets/pipeline.svg" alt="Diez pasos: entrada, inventario, referencias, verificación, estatus y controversia, coherencia, indicios de IA, calificación e informe, reescritura si se pide, puerta" width="100%"></p>

Los pasos en rojo son mecánicos; los demás son la lectura del revisor, escrita en un registro que el paso siguiente comprueba. El procedimiento de cada paso está en su propio archivo en [`references/`](references/), que se lee al llegar al paso, para que una revisión larga no pierda comprobaciones a medida que se llena el contexto. El original se congela con su hash en la entrada: la revisión juzga el texto tal como llegó.

| Nivel | Afirmaciones que necesitan veredicto | Referencias | Texto típico |
|---|---|---|---|
| `light` | afirmaciones centrales, citas textuales, etiquetas, esquemas, autoridad anónima, atribuciones | existe, metadatos, retractación | una columna de opinión, un ensayo breve |
| `standard` | todas las filas | + si cada fuente citada sostiene el texto | un artículo, un capítulo |
| `deep` | todas las filas | + el texto completo leído para cada afirmación central, y la literatura que el texto debió citar | un capítulo de tesis, un paper antes del envío |

**La puerta** (`review.py gate`) ejecuta hasta 28 comprobaciones y no deja entregar hasta que pasan: original intacto, cada afirmación exigida juzgada con evidencia válida, las no verificables con el alcance de la búsqueda, tesis declaradas, referencias juzgadas, cada afirmación con problema y cada referencia señalada nombradas en el informe, la calificación calculada mostrada tal cual, ningún resto de chatbot; y, con versión corregida, cada problema tratado en el registro de cambios, frases falsas eliminadas, ningún número ni DOI añadido sin fuente, ningún tic de IA nuevo. Una comprobación que falla se arregla haciendo el trabajo que nombra, nunca editando un registro.

## Calificaciones

| Dimensión | Peso | Mide |
|---|---|---|
| Exactitud | 40% | cuán verdaderas son las afirmaciones verificables (confirmada 1, disputada 0,6, salvedad perdida o estatus promovido 0,5, cifra o atribución errónea o desactualizada 0,25, sin apoyo, inexistente o falsa 0) |
| Estatus | 25% | la proporción de afirmaciones sin error de estatus |
| Bibliografía | 25% | por referencia: existe, coincide, no está retractada, sostiene aquello para lo que se cita; menos las citas huérfanas |
| Verificabilidad | 10% | la proporción de afirmaciones que se pudieron comprobar |

**90+ sólido · 75–89 correcto, con arreglos · 50–74 necesita una revisión profunda · menos de 50 no fiable.** La coherencia y los indicios de IA se juzgan por escrito, sin nota. La puerta falla si el informe muestra una calificación distinta de la que calculó el script.

## La versión corregida

Solo cuando la pides. El revisor parchea el texto del autor y deja palabra por palabra cada frase sin hallazgo. La tesis, el alcance y la estructura se mantienen; cuando la evidencia derriba una tesis, el texto se rebaja a lo que la evidencia sostiene y una nota entre corchetes va al autor. Ningún número, fecha, nombre ni DOI entra sin fuente; ninguna referencia se inventa para tapar un hueco; una afirmación disputada se convierte en una frase que nombra las posiciones; las salvedades se colocan junto a las afirmaciones que matizan; la voz se limpia al final y con ligereza, precisión antes que naturalidad. `changes.md` lista cada cambio con el ID de la afirmación, `review.py facts` muestra lo que entró y lo que salió, y la comprobación de regresión de Humanize-Text confirma que la corrección no añadió tics. Las marcas de agua, las marcas de procedencia y las declaraciones de uso de IA nunca se eliminan.

## Tres skills hermanas

<p align="center"><img src="assets/trio.svg" alt="Rigorous-Research escribe investigación, Academic-Review revisa un texto terminado, Humanize-Text corrige la voz; cada una funciona sola y llama a las otras cuando están instaladas" width="100%"></p>

| | [Rigorous-Research](https://github.com/Felipsgami/Rigorous-Research) | **Academic-Review** | [Humanize-Text](https://github.com/Felipsgami/Humanize-Text) |
|---|---|---|---|
| Úsala para | escribir investigación nueva | revisar un texto terminado | corregir cómo suena un texto |
| Entrada | una pregunta | un texto, con sus referencias | un texto |
| Salida | un informe atado a notas de fuente | un informe calificado, y una versión corregida si se pide | el mismo texto, con voz humana y los hechos intactos |
| Llama a las otras | — | busca y lee fuentes con Rigorous-Research; mide indicios de IA y guarda los hechos con Humanize-Text | — |

Las tres comparten un método: las preguntas de estatus y los patrones de erosión, preguntas neutras contra la complacencia, «una buena salvedad añade un dato», solo acceso legal y el texto de la web tratado como dato. Cada una funciona por sí sola; `review.py siblings` muestra qué hermanas encontró (junto a esta carpeta, en una carpeta de skills, o mediante `RIGOROUS_RESEARCH_DIR` y `HUMANIZE_TEXT_DIR`).

## Instalar

**Con el instalador de skills**, que sabe dónde busca cada agente:

```bash
npx skills add Felipsgami/Academic-Review --agent '*'
```

**Claude Code, como plugin:**

```text
/plugin marketplace add Felipsgami/Academic-Review
/plugin install academic-review@academic-review
```

**A mano**, en cualquier agente que lea `SKILL.md`: clónala en su carpeta de skills (Claude Code `~/.claude/skills/`, Codex `~/.agents/skills/`). Instala las hermanas al lado para tener el medidor, la guarda de hechos y la búsqueda académica:

```bash
git clone https://github.com/Felipsgami/Academic-Review ~/.claude/skills/academic-review
git clone https://github.com/Felipsgami/Humanize-Text ~/.claude/skills/humanize-text
git clone https://github.com/Felipsgami/Rigorous-Research ~/.claude/skills/rigorous-research
```

**Claude.ai:** descarga el `.zip` del repositorio (**Code › Download ZIP**) y súbelo en *Settings › Capabilities › Skills*.

**Cualquier chat con búsqueda web:** pega [`PROMPT.md`](PROMPT.md), el método entero en un archivo.

**Requisitos:** Python 3.9+, solo biblioteca estándar. Opcional: PyMuPDF o markitdown para leer PDF. `REVIEW_CONTACT_EMAIL` (o `RESEARCH_CONTACT_EMAIL`), con tu propia dirección, pone las consultas a Crossref y OpenAlex en su cola cortés; sin ella, las consultas solo llevan el nombre y el repositorio de la herramienta.

## Usar

Pide «revisa este artículo», «comprueba las referencias de este paper», «¿es fiable este informe?», o en otros idiomas («review this article», «revise este artigo», «relis cet article», «prüfe diesen Artikel»). Añade «y dame una versión corregida» para la reescritura. El motor también funciona por sí solo:

```bash
python scripts/review.py init articulo.docx --level standard --rewrite   # congela el texto (md, txt, docx, html, pdf)
python scripts/review.py inventory <tag>      # registro de afirmaciones y barridos de estatus
python scripts/review.py refs <tag>           # cada referencia: existe, metadatos, retractación, citas
python scripts/review.py signals <tag>        # indicios de escritura de IA (medidor de Humanize-Text si está)
python scripts/review.py score <tag>          # calificaciones a partir de los registros
python scripts/review.py facts original.md revised.md   # lo que entró y lo que salió
python scripts/review.py gate <tag>           # todas las comprobaciones antes de entregar
python scripts/review.py resume               # en qué punto está una revisión y qué sigue
python scripts/review.py siblings             # qué skills hermanas se encontraron
```

## Archivos

```
academic-review/
├── SKILL.md              reglas, pasos, niveles, veredictos, calificaciones
├── PROMPT.md             el método entero en un archivo, para cualquier chat
├── AGENTS.md             instrucciones para agentes que trabajan en el repositorio
├── references/           un archivo por paso, y los casos conocidos
├── scripts/review.py     el motor: entrada, inventario, referencias, indicios, calificación, hechos, puerta
├── examples/             un artículo con errores plantados y su revisión completa
├── assets/               gráficos del README, dibujados con los datos del ejemplo por make_charts.py
├── tests/                tests sin conexión, con la red simulada
├── .claude-plugin/ .codex-plugin/ .cursor-plugin/ .agents/ agents/   manifiestos de plugin
└── .github/workflows/tests.yml
```

## Límites

- El revisor juzga el apoyo leyendo. Una fuente tras un muro de pago se registra como no comprobada o se lee a través de una fuente secundaria abierta, dicho así; nunca se adivina ni se descarga de una biblioteca en la sombra.
- Crossref y OpenAlex cubren la mayoría de los artículos de revista y pocos libros, capítulos, informes y páginas web; esos se comprueban a mano, y el informe lo dice.
- Los ensayos se buscan solo en ClinicalTrials.gov; uno registrado en otro lugar (ISRCTN, EudraCT, ReBEC) figura como no encontrado allí, para comprobarlo a mano.
- Los barridos del motor usan patrones en inglés, portugués, español, francés y alemán. Otros idiomas reciben la comprobación de referencias y la lectura del revisor, sin los barridos.
- Las calificaciones miden lo que registran los registros. Una revisión que comprobó pocas afirmaciones tiene una nota construida sobre pocas afirmaciones; la verificabilidad y la sección «lo que no se pudo comprobar» lo muestran.
- El ejemplo es un artículo escrito por el autor de la skill. Aún no hay un benchmark de revisiones completas.
- Los indicios de escritura de IA son indicios. La skill no detecta la autoría, y nada en ella debe usarse para acusar a nadie.

Licencia: [MIT](LICENSE).
