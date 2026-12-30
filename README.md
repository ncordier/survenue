# TPE : Obésité, génotype et modes de vie

Site statique créé à partir d'un TPE de Première S réalisé en 2003, initialement hébergé sur `perso.wanadoo.fr/wakaziva/survenue/`.

**Site en ligne :** [ncordier.github.io/survenue](https://ncordier.github.io/survenue/)

Les pages scientifiques ont fait l'objet d'une actualisation documentaire en décembre 2026, avec des sources citées dans chaque page. Cette actualisation ne remplace pas un avis médical et ne constitue pas une validation clinique par un professionnel de santé. Le texte scolaire original reste disponible dans `archive/`.

## Problématique initiale

Y a-t-il un lien entre la survenue actuelle de l'obésité et le mode de vie occidental ?

## Structure

| Fichier | Contenu |
|---------|---------|
| `index.html` | Accueil, présentation et navigation |
| `introduction.html` | Contexte actuel et problématique du projet |
| `definition.html` | Définition, IMC, conséquences possibles et prise en charge |
| `genetique.html` | Prédisposition polygénique, formes rares et expérience de Bouchard |
| `modes-de-vie.html` | Alimentation, portions, activité physique, sédentarité, marketing et sommeil |
| `conclusion.html` | Synthèse multifactorielle et non stigmatisante |
| `carnet-de-bord.html` | Version HTML liée du carnet scolaire, dont la publication publique a été confirmée |
| `carnet-de-bord.md` | Source Markdown historique du carnet de bord |
| `archive/` | Version originale 2003, avec corrections techniques limitées |
| `scripts/` | Vérifications locales, des liens et de l'accessibilité |
| `.github/workflows/` | Contrôles continus et vérification planifiée des liens externes |

## Déploiement

GitHub Pages publie la branche `main` depuis la racine du dépôt. Après fusion d'une modification, la configuration **Settings → Pages → Source** reste : branche `main`, dossier `/ (root)`.

## Vérifications locales

### HTML, structure et liens internes

```bash
python3 scripts/check_site.py
npx --yes html-validate@9.7.1 "*.html"
```

Le script Python vérifie notamment les références locales, les fragments, les identifiants, les images, les liens d'évitement et l'usage de ressources HTTP non sécurisées.

### Liens externes

Avec `curl` et un accès réseau :

```bash
python3 scripts/check_external_links.py
```

Les réponses 400, 401, 403 et 429 produisent un avertissement à vérifier manuellement, car elles peuvent résulter d'une protection anti-robot. Les autres erreurs font échouer le contrôle. Ce contrôle s'exécute aussi chaque mois et manuellement via `.github/workflows/external-links.yml`.

### Accessibilité avec axe-core

Installer les outils temporaires hors du dépôt :

```bash
npm install --prefix /tmp/survenue-checks --no-audit --no-fund playwright@1.51.1 axe-core@4.10.3
/tmp/survenue-checks/node_modules/.bin/playwright install --with-deps chromium
```

Dans un premier terminal, démarrer le serveur uniquement sur l'interface locale :

```bash
python3 -m http.server 8000 --bind 127.0.0.1
```

Dans un second terminal :

```bash
NODE_PATH=/tmp/survenue-checks/node_modules node scripts/check_accessibility.cjs
```

Les sept pages modernisées sont testées aux formats ordinateur et mobile. L'archive historique, qui conserve du HTML ancien, n'est pas incluse dans le contrôle axe-core. Le workflow `.github/workflows/site-checks.yml` exécute ces tests ainsi que la validation HTML et les liens internes à chaque push et chaque pull request.

## Changements par rapport à la version originale

- HTML 4.01 avec tableaux → HTML5 sémantique et CSS responsive.
- Encodage ISO-8859-1 / entités HTML → UTF-8 pour les pages modernisées.
- Contenu scientifique actualisé en décembre 2026 avec références cliquables et limites des études explicitées.
- Correction du résultat de Ludwig et al. (2001) : +0,24 kg/m² d'IMC et rapport des cotes (« odds ratio ») d'obésité de 1,60, et non +60 % pour les deux mesures.
- Scripts de statistiques et traceurs Xiti/Ovnet supprimés, y compris dans l'archive publiée.
- Carnet de bord publié en HTML et lié depuis l'accueil et les pieds de page.
- Archive conservée à titre documentaire avec corrections limitées d'encodage, de liens et de suppression des traceurs ; elle n'est donc pas présentée comme inchangée octet par octet.
