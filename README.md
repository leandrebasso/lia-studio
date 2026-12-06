# LIA Studio

Un studio de musique simple dans le navigateur, inspiré de l'allure de Cubase :
fond anthracite, pistes colorées, transport, éditeur de notes. Gratuit, sans
compte, installable et utilisable hors ligne.

**En ligne :** https://leandrebasso.github.io/lia-studio/

## Ce qu'on peut faire

- Programmer une batterie (grosse caisse, caisse claire, charleston, clap) sur 16 pas.
- Écrire une basse, une nappe et un lead dans l'éditeur de notes.
- Régler le tempo, le swing, le volume de chaque piste, les mute et solo.
- Charger quatre exemples : House, Synthwave, Lo-fi, Nappe seule.
- Exporter le morceau en fichier WAV.
- Retrouver son travail à la réouverture : sauvegarde automatique dans le navigateur.

## Commandes

| Action | Comment |
|---|---|
| Lecture / arrêt | Bouton triangle, ou barre d'espace |
| Poser un son | Cliquer une case de la grille |
| Écrire une note | Cliquer l'en-tête Basse, Nappe ou Lead, puis une case de l'éditeur |
| Changer de piste | Cliquer son nom à gauche |
| Muet / solo | Boutons M et S de la piste |
| Exemple | Menu « Exemple » dans la barre de transport |
| Fichier audio | Bouton « Export WAV » |

## Installation

- **iPhone / iPad :** ouvrir le lien dans Safari, Partager, « Sur l'écran d'accueil ».
- **Android / Chrome :** ouvrir le lien, puis « Installer l'application ».
- **Ordinateur :** icône d'installation dans la barre d'adresse.

Une fois installée, l'application fonctionne sans connexion.

## Fichiers

- `index.html` — l'application entière (HTML, CSS, JavaScript, sons synthétisés).
- `manifest.webmanifest`, `sw.js` — installation et cache hors ligne.
- `icon.svg`, `icon-192.png`, `icon-512.png` — icônes.

Le script `generer_studio.py` livré avec le projet régénère tous ces fichiers.

## Technique

Les sons sont synthétisés à la volée avec la Web Audio API : aucun échantillon
n'est téléchargé, la page reste légère. Le séquenceur utilise une horloge à
avance (lookahead) pour rester régulier, et l'export WAV passe par un rendu
hors ligne du même moteur audio.
