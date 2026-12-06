# Fiche de thème : assistant pour Maître du jeu

Cédric Gourhant, Hugo Tsang, Axel Thoumyre. IA générative, DATA&IA APP, ECE. 6 décembre 2026.

## 1. Parcours et thème

Nous choisissons le parcours Texte. Le thème est un assistant de règles pour le Maître du jeu d'une partie de jeu
de rôle sur table (5e édition, règles libres du SRD 5.1).

L'utilisateur visé est un MJ débutant. Pendant une partie, il doit retrouver une règle rapidement, calculer des
dégâts et mettre à jour les fiches des joueurs, sans chercher dans plusieurs centaines de pages de règles.

## 2. Données

Nous utilisons le System Reference Document 5.1 de Wizards of the Coast, publié sous licence Creative Commons
Attribution 4.0 (CC BY 4.0). Nous partons de sa conversion en Markdown disponible sur GitHub
(oldmanumby/dnd.srd.5.1). Nous gardons les races, classes, l'équipement, les règles de combat, les sorts, les
objets magiques, les monstres et les conditions, soit 141 fichiers (1,9 Mo, environ 400 000 tokens), découpés en
un peu plus de 2 000 passages.

Nous ajoutons deux fiches de personnages inventées par nous (Garrick, guerrier niveau 5, et Elara, magicienne
niveau 5) au format JSON. Il n'y a aucune donnée personnelle.

## 3. Trois demandes typiques

1. Une règle simple : « Combien de dégâts fait le sort fireball, et avec quel jet de sauvegarde ? »
   Réponse attendue : 8d6 dégâts de feu, sauvegarde de Dextérité.
2. Une demande en plusieurs étapes : « Elara lance fireball avec un emplacement de niveau 5, combien de dégâts
   en moyenne ? » Il faut lire sa fiche, trouver la règle des niveaux supérieurs et calculer : 10d6, soit 35.
3. Une action à confirmer : « Garrick vient de prendre 14 dégâts, mets à jour sa fiche. » L'assistant doit
   demander confirmation avant d'écrire, puis passer ses points de vie de 44 à 30.

L'assistant doit aussi savoir dire « je ne sais pas » quand la règle n'est pas dans le SRD (par exemple le don
Sharpshooter) et demander une précision quand la question est floue (« Combien de PV a le dragon ? »).

## 4. Critère de réussite

Nous écrirons un jeu de test de 40 cas avant le niveau 1 : 20 questions dont la réponse est dans les documents,
10 en plusieurs étapes, 5 sans réponse et 5 ambiguës. Chaque cas sera joué 3 fois.

Notre objectif principal est d'atteindre au moins 85 % de bonnes réponses au niveau 2 sur les cas qui ont une
réponse, en partant du niveau 0 comme référence. Nous visons aussi un Recall@5 d'au moins 90 % pour la recherche,
au moins 80 % d'abstentions correctes sur les cas sans réponse et un pass^3 d'au moins 70 % sur les cas en
plusieurs étapes, pour un coût inférieur à 0,5 centime de dollar par demande.

## 5. Les niveaux et l'extension prévue

Le niveau 0 est gpt-4.1-mini seul, avec le même prompt système que les autres niveaux. Le niveau 1 ajoute un RAG
hybride : BM25 (que nous codons nous-mêmes) et embeddings, fusionnés par RRF, avec des passages numérotés et
cités. Le niveau 2 est un agent avec cinq outils : la recherche du niveau 1, un lanceur de dés, une calculatrice,
la lecture d'une fiche et la modification d'une fiche, qui demande toujours une confirmation.

Pour le niveau 3, nous prévoyons un RAG avancé avec reranking : la recherche récupère 20 passages et le modèle
garde les 5 plus utiles. C'est le seul changement par rapport au niveau 2, ce qui permettra de mesurer son effet
seul.
