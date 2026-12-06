# Architecture du package `srdgm`

Vue d'ensemble des modules et de leurs responsabilités. Tous les niveaux (0 à 3) partagent le même modèle,
la même température et le même prompt système (`config.py`) : seule la couche située entre la question et le
modèle change.

## Modules

| Module | Rôle | Appels API |
|---|---|---|
| `config.py` | Chemins, modèles, température, `TOP_K`, `RERANK_POOL`, prix par million de tokens, prompt système | non |
| `llm.py` | Enveloppe fine autour d'OpenAI : `chat`, `embed`, `Usage` (tokens, coût, nombre d'appels), `Timer` | oui |
| `text.py` | `normalize` et `tokenize` (minuscules, retrait du Markdown, stopwords, pluriels simples) | non |
| `bm25.py` | BM25 Okapi écrit à la main, index inversé (`scores`, `search`) | non |
| `ingest.py` | Découpage du corpus par titres Markdown (≤ 1800 caractères), embeddings, écriture de `cache/index` | oui |
| `retriever.py` | Recherche `bm25`, `dense` ou `hybrid` (fusion RRF, `k = 60`), singleton `get_retriever()` | oui (requête) |
| `tools.py` | Outils de l'agent : `dice`, `calculator`, `CharacterStore`, schémas `TOOL_SCHEMAS` | non |
| `levels.py` | Niveaux 0 à 3 : modèle seul, RAG, agent outillé, agent + reranking | oui |

## Flux de données

```
data/corpus/*.md --ingest--> cache/index/{chunks.jsonl, embeddings.npy}
                                        |
question --> Retriever (BM25 + dense --> RRF) --> 5 passages numérotés --> LLM --> réponse + citations
                                        |
                  niveau 2/3 : boucle d'agent <--> tools.py (recherche, dés, calculatrice, fiches)
                  niveau 3   : 20 candidats --> reranking LLM --> 5 meilleurs
```

## Points d'attention

* **Fiches de personnages** : `CharacterStore.update` n'écrit rien sans que la fonction `confirm` renvoie `True`.
  Seuls `hp_current`, `gold`, `exhaustion` et `conditions` sont modifiables, et les PV sont bornés à `hp_max`.
* **Calculatrice** : évaluation via l'AST Python, sans noms ni appels de fonctions.
* **Coût** : chaque appel passe par `llm.py`, qui cumule tokens et dollars dans un objet `Usage`.
* **Index** : `Retriever` lève une erreur claire si `python -m srdgm.ingest` n'a pas été lancé.

## Tests

Les tests de `tests/` ne font aucun appel API : ils couvrent `text.py`, `bm25.py` et `tools.py`.

```bash
pip install -r requirements-dev.txt
python -m pytest
```
