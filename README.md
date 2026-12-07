# Introduktion til Bioinformatik

En dansk introduktion til klinisk bioinformatik. Åbn Bento-filen i en browser for at vise eller redigere præsentationen.

## Byg præsentationen

Kør fra projektmappen med Python 3.9 eller nyere.

```sh
python3 src/build_deck.py
```

Bygget skriver `output/Introduktion-til-klinisk-bioinformatik.bento.html`. Det bruger Python-standardbiblioteket og filerne i `src/`. Bento-runtime, skrifttyper og licenser følger med i HTML-filen, som kan åbnes offline. En eksisterende fil i `output/` er ikke nødvendig.

`src/deck.json` er kilden til præsentationens slides, talernoter, animationstilstande og navigation. `src/bento-shell.html` indeholder den medfølgende Bento-runtime.

## Gem ændringer fra Bento

Gem først den redigerede præsentation som en lokal Bento-fil. Importér den derefter, og kør buildet igen.

```sh
python3 src/build_deck.py --import-bento "min-redigerede-praesentation.bento.html"
python3 src/build_deck.py
```

Importen opdaterer `src/deck.json`. Commit den fil sammen med eventuelle ændringer i projektets CSS eller tastaturnavigation. `output/` kan genskabes fra kildefilerne.

## Pull requests og udgivelser

Opret en arbejdsbranch fra `master`, og åbn en pull request mod `master`. GitHub Actions bygger og tester præsentationen i jobbet `bento-ci`. Når kontrollen er grøn, kan pull requesten squash-merges. Repoets regler ligger i `.github/master-ruleset.json`.

Opret et tag med formatet `YYYY-MM-DD`, fx `2026-12-07`, på det commit i `master`, der svarer til det afholdte oplæg. Push tagget for at oprette et kladde-release med `introduktion-til-bioinformatik.bento.html` vedhæftet.

Åbn kladden under **Releases** på GitHub. Tilføj fx arrangement og sted i release notes, og vælg **Publish release**, når kladden er klar.
