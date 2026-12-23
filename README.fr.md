<p align="center"><img src="assets/banner.svg" alt="academic-review : un relecteur qui vérifie tout, chaque référence, chaque chiffre, le statut de chaque affirmation et la controverse que le texte a passée sous silence" width="100%"></p>

<p align="center">
<a href="README.md">English</a> · <a href="README.pt-BR.md">Português</a> · <a href="README.es.md">Español</a> · <strong>Français</strong> · <a href="README.de.md">Deutsch</a>
</p>

<p align="center">
<a href="https://github.com/Felipsgami/Academic-Review/actions/workflows/tests.yml"><img src="https://github.com/Felipsgami/Academic-Review/actions/workflows/tests.yml/badge.svg" alt="tests"></a>
<img src="https://img.shields.io/badge/r%C3%A9f%C3%A9rences-4%20niveaux%20v%C3%A9rifi%C3%A9s-C42021" alt="références vérifiées à 4 niveaux">
<img src="https://img.shields.io/badge/verdicts-11%2C%20chacun%20avec%20sa%20preuve-A8842F" alt="11 verdicts">
<img src="https://img.shields.io/badge/barri%C3%A8re-28%20contr%C3%B4les-2E5A55" alt="28 contrôles">
<img src="https://img.shields.io/badge/tests-30-2E5A55" alt="30 tests">
<img src="https://img.shields.io/badge/acc%C3%A8s-l%C3%A9gal%20uniquement-2E5A55" alt="accès légal uniquement">
<img src="https://img.shields.io/badge/licence-MIT-blue" alt="MIT">
<img src="https://img.shields.io/badge/python-3.9%2B%2C%20biblioth%C3%A8que%20standard-blue" alt="python 3.9+, bibliothèque standard uniquement">
</p>

Une skill pour agents d'IA qui relit un texte achevé comme le ferait un rapporteur qui vérifie tout : un article, un paper, un chapitre de thèse, un rapport, un essai ou une recherche rédigée par une autre IA. Elle vérifie chaque référence (existe-t-elle ? les métadonnées concordent-elles ? a-t-elle été rétractée ? dit-elle ce qu'affirme la phrase ?), confirme les faits et les chiffres dans les sources, repère les affirmations dont le statut a été promu (une analogie devenue définition, un débat devenu consensus, un schéma attribué à la mauvaise personne), cartographie les controverses que le texte cache, examine le raisonnement et la statistique, et signale les indices d'écriture par IA sans les retenir contre le texte. Elle remet un rapport noté où chaque constat renvoie à sa preuve et, si vous le demandez, une version corrigée dont chaque modification est consignée.

