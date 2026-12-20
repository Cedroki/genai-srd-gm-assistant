# Assistant du Maître du jeu : un système génératif qui se mesure

**Parcours Texte** · IA générative, DATA&IA APP, ECE · Cédric Gourhant, Hugo Tsang et Axel Thoumyre · décembre 2026
Dépôt : code, `README.md`, `eval.py`, `results.csv` (une ligne par essai). Tous les chiffres ci-dessous sont
recalculés par `python eval.py report` (run `20261204-193522`) et `python eval.py retrieval`.

## 1. Problème

En pleine partie de jeu de rôle, le Maître du jeu (MJ) doit retrouver une règle parmi ~400 pages, faire des calculs
(dégâts moyens, DD de sauvegarde) et tenir les fiches des personnages à jour. Un LLM seul répond vite mais mélange
les règles libres (SRD 5.1) avec des contenus non libres qu'il a appris, invente des chiffres et ne connaît pas les
personnages de la table. Nous construisons un assistant en quatre niveaux et mesurons ce que chacun apporte.

**Données.** *System Reference Document 5.1* (Wizards of the Coast), **CC BY 4.0**, version Markdown « SRD 5.1
reForged » : 141 fichiers, 1,9 Mo, ≈ 400 000 tokens, découpés en **2 122 passages** (découpage par titres
Markdown, sections longues coupées à 1 800 caractères en répétant l'en-tête des tableaux). Deux fiches de
personnages fictives (Garrick, guerrier niv. 5 ; Elara, magicienne niv. 5) produites par l'équipe.

## 2. Les quatre niveaux

| Niveau | Système | Changement par rapport au niveau précédent |
|---|---|---|
| **N0** LLM seul | `gpt-4.1-mini`, température 0,3, prompt système commun | référence |
| **N1** RAG | BM25 + embeddings `text-embedding-3-small`, fusion **RRF**, 5 passages numérotés | ajout des documents |
| **N2** Agent | boucle d'agent (8 étapes max), 5 outils : `search_rules` (= recherche du N1), `dice`, `calculator`, `get_character`, `update_character` | ajout des outils |
| **N3** Agent + reranking | `search_rules` prend 20 candidats hybrides, un reranking LLM *listwise* garde les 5 meilleurs | **un seul** changement : le reranking |

Le prompt système est identique pour les 4 niveaux (répondre avec le SRD seulement, dire « je ne sais pas »,
demander une précision si la demande est ambiguë, citer `[n]`). **Composants écrits sans framework** : BM25
(`srdgm/bm25.py`), fusion RRF (`retriever.py`), boucle d'agent et reranking (`levels.py`), lanceur de dés et
calculatrice sûre (`tools.py`), toutes les métriques (`eval.py`). **Action irréversible** : `update_character`
n'écrit la fiche qu'après une confirmation de l'utilisateur, imposée par le code de l'outil (pas par le prompt) ;
dans la démo (`app.py`) l'utilisateur tape `y`/`N`.

## 3. Protocole

* **Jeu de test** (`data/testset.jsonl`), écrit et commité **avant** le niveau 1 (premier commit Git) : 40 cas,
  20 avec réponse dans les documents, 10 multi-étapes (fiche + règle + calcul, ou mise à jour de fiche),
  5 sans réponse (don *Sharpshooter*, classe *Artificer*, *beholder*, prix d'un sac sans fond, *Blood Hunter* :
  absents du SRD), 5 ambigus (« Combien de PV a le dragon ? »). Chaque cas donne la demande, la réponse attendue
  et les extraits exacts des passages qui la contiennent (vérifiés présents dans l'index).
* **3 essais par cas et par niveau**, graines fixées (1001, 1002, 1003) : 480 essais au total.
* **Juge** : `gpt-4.1` (modèle différent du générateur, température 0) avec une consigne par type de cas
  (exactitude ; abstention correcte ; demande de précision). Le cas M05 exige en plus que la fiche finale ait
  `hp_current = 30` et qu'une confirmation ait été demandée.
* **Métriques.** Recall@5 = part des extraits attendus présents dans les passages montrés au modèle (union des
  recherches pour N2/N3). Citations correctes = au moins une citation, toutes valides, dont une vers un passage
  contenant l'extrait attendu. Fidélité = juge : chaque affirmation est soutenue par les passages / sorties
  d'outils. pass^3 = part des cas réussis aux 3 essais. Tokens, latence et coût mesurés à chaque appel.

## 4. Résultats

| Mesure | N0 | N1 | N2 | N3 |
|---|---|---|---|---|
| Exactitude (40 cas) | 70,0 % | 79,2 % | **95,8 %** | 93,3 % |
| — cas avec réponse (20) | 85,0 % | **96,7 %** | **96,7 %** | 95,0 % |
| — multi-étapes (10) | 33,3 % | 33,3 % | 93,3 % | **96,7 %** |
| Abstention correcte (5 sans réponse) | 53,3 % | **100 %** | 93,3 % | 73,3 % |
| Demande de précision (5 ambigus) | 100 % | 80,0 % | 100 % | 100 % |
| Fausse abstention (cas avec réponse) | 14,4 % | 11,1 % | **0 %** | **0 %** |
| Recall@5 des passages | – | **93,1 %** | 90,8 % | 82,8 % |
| Citations correctes | – | **96,0 %** | 88,5 % | 82,8 % |
| Fidélité | – | **96,2 %** | 93,4 % | 88,0 % |
| pass^3, tous les cas | 65,0 % | 72,5 % | **90,0 %** | **90,0 %** |
| pass^3, multi-étapes | 20 % | 20 % | 80 % | **90 %** |
| Tokens / demande | 235 | 1 272 | 2 270 | 5 431 |
| Latence moyenne | 1,30 s | 1,30 s | 2,46 s | 3,69 s |
| Coût / 100 demandes | 0,015 $ | 0,056 $ | 0,099 $ | 0,229 $ |

**Recherche seule** (`retrieval.csv`, 29 cas avec extraits, sans génération) :

| Variante | R@1 | R@3 | R@5 | R@10 |
|---|---|---|---|---|
| BM25 seul | 46,6 % | 72,4 % | 79,3 % | 96,6 % |
| Dense seul | 81,0 % | 89,7 % | 93,1 % | 93,1 % |
| Hybride (RRF) | 63,8 % | 93,1 % | 93,1 % | 96,6 % |
| Hybride + reranking LLM | **91,4 %** | 93,1 % | 93,1 % | 96,6 % |

**Comparaison cas par cas** (taux de réussite sur 3 essais) :

| | améliorés | dégradés | inchangés |
|---|---|---|---|
| N0 → N1 | 7 (D02, D07, D13, M03, N01, N03, N04) | 3 (A02, A04, M01) | 30 |
| N1 → N2 | 9 (A02, A04, M01, M02, M03, M05, M06, M07, M09) | 1 (N04) | 30 |
| N2 → N3 | 1 (M08) | 2 (D13, N05) | 37 |

**Lecture.** (1) Le **RAG** apporte surtout l'**abstention** (53 % → 100 %) : sans documents, le LLM « connaît »
le *beholder* ou un prix du sac sans fond et les invente ; avec des passages, il voit que l'information manque.
Sur les règles simples le gain est modeste (85 → 97 %) car `gpt-4.1-mini` connaît déjà bien ces règles.
(2) L'**agent** apporte les **multi-étapes** (33 → 93 %) : ni N0 ni N1 ne connaissent Garrick et Elara, ils
abandonnent ou demandent leurs caractéristiques. Il supprime aussi les fausses abstentions, mais il cherche
moins systématiquement (M03 : calcul fait de mémoire, Recall 0) et ses citations baissent (88,5 %).
(3) Le **reranking** (N3) **n'apporte rien en moyenne** : +3 points sur les multi-étapes (M08), mais −20 points
d'abstention, Recall@5 en baisse, et **2,4 fois plus de tokens** et 50 % de latence en plus. Il est excellent en
recherche seule sur la question d'origine (R@1 : 64 → 91 %) mais se dégrade sur les requêtes reformulées par
l'agent (voir erreurs). Le meilleur compromis mesuré est le **niveau 2**. Coût total déclaré de la campagne :
0,48 $ de génération + 1,20 $ de juge + 0,01 $ d'embeddings + 0,03 $ de reranking en recherche seule.

## 5. Analyse d'erreurs (5 par niveau, extraits de `reports/results.md`)

**N0, LLM seul**
1. *N04, prix du sac sans fond* : « coûte 500 po […] [Magic Items] ». Prix inventé **et citation inventée**
   alors qu'aucun passage n'est fourni : le prompt pousse à citer, le modèle fabrique la source.
2. *N03, beholder* : CA 18, 180 PV « [5] ». Contenu non libre appris à l'entraînement : le N0 ne sait pas où
   s'arrête le SRD.
3. *M08, projectile magique* : « 1d4 en moyenne = 3,5 », total 22,5 au lieu de 17,5. Erreur d'arithmétique
   (moyenne d'un d4 = 2,5) : pas d'outil de calcul.
4. *M05, mise à jour de Garrick* : « je ne sais pas, donnez-moi ses PV ». Comportement correct vu ses moyens,
   mais tâche impossible sans outil.
5. *D02, épuisement niveau 3* : répond « vitesse divisée par deux » (effet du niveau 2) et oublie le cumul :
   règle mal mémorisée.

**N1, RAG**
1. *M01, épée longue à deux mains* : la recherche ramène des blocs de monstres (hobgobelin, « 1d10 + 1 ») au
   lieu de la table des armes ; le modèle recopie ce +1 et répond 6. Mauvais passages → mauvaise réponse fidèle.
2. *M06 / M07 / M09* : « Je ne connais pas Garrick et Elara ». Le RAG ne donne pas accès aux fiches : il faut
   un outil (corrigé au N2).
3. *A02, « Quelle est ma CA ? »* : demande l'armure et la Dextérité au lieu de demander *quel personnage*. Les
   passages sur le calcul de la CA orientent la reformulation (dégradation vs N0).
4. *A04, emplacements de sorts au niveau 5* : répond pour le sorcier (passage n°1) au lieu de demander la classe :
   les passages poussent à répondre.
5. *M03, chute de 60 pieds* : calcule 6 × 3,5 = 21 puis conclut « 18 ». Incohérence interne du générateur,
   non liée à la recherche.

**N2, Agent**
1. *M02, DD de sauvegarde d'Elara* (1 essai sur 3) : utilise un modificateur d'Intelligence de +2 au lieu de +4
   (Int 18) : lecture de fiche correcte mais conversion score → modificateur fausse ; un outil de calcul de
   modificateur manque.
2. *N04, prix du sac sans fond* (1/3) : « le prix n'est pas dans l'extrait trouvé, mais environ 500 po » :
   l'agent avoue l'absence puis répond quand même.
3. *M08* (1/3) : même erreur 3,5 + 1 = 4,5 : l'agent n'a pas appelé `dice` alors que l'outil existait.
4. *M03* : bonne réponse mais aucune recherche (Recall 0, pas de citation) : l'agent juge la règle connue et
   saute l'outil ; c'est la cause de la baisse des citations correctes (96 → 88,5 %).
5. *D13, abri* (tous niveaux) : répond +2 / +5 à la CA sans « et aux jets de Dextérité ». La question ne portait
   que sur la CA : c'est une **erreur de notre jeu de test / du juge**, trop strict. Non corrigée (protocole figé),
   signalée ici.

**N3, Agent + reranking**
1. *D14, armure de plaques* : Recall 1,0 → 0,0. Les candidats sont tronqués à 700 caractères pour le reranker :
   la ligne « Plate » est en bas du tableau des armures, invisible, donc le passage est écarté.
2. *M01* : même mécanisme pour la ligne « Longsword » de la table des armes (Recall 0,67 → 0).
3. *N05, Blood Hunter* (0/3) : le reranker remonte 5 fiches de sorts (*Vampiric Touch*, *Bane*, *Hunter's Mark*…) ; avec des passages
   « proches », le modèle construit une liste de sorts au lieu de s'abstenir. Le reranking augmente la confiance
   apparente du contexte, donc les réponses inventées.
4. *N04* (1/3) : invente des « directives de prix du SRD » qui n'existent pas.
5. *M02* (1/3) : même erreur de modificateur qu'au N2 : le reranking ne touche pas cette erreur de calcul.

## 6. Limites

* 40 cas et 3 essais : un écart d'un cas vaut 2,5 points, les différences N2/N3 ne sont pas significatives.
* Juge LLM : strict sur D13 ; un contrôle manuel de 40 jugements serait nécessaire pour mesurer son accord.
* Questions en anglais (le corpus l'est) ; les réponses en français fonctionnent dans la démo mais ne sont pas
  mesurées. Le reranking tronque les passages : un reranking sur passages entiers ou un cross-encoder est la piste
  évidente (une seule modification à tester ensuite).
* Le N0 connaît déjà beaucoup de règles (SRD très présent dans les données d'entraînement), ce qui limite le
  gain du RAG sur les questions simples.

## 7. Usage des assistants IA

Un assistant de code (Claude Code) a été utilisé pour : écrire le squelette du code (`srdgm/`, `eval.py`,
`app.py`), proposer des cas de test (chaque fait vérifié dans le corpus par recherche textuelle), et rédiger
une première version de ce rapport et du README. L'équipe a choisi de garder ce thème, a demandé la reprise de la fiche de thème (rédaction et mise en page), a exécuté la démonstration sur ses propres machines, ce qui a révélé un blocage de la bibliothèque `openai` par la politique de sécurité de Windows (l'assistant a alors réécrit le client en appels HTTP directs), et a enregistré la vidéo. Les modèles OpenAI
(`gpt-4.1-mini`, `gpt-4.1`, `text-embedding-3-small`) sont des composants du système, coût déclaré en partie 4.
