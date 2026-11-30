# ohtuvarasto26

[![CI](https://github.com/antonoil/ohtuvarasto26/actions/workflows/main.yml/badge.svg)](https://github.com/antonoil/ohtuvarasto26/actions/workflows/main.yml)
[![codecov](https://codecov.io/github/antonoil/ohtuvarasto26/graph/badge.svg?token=TALUN36INI)](https://codecov.io/github/antonoil/ohtuvarasto26)

## Varastosovellus

Käynnistä Flask-käyttöliittymä komennolla:

```sh
uv run flask --app src.app run --debug
```

Käyttöliittymässä voi luoda useita nimettyjä varastoja, tarkastella niiden
saldoja, lisätä ja poistaa tavaraa sekä asettaa saldon suoraan. Varastot
säilyvät sovelluksen muistissa käynnissäolon ajan.

Testit suoritetaan komennolla `uv run pytest`.