Elle fonctionne dans tout agent qui lit le format ouvert [Agent Skills](https://agentskills.io/) (Claude Code, Codex, Cursor, Gemini CLI et d'autres) et, en collant [`PROMPT.md`](PROMPT.md), dans tout chat doté d'une recherche web.

## En bref

| | |
|---|---|
| **Vérifie les références** | existence (Crossref, doi.org), métadonnées, rétractations et corrections (Crossref, OpenAlex, MEDLINE), et si chaque source dit ce pour quoi elle est citée |
| **Vérifie les affirmations** | chaque phrase vérifiable devient une ligne du registre, avec l'un des 11 verdicts et sa preuve |
| **Repère** | erreurs de statut, controverses cachées, conclusions qui dépassent les données, lectures statistiques erronées, références inventées ou en double |
| **Note** | exactitude, statut, bibliographie et vérifiabilité, calculées à partir des registres, jamais saisies par le relecteur |
| **Distingue** | une erreur d'un désaccord, et un indice d'écriture par IA d'un défaut : écrit par une IA n'est pas un défaut ; faux, si |
| **Corrige, sur demande** | rapièce le texte de l'auteur, ne le régénère jamais ; aucun fait n'entre sans source ; une garde des faits contrôle chaque version |
| **Refuse** | les sources inventées, les bibliothèques fantômes, le jugement d'attribution, la suppression des filigranes ou des marques de provenance |

## Sommaire

[Pourquoi](#pourquoi) · [Ce qu'elle vérifie](#ce-quelle-vérifie) · [Un exemple complet](#un-exemple-complet) · [Le déroulé](#le-déroulé) · [Notes](#notes) · [Version corrigée](#la-version-corrigée) · [Trois skills sœurs](#trois-skills-sœurs) · [Installer](#installer) · [Utiliser](#utiliser) · [Fichiers](#fichiers) · [Limites](#limites)

## Pourquoi

Un texte peut être bien écrit, bien cité et pourtant faux. La source existe mais dit autre chose ; le chiffre a perdu son unité, son année ou sa population ; la « loi » n'a jamais porté ce nom ; le débat a été présenté comme tranché ; l'étude rétractée continue de porter l'argument. Rien de tout cela ne se voit à la première lecture, et presque tout survit à une vérification qui se contente de demander si les références existent.

L'IA a rendu ces erreurs moins chères à produire et plus difficiles à voir : une liste de références générée ressemble trait pour trait à une vraie, et une prose fluide masque la réserve qui a disparu. La réponse n'est pas un détecteur qui devine qui a écrit le texte. C'est un relecteur qui vérifie ce que dit le texte, note ce qu'il a trouvé et sur quelle preuve, et refuse de remettre le rapport tant qu'un constat en est dépourvu.

## Ce qu'elle vérifie

<p align="center"><img src="assets/references.svg" alt="Quatre niveaux de vérification des références : existe, métadonnées, rétractée ou corrigée (mécaniques), et dit ce que dit la phrase (le relecteur la lit)" width="100%"></p>

**Références.** `review.py refs` interroge Crossref et OpenAlex pour chaque entrée et rapproche les citations du corps de la liste : citations sans entrée, entrées jamais citées, auteur cité avec une autre année, doublons, un même DOI sur deux œuvres différentes, et les traces qu'un outil laisse dans la liste qu'il a construite (dates de consultation en 1970, « résumé obtenu par recherche web »). Le relecteur lit ensuite chaque source citée là où le texte s'appuie sur elle et note si elle soutient la phrase : le niveau qu'aucun outil n'atteint.

**Le registre public.** Pour les articles de sciences de la vie, `refs` lit aussi ce que MEDLINE rattache à chacun, par Europe PMC : errata que l'éditeur n'a jamais enregistrés, rétractations et commentaires publiés, qui sont les pistes d'une controverse. La version publiée d'une prépublication citée est recherchée. Quand le texte cite un essai clinique, ou en donne le numéro, `temp/trials.md` montre les critères et l'effectif enregistrés sur ClinicalTrials.gov, que le relecteur compare avec ce que le texte dit avoir été trouvé ; la barrière attend cette comparaison.

**Affirmations.** `review.py inventory` transforme chaque phrase vérifiable en ligne de `claims.md` : chiffres, dates, citations, citations textuelles, lois et effets nommés, schémas numérotés, autorité anonyme, attributions. Le relecteur ajoute les thèses du texte et marque les affirmations centrales. Chaque ligne reçoit un verdict et sa preuve :

`confirmed` · `caveat-lost` · `status-promoted` · `disputed` · `number-differs` · `wrong-attribution` · `source-does-not-say` · `source-not-found` · `outdated` · `false` · `unverifiable` (avec l'endroit où le relecteur a cherché)

Les recherches sont formulées comme des **questions neutres** : jamais « confirme 100 milliards de neurones », toujours « combien de neurones compte le cerveau humain adulte, et comment les a-t-on comptés ? ». Une question qui contient déjà la réponse trouve les pages qui répètent l'erreur.

**Statut et controverse.** La même méthode que les skills sœurs : cinq questions de statut pour chaque affirmation centrale (être ou processus ? une métaphore fait-elle le travail ? où est-ce écrit ? qui n'est pas d'accord ? d'où vient cette phrase ?), des balayages des étiquettes nommées, des schémas numérotés, de l'autorité anonyme, des absolus et des réserves repoussées à la fin. Pour chaque désaccord vivant, une carte des positions avec qui les défend et dans quel ouvrage, pesées selon la preuve et non selon le nombre. Une affirmation n'est `false` que si la preuve tranche ; quand des sources qualifiées divergent, elle est `disputed`, et le rapport montre les deux côtés. Une liste de [cas connus](references/known-cases.md) (les 100 milliards de neurones, la pyramide de Maslow, la triade de Hegel, l'effet Mozart, les 10 000 heures, l'expérience de la prison de Stanford et d'autres), avec l'ouvrage qui corrige chacun et tous les DOI vérifiés, aide à reconnaître le motif vite.

**Raisonnement et statistique.** Si la méthode peut répondre à la question, si chaque thèse survit à ce qui est arrivé aux affirmations qui la portent, les conclusions qui en disent plus que le corps n'a montré, et quatorze pièges statistiques (corrélation lue comme causalité, risque relatif sans le taux de base, significativité lue comme ampleur, échantillons petits ou autosélectionnés, comparaisons multiples, régression vers la moyenne, entre autres).

**Indices d'écriture par IA.** Avec [Humanize-Text](https://github.com/Felipsgami/Humanize-Text) installée, son compteur lit le texte (un lexique compté contre la parole humaine, des mesures de rythme et de structure, onze langues) ; sans elle, le moteur repère encore les résidus de chatbot, les champs de modèle non remplis et les notes de processus. Tout cela est rapporté comme observation sur la prose. Cela ne baisse jamais une note, et le rapport ne dit jamais qui a écrit le texte.

## Un exemple complet

[`examples/`](examples/) contient un court article écrit avec dix-huit erreurs connues et sa relecture complète, faite avec la skill : le rapport, les registres, dix notes de source citant ce qui a réellement été lu, la version corrigée et le journal des modifications. Les références ont été vérifiées en direct ; chaque source a été lue par une copie ouverte et légale, et le rapport dit lesquelles étaient derrière un mur payant et comment elles ont été traitées.

<p align="center"><img src="assets/sample.svg" alt="Note de l'exemple : 42,0 sur 100, peu fiable ; exactitude 23,9, statut 71,4, bibliographie 21,0, vérifiabilité 93,3" width="100%"></p>

Extrait du [rapport](examples/review/sample/report.md) (en anglais, la langue de la demande de l'exemple) :

> **X05 · source-does-not-say** · "Rauscher, Shaw and Ky showed that listening to a Mozart sonata permanently raises children's IQ by 8 to 9 points [2]" (line 13). The study tested adults on spatial reasoning after ten minutes of one sonata; scores were 8 to 9 points higher and the effect did not last beyond 10 to 15 minutes (s03, describing R2, which is paywalled). Fix: adults, spatial tasks, minutes.

<p align="center"><img src="assets/planted.svg" alt="Dix-huit erreurs plantées : sept signalées par le moteur, cinq amenées au relecteur par un balayage et jugées par lui, six trouvées seulement en lisant la source" width="100%"></p>

Le graphique est honnête sur l'endroit où se fait le travail. Sept erreurs sont mécaniques (un DOI inventé, un article rétracté, des citations orphelines et en double, les réserves repoussées à la fin). Cinq arrivent au relecteur par un balayage. Six n'apparaissent qu'en lisant la source : c'est pourquoi la skill fait de la lecture une étape obligatoire et pourquoi la barrière refuse un verdict sans note de source, ligne de référence, DOI ou URL. C'est un exemple écrit par l'auteur de la skill, pas un benchmark.

## Le déroulé

<p align="center"><img src="assets/pipeline.svg" alt="Dix étapes : entrée, inventaire, références, vérification, statut et controverse, cohérence, indices d'IA, note et rapport, réécriture si demandée, barrière" width="100%"></p>

Les étapes en rouge sont mécaniques ; les autres sont la lecture du relecteur, écrite dans un registre que l'étape suivante contrôle. La procédure de chaque étape se trouve dans son propre fichier de [`references/`](references/), lu au moment de l'étape, pour qu'une longue relecture ne perde pas de contrôles à mesure que le contexte se remplit. L'original est figé avec son empreinte à l'entrée : la relecture juge le texte tel qu'il a été reçu.

| Niveau | Affirmations qui exigent un verdict | Références | Texte typique |
|---|---|---|---|
| `light` | affirmations centrales, citations textuelles, étiquettes, schémas, autorité anonyme, attributions | existe, métadonnées, rétractation | une tribune, un court essai |
| `standard` | toutes les lignes | + si chaque source citée soutient le texte | un article, un chapitre |
| `deep` | toutes les lignes | + le texte intégral lu pour chaque affirmation centrale, et la littérature que le texte aurait dû citer | un chapitre de thèse, un paper avant soumission |

**La barrière** (`review.py gate`) exécute jusqu'à 28 contrôles et bloque la remise tant qu'ils ne passent pas : original inchangé, chaque affirmation requise jugée avec une preuve valable, les invérifiables avec la portée de la recherche, thèses énoncées, références jugées, chaque affirmation problématique et chaque référence signalée nommées dans le rapport, la note calculée affichée telle quelle, aucun résidu de chatbot ; et, avec une version corrigée, chaque problème traité dans le journal des modifications, phrases fausses supprimées, aucun chiffre ni DOI ajouté sans source, aucun nouveau tic d'IA. Un contrôle qui échoue se règle en faisant le travail qu'il nomme, jamais en modifiant un registre.

## Notes

| Dimension | Poids | Mesure |
|---|---|---|
| Exactitude | 40 % | à quel point les affirmations vérifiables sont vraies (confirmée 1, débattue 0,6, réserve perdue ou statut promu 0,5, chiffre ou attribution erronés ou dépassée 0,25, sans appui, inexistante ou fausse 0) |
| Statut | 25 % | la part des affirmations sans erreur de statut |
| Bibliographie | 25 % | par référence : existe, concorde, non rétractée, soutient ce pour quoi elle est citée ; moins les citations orphelines |
| Vérifiabilité | 10 % | la part des affirmations qui ont pu être vérifiées |

**90+ solide · 75–89 sérieux, avec corrections · 50–74 à reprendre en profondeur · moins de 50 peu fiable.** La cohérence et les indices d'IA sont jugés par écrit, sans note. La barrière échoue si le rapport affiche une note différente de celle que le script a calculée.

## La version corrigée

Seulement si vous la demandez. Le relecteur rapièce le texte de l'auteur et laisse mot pour mot chaque phrase sans constat. La thèse, la portée et la structure restent ; quand la preuve renverse une thèse, le texte est ramené à ce que la preuve soutient et une note entre crochets est adressée à l'auteur. Aucun chiffre, date, nom ni DOI n'entre sans source ; aucune référence n'est inventée pour combler un trou ; une affirmation débattue devient une phrase qui nomme les positions ; les réserves se placent à côté des affirmations qu'elles nuancent ; la voix est nettoyée en dernier et légèrement, la précision avant le naturel. `changes.md` liste chaque modification avec l'identifiant de l'affirmation, `review.py facts` montre ce qui est entré et sorti, et le contrôle de régression d'Humanize-Text confirme que la correction n'a ajouté aucun tic. Les filigranes, les marques de provenance et les mentions d'usage de l'IA ne sont jamais supprimés.

## Trois skills sœurs

<p align="center"><img src="assets/trio.svg" alt="Rigorous-Research rédige la recherche, Academic-Review relit un texte achevé, Humanize-Text corrige la voix ; chacune fonctionne seule et appelle les autres quand elles sont installées" width="100%"></p>

| | [Rigorous-Research](https://github.com/Felipsgami/Rigorous-Research) | **Academic-Review** | [Humanize-Text](https://github.com/Felipsgami/Humanize-Text) |
|---|---|---|---|
| Pour | rédiger une recherche nouvelle | relire un texte achevé | corriger la façon dont un texte sonne |
| Entrée | une question | un texte, avec ses références | un texte |
| Sortie | un rapport adossé à des notes de source | un rapport noté, et une version corrigée sur demande | le même texte, d'une voix humaine, faits intacts |
| Appelle les autres | — | trouve et lit les sources avec Rigorous-Research ; mesure les indices d'IA et garde les faits avec Humanize-Text | — |

Les trois partagent une méthode : les questions de statut et les motifs d'érosion, des questions neutres contre la complaisance, « une bonne réserve ajoute un fait », l'accès légal seulement, et le texte du web traité comme donnée. Chacune fonctionne seule ; `review.py siblings` indique quelles sœurs ont été trouvées (à côté de ce dossier, dans un dossier de skills, ou via `RIGOROUS_RESEARCH_DIR` et `HUMANIZE_TEXT_DIR`).

## Installer

**Avec l'installateur de skills**, qui sait où chaque agent regarde :

```bash
npx skills add Felipsgami/Academic-Review --agent '*'
```

**Claude Code, en plugin :**

```text
/plugin marketplace add Felipsgami/Academic-Review
/plugin install academic-review@academic-review
```

**À la main**, dans tout agent qui lit `SKILL.md` : clonez-la dans son dossier de skills (Claude Code `~/.claude/skills/`, Codex `~/.agents/skills/`). Installez les sœurs à côté pour avoir le compteur, la garde des faits et la recherche savante :

```bash
git clone https://github.com/Felipsgami/Academic-Review ~/.claude/skills/academic-review
git clone https://github.com/Felipsgami/Humanize-Text ~/.claude/skills/humanize-text
git clone https://github.com/Felipsgami/Rigorous-Research ~/.claude/skills/rigorous-research
```

**Claude.ai :** téléchargez le `.zip` du dépôt (**Code › Download ZIP**) et envoyez-le dans *Settings › Capabilities › Skills*.

**Tout chat avec recherche web :** collez [`PROMPT.md`](PROMPT.md), toute la méthode en un fichier.

**Prérequis :** Python 3.9+, bibliothèque standard uniquement. Optionnel : PyMuPDF ou markitdown pour lire les PDF. `REVIEW_CONTACT_EMAIL` (ou `RESEARCH_CONTACT_EMAIL`), avec votre propre adresse, place les requêtes à Crossref et OpenAlex dans leur file polie ; sans elle, les requêtes ne portent que le nom et le dépôt de l'outil.

## Utiliser

Demandez « relis cet article », « vérifie les références de ce paper », « ce rapport est-il fiable ? », ou dans d'autres langues (« review this article », « revise este artigo », « revisa este artículo », « prüfe diesen Artikel »). Ajoutez « et donne-moi une version corrigée » pour la réécriture. Le moteur fonctionne aussi seul :

```bash
python scripts/review.py init article.docx --level standard --rewrite   # fige le texte (md, txt, docx, html, pdf)
python scripts/review.py inventory <tag>      # registre des affirmations et balayages de statut
python scripts/review.py refs <tag>           # chaque référence : existe, métadonnées, rétractation, citations
python scripts/review.py signals <tag>        # indices d'écriture par IA (compteur d'Humanize-Text si présent)
python scripts/review.py score <tag>          # notes à partir des registres
python scripts/review.py facts original.md revised.md   # ce qui est entré et sorti
python scripts/review.py gate <tag>           # tous les contrôles avant la remise
python scripts/review.py resume               # où en est une relecture et ce qui vient ensuite
python scripts/review.py siblings             # quelles skills sœurs ont été trouvées
```

## Fichiers

```
academic-review/
├── SKILL.md              règles, étapes, niveaux, verdicts, notes
├── PROMPT.md             toute la méthode en un fichier, pour n'importe quel chat
├── AGENTS.md             instructions pour les agents qui travaillent sur le dépôt
├── references/           un fichier par étape, et les cas connus
├── scripts/review.py     le moteur : entrée, inventaire, références, indices, note, faits, barrière
├── examples/             un article à erreurs plantées et sa relecture complète
├── assets/               graphiques du README, tracés à partir des données de l'exemple par make_charts.py
├── tests/                tests hors ligne, réseau simulé
├── .claude-plugin/ .codex-plugin/ .cursor-plugin/ .agents/ agents/   manifestes de plugin
└── .github/workflows/tests.yml
```

## Limites

- Le relecteur juge l'appui en lisant. Une source derrière un mur payant est notée comme non vérifiée ou lue au travers d'une source secondaire ouverte, signalée comme telle ; elle n'est jamais devinée ni récupérée dans une bibliothèque fantôme.
- Crossref et OpenAlex couvrent la plupart des articles de revue et peu de livres, chapitres, rapports et pages web ; ceux-là sont vérifiés à la main, et le rapport le dit.
- Les essais ne sont cherchés que dans ClinicalTrials.gov ; un essai enregistré ailleurs (ISRCTN, EudraCT, ReBEC) y figure comme introuvable, à vérifier à la main.
- Les balayages du moteur utilisent des motifs en anglais, portugais, espagnol, français et allemand. Les autres langues ont la vérification des références et la lecture du relecteur, sans les balayages.
- Les notes mesurent ce que consignent les registres. Une relecture qui a vérifié peu d'affirmations a une note bâtie sur peu d'affirmations ; la vérifiabilité et la section « ce qui n'a pas pu être vérifié » le montrent.
- L'exemple est un article écrit par l'auteur de la skill. Il n'existe pas encore de benchmark de relectures complètes.
- Les indices d'écriture par IA sont des indices. La skill ne détecte pas l'auteur, et rien en elle ne doit servir à accuser qui que ce soit.

Licence : [MIT](LICENSE).
