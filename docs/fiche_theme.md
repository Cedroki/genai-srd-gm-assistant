# Fiche de thème — « Assistant du Maître du jeu » (SRD 5.1)

**Parcours :** Texte (LLM, RAG, agent) · **Équipe :** Cédric Gourhant, Hugo Tsang, Axel Thoumyre · **Date :** 6 décembre 2026

## Thème et utilisateur visé
Un assistant de règles pour le Maître du jeu (MJ) d'une partie de jeu de rôle sur table (5e édition, règles libres SRD 5.1).
Utilisateur visé : un MJ débutant qui, en pleine partie, doit retrouver vite une règle, calculer des dégâts et tenir à jour
les fiches des personnages, sans ouvrir 400 pages de règles.

## Données
| Élément | Détail |
|---|---|
| Source | *System Reference Document 5.1*, Wizards of the Coast, version Markdown « SRD 5.1 reForged » (github.com/oldmanumby/dnd.srd.5.1, commit `cecde94`) |
| Licence | **Creative Commons Attribution 4.0 (CC BY 4.0)**, attribution dans `data/corpus/Legal.md` |
| Taille | 141 fichiers Markdown, 1,9 Mo, ≈ 400 000 tokens → 2 122 passages (races, classes, équipement, combat, sorts, objets magiques, monstres, conditions) |
| Données produites par l'équipe | 2 fiches de personnages fictifs (Garrick, guerrier niv. 5 ; Elara, magicienne niv. 5) en JSON, aucune donnée personnelle |

## Trois demandes typiques
1. **Règle simple** : « Combien de dégâts inflige *fireball* et quel jet de sauvegarde ? » → 8d6 feu, sauvegarde de Dextérité.
2. **Multi-étapes** : « Elara lance *fireball* avec un emplacement de niveau 5 : dégâts moyens ? » → fiche + règle de montée en niveau + calcul : 10d6 = 35.
3. **Action avec confirmation** : « Garrick vient de prendre 14 dégâts, mets sa fiche à jour. » → lecture de la fiche, confirmation de l'utilisateur, PV 44 → 30.

Et deux comportements attendus : répondre « je ne sais pas » pour ce qui n'est pas dans le SRD (ex. le don *Sharpshooter*),
demander une précision si la question est ambiguë (« Combien de PV a le dragon ? »).

## Critères de réussite visés (chiffrés)
Sur le jeu de test de 40 cas (20 avec réponse, 10 multi-étapes, 5 sans réponse, 5 ambigus), 3 essais par cas :

- exactitude ≥ **85 %** sur les cas avec réponse au niveau 2 (contre le niveau 0 comme référence) ;
- **Recall@5 ≥ 90 %** des passages attendus (niveau 1) ;
- abstention correcte ≥ **80 %** sur les cas sans réponse ;
- réussite des tâches multi-étapes **pass^3 ≥ 70 %** au niveau 2 ;
- coût < 0,5 centime de dollar par demande.

## Les quatre niveaux
- **N0** : `gpt-4.1-mini` seul, même prompt système, sans documents ni outils.
- **N1** : RAG hybride (BM25 écrit à la main + embeddings `text-embedding-3-small`, fusion RRF écrite à la main), 5 passages numérotés, citations, droit de dire « je ne sais pas ».
- **N2** : agent outillé (boucle d'agent écrite à la main) avec 5 outils : recherche du N1, dés, calculatrice, lecture de fiche, modification de fiche **avec confirmation**.
- **N3 (extension envisagée)** : **RAG avancé par reranking** — l'outil de recherche récupère 20 candidats puis un reranking LLM listwise garde les 5 meilleurs. Un seul changement par rapport au N2.
