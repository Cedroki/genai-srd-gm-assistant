# Assistant du Maître du jeu — un système génératif qui se mesure

Projet IA générative (DATA&IA APP, ECE, 2026) — **parcours Texte**.
Un assistant de règles pour MJ de jeu de rôle (règles libres **SRD 5.1**, CC BY 4.0), construit en quatre niveaux
mesurés avec le même protocole :

| Niveau | Système | Ce qui change |
|---|---|---|
| 0 | `gpt-4.1-mini` seul | référence : même modèle, même prompt système, sans documents ni outils |
| 1 | RAG hybride | BM25 (écrit à la main) + embeddings, fusion RRF (écrite à la main), 5 passages numérotés, citations, « je ne sais pas » |
| 2 | Agent outillé | boucle d'agent écrite à la main, 5 outils (recherche N1, dés, calculatrice, lire / **modifier une fiche avec confirmation**) |
| 3 | Agent + reranking | un seul changement : la recherche prend 20 candidats et un reranking LLM garde les 5 meilleurs |

Rapport : [`docs/rapport.md`](docs/rapport.md) · Fiche de thème : [`docs/fiche_theme.md`](docs/fiche_theme.md) ·
Chiffres : [`reports/results.md`](reports/results.md) (généré par `eval.py`).
Architecture du package : [`docs/architecture.md`](docs/architecture.md).

## Prérequis

* Python 3.10 ou plus récent (le code utilise la syntaxe `X | None`).
* Une clé API OpenAI (`OPENAI_API_KEY`) pour l'indexation, l'évaluation et la démo.

## Tout relancer

```bash
python -m venv .venv
.venv\Scripts\activate            # Linux/macOS : source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env            # puis mettre sa clé OPENAI_API_KEY dans .env

python -m srdgm.ingest            # découpage + embeddings -> cache/index (≈ 0,01 $)
python eval.py retrieval          # Recall@k des variantes de recherche -> retrieval.csv
python eval.py run --trials 3     # 40 cas x 4 niveaux x 3 essais -> results.csv + outputs/raw_<run>.jsonl
python eval.py report             # recalcule tous les tableaux du rapport -> reports/results.md
python app.py --level 3           # démo interactive (/level N pour changer de niveau)
```

Aucun GPU n'est nécessaire. Le coût de l'API est mesuré à chaque appel et déclaré dans `reports/results.md`.

## Exemple d'utilisation

```text
$ python app.py --level 1
> Quel est le niveau du sort Boule de feu ?
Boule de feu est un sort de niveau 3 [1]. ...
> /level 2
> Combien de dégâts moyens fait 8d6 ?
```

Les niveaux 2 et 3 peuvent aussi lire une fiche (`Garrick`, `Elara`) ou la modifier après confirmation.

## Tests

Les tests unitaires n'appellent pas l'API OpenAI :

```bash
pip install -r requirements-dev.txt
python -m pytest
```

## Dépannage

| Message | Cause | Solution |
|---|---|---|
| `OPENAI_API_KEY missing` | fichier `.env` absent | copier `.env.example` vers `.env` et renseigner la clé |
| `Index missing: run python -m srdgm.ingest first` | index non construit | lancer `python -m srdgm.ingest` |

## Organisation

```
data/corpus/        SRD 5.1 en Markdown (CC BY 4.0, voir Legal.md)
data/characters/    fiches JSON de Garrick et Elara (fictives)
data/testset.jsonl  40 cas écrits avant le niveau 1 (20 avec réponse, 10 multi-étapes, 5 sans réponse, 5 ambigus)
srdgm/config.py     modèle, température, prompt système communs à tous les niveaux
srdgm/ingest.py     découpage par titres Markdown + embeddings
srdgm/bm25.py       BM25 sans framework
srdgm/retriever.py  recherche dense, hybride, fusion RRF sans framework
srdgm/tools.py      outils de l'agent (dés, calculatrice, fiches avec confirmation)
srdgm/levels.py     niveaux 0 à 3, boucle d'agent, reranking
eval.py             protocole d'évaluation (juge LLM gpt-4.1, Recall@k, citations, fidélité, pass^3, coût)
results.csv         une ligne par essai (run, date, graine, niveau, cas, métriques, réponse)
app.py              démo en ligne de commande
```

## Protocole (résumé)

* Jeu de test et graines (`1001, 1002, 1003`) fixés avant le niveau 1 (voir l'historique Git : premier commit).
* Même modèle générateur (`gpt-4.1-mini`, température 0,3), même prompt système pour les 4 niveaux.
* Juge : `gpt-4.1` (modèle différent, température 0), consignes par type de cas dans `eval.py`.
* Les fiches de personnages sont copiées dans un dossier temporaire à chaque essai ; la confirmation est
  acceptée automatiquement pendant l'évaluation et journalisée (`confirm_asked`).

## Licence des données

Ce travail inclut du contenu du *System Reference Document 5.1* de Wizards of the Coast LLC, disponible sur
https://dnd.wizards.com/resources/systems-reference-document, sous licence Creative Commons Attribution 4.0
International (https://creativecommons.org/licenses/by/4.0/legalcode). Conversion Markdown : projet
« SRD 5.1 reForged » (github.com/oldmanumby/dnd.srd.5.1).
