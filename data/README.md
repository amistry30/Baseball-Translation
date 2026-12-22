# Phrase library

`phrases.csv` holds every staff phrase, `responses.csv` the player answers, and
`body_parts.csv` the body-part buttons. The translations, pronunciation guides, and
slang notes were drafted with AI help from published sources. **No native speaker,
interpreter, or medical professional has reviewed them yet**, so every
translation is marked `pending`.

## Add or edit a phrase

1. Open `phrases.csv` in a text editor. If you use Excel or Google Sheets, save
   it as **CSV UTF-8**, or accents such as ¿ and ñ will break.
2. Add a row with the next unused ID, such as `DB184`.
3. Put double quotes around any text that contains a comma.
4. Check your work: `python -m modules.phrase_manager`

## Columns

| Column | What goes in it |
| --- | --- |
| `phrase_id` | A unique ID, such as `DB001` |
| `english`, `spanish` | The phrase. The Spanish is neutral Latin American |
| `pronunciation` | The guide for English speakers, described below |
| `category`, `situation` | Where the phrase belongs. The category must be in the list in `modules/validation.py` |
| `answer_with` | How the player answers: blank for words, `pain` for the pain scale, `body` for body parts |
| `region` | `General Latin American`, or the places where the slang is used, separated by `; ` |
| `slang` | An optional regional or colloquial term, or a full alternative phrase |
| `slang_explanation` | What the slang means and when to use it |
| `slang_register` | `neutral`, `informal`, `potentially offensive`, or `vulgar` |
| `verified` | `pending`, `ai`, or `verified` |
| `reviewed_by` | The person who reviewed the phrase. Required for `verified` |
| `is_medical` | `true` or `false`. Always `true` in the two medical categories |

`slang_register` and `reviewed_by` are additions to the original plan. The first
records whether a term suits a professional setting. The second means a phrase
can't be marked verified without naming who checked it.

## Player answers

In `responses.csv`, `group` decides where an answer appears:

- `basic`: always shown first, such as "Sí"
- `common`: always shown under "Más respuestas"
- `situation`: shown only when the staff phrase has the same `situation`

A mistake in `responses.csv` or `body_parts.csv` stops Player Mode with a message
that names the row, because a missing answer could otherwise go unnoticed.

## Related searches

`synonyms.csv` connects a search word to other phrases. For example, `heater` also
finds "fastball". List several searches in `also_search`, separated by `; `. A test
checks that every search word leads to at least one phrase.

## Pronunciation guide

- Syllables are joined with hyphens, and the stressed one is in capitals.
- Vowels: `ah` as in father, `eh` as in met, `ee` as in see, `oh` as in go,
  `oo` as in food.
- `rr` is a rolled r. `ow` sounds like "now", and `ahy` sounds like "eye".
- The guide follows Latin American pronunciation. Caribbean speakers often soften
  or drop an s at the end of a syllable.

## Sources consulted

- [Insinga's Spanish-English Baseball Dictionary](https://www.baseball-reference.com/friv/dictionary.shtml): baseball terms
- [SABR Spanish style guide](https://sabr.org/about/guia-de-estilo-de-escritura-sabr-style-guide-spanish): baseball terms
- [Fundéu baseball recommendations](https://ensegundos.do/2016/10/19/temporada-de-beisbol-claves-de-redaccion): pícher, cácher, roletazo
- [Real Academia Española on guagua](https://www.rae.es/tdhle/guagua) and [Speaking Latino on bus](https://www.speakinglatino.com/bus-in-spanish/)
- [Acento on Dominican baseball language](https://acento.com.do/cultura/a-proposito-de-la-lengua-del-beisbol-en-la-republica-dominicana-9588354.html) and [Remezcla on baseball slang](https://remezcla.com/lists/sports/baseball-slang-latin-america/): botar la bola
- [FluentU on Dominican slang](https://www.fluentu.com/blog/spanish/dominican-slang/): zafacón, nítido, tíguere, pana
- [BaseLang on Venezuelan slang](https://baselang.com/blog/vocabulary/venezuelan-slang/): chévere, chamo, pana
- [BaseLang on words for banana](https://baselang.com/blog/vocabulary/banana-in-spanish/): guineo, cambur
- [Welcome to Puerto Rico](https://www.topuertorico.org/culture/puerto-rican-phrases.shtml): wepa, brutal, zafacón
- [StoryLearning on Cuban slang](https://storylearning.com/learn/spanish/spanish-tips/cuban-slang): asere, qué bolá
- [Berlitz on Spanish slang](https://www.berlitz.com/blog/spanish-slang): parce

Where a slang note says "Needs verification", none of these sources confirmed
the usage described. Other slang still needs a native speaker's review.
