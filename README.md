# TPE : Obésité, génotype et modes de vie

Site statique modernisé à partir d'un TPE de Première S (année 2003), initialement hébergé sur `perso.wanadoo.fr/wakaziva/survenue/`.

## Problématique

Y a-t-il un lien entre la survenue actuelle de l'obésité et le mode de vie occidental ?

## Structure

| Page | Contenu |
|------|---------|
| `index.html` | Accueil, présentation et navigation |
| `introduction.html` | Introduction et citation d'Arnaud Basdevant |
| `definition.html` | I. Qu'est-ce que l'obésité ? (définition, IMC, formule de Lorentz, traitements) |
| `genetique.html` | II. Les facteurs génétiques (expérience de Bouchard, leptine, gènes) |
| `modes-de-vie.html` | III. Obésité et modes de vie (12 facteurs environnementaux étudiés) |
| `conclusion.html` | Conclusion |
| `archive/` | Version originale 2003 (fichiers `.htm` inchangés, accessibles via le lien « Version originale (2003) » dans le pied de page) |

## Déploiement sur GitHub Pages

1. Créer un dépôt GitHub (ex. `survenue`).
2. Pousser le contenu de ce dossier à la racine du dépôt (ou dans `/docs`).
3. Dans les paramètres du dépôt : **Settings → Pages → Source** → choisir la branche `main` et le dossier racine (ou `/docs`).
4. Le site sera disponible à `https://<utilisateur>.github.io/<dépôt>/`.

## Changements par rapport à la version originale (2003)

- HTML 4.01 avec tableaux → HTML5 sémantique (`<header>`, `<nav>`, `<main>`, `<article>`, `<footer>`)
- Mise en page par tableaux → CSS moderne (flexbox, grid, responsive)
- Encodage ISO-8859-1 / entités HTML → UTF-8
- Scripts de statistiques morts (Xiti, ovnet) supprimés
- Références `wanadoo.fr` mises à jour
- Liens `.htm` → `.html`
- Typographie et lisibilité améliorées (polices système, blocs de formules, citations en évidence)
