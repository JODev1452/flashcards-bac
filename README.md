
# Flashcards Bac D

Mini-application web locale en Python pour créer des fiches de révision, extraire des définitions simples depuis un cours (`.txt` ou `.pdf`) et réviser par matière.

## Fonctionnalités

- **Révision interactive** : filtrage par matière (ou toutes matières), affichage de la réponse à la demande et passage à la carte suivante.
- **Import de leçon (`.txt` ou `.pdf`)** : extraction automatique des lignes suivant le format `Notion : définition`.
- **Ajout manuel** : création d'une fiche (matière, question/notion, réponse) directement depuis l'interface.
- **Sauvegarde locale** : les fiches sont enregistrées dans `mes_fiches.csv` (avec deux cartes d'exemple créées au premier lancement si le fichier n'existe pas).

## Installation

Dans le dossier du projet, installe les dépendances nécessaires :

```bash
pip install streamlit pandas pypdf