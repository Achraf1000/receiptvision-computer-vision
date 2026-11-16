# Données

Ne pas committer les images ni les archives du dataset.

## Dataset principal : SROIE

Source : https://huggingface.co/datasets/jsdnrs/ICDAR2019-SROIE
Documentation : https://github.com/jsdnrs/ICDAR2019-SROIE

Après téléchargement local, organiser les fichiers selon la structure réelle fournie par le dataset, puis documenter ici la correspondance exacte entre les dossiers, les annotations et les partitions.

Structure locale proposée (à adapter au format téléchargé) :

```text
data/
├── raw/
│   └── sroie/              # images + annotations originales
├── processed/
│   ├── crops/              # crops de mots générés depuis les polygones
│   └── manifests/          # listes d'images et partitions
└── external/               # éventuels échantillons additionnels autorisés
```

Conserver les partitions officielles lorsqu'elles existent. Sinon, créer les partitions au niveau du ticket, avec une graine fixe et un fichier manifest versionné. Ne jamais répartir les crops d'un même ticket sur plusieurs partitions.

## Contrôles à effectuer

- Vérifier le nombre d'images réellement téléchargées.
- Vérifier le nombre d'annotations valides et le format des polygones.
- Vérifier l'encodage, les champs clés et la correspondance image/annotation.
- Noter les éventuels fichiers manquants ou annotations incorrectes.
- Consulter la licence de la version réellement téléchargée et citer les auteurs.
