# VoiceCalc AI

Calculatrice Streamlit https://voicecalculator-2cesvs6wzjatejpwrbrq4p.streamlit.app en français avec saisie clavier, touches interactives, interprétation vocale, fonctions scientifiques, calculs financiers en `Decimal`, statistiques et historique SQLite.

## Prérequis et installation (Ubuntu)

Python 3.10 ou plus récent et `python3-venv` sont recommandés.

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip
cd Voice_calculator
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Lancer l'application :

```bash
streamlit run app.py
```

Puis ouvrir l'adresse locale affichée (par défaut `http://localhost:8501`). Le navigateur doit autoriser l'accès au microphone. La reconnaissance Google nécessite une connexion internet. La synthèse vocale utilise l'API Web Speech intégrée au navigateur et dépend de la prise en charge locale du navigateur.

## Fonctionnalités

- Expression éditable et clavier fonctionnel : chiffres, opérateurs, parenthèses, pourcentage postfixé, constantes, DEL, AC, C, changement de signe et puissances.
- Calcul mathématique par SymPy. Les expressions sont analysées avec `ast` et une liste blanche stricte; aucun `eval()`/`exec()` n'est employé.
- Reconnaissance en français via Google Speech Recognition. Le texte transcrit est affiché et converti en expression modifiable; le calcul ne démarre qu'après validation.
- Voix configurable : le code permet Google ou Whisper. Pour Whisper, installer `openai`, configurer `OPENAI_API_KEY`, puis choisir ce fournisseur dans l'application. (L'interface propose la sélection de fournisseur après l'enregistrement.)
- Comptabilité : HT/TTC/TVA, taux configurable sans taux fiscal imposé, remises, augmentations, taux de marge et taux de marque distincts, bénéfice/perte et évolution. Les valeurs financières sont arrondies au centime en `ROUND_HALF_UP`.
- Calculatrice scientifique, trigonométrie en degrés/radians, moyenne, médiane, extrêmes, étendue, variance et écart-type.
- Historique SQLite avec date, expression, résultat et transcription vocale; réutilisation et suppression.

## Tests

```bash
pip install pytest
pytest -q
```

Les tests couvrent les calculs fondamentaux, pourcentages, TVA, marge/marque, interprétation de formulations françaises, rejet d'entrée non sûre et touches de clavier.

## Limites explicites

L'interpréteur vocal transforme les formulations courantes documentées dans les tests et laisse l'expression éditable pour correction. Les formulations ambiguës ou non reconnues produisent une demande de reformulation plutôt qu'un résultat supposé. Les fonctions de trigonométrie en expression sont en radians; l'écran scientifique séparé permet de choisir degrés ou radians. Les calculs financiers commerciaux dédiés utilisent `Decimal`; les expressions mathématiques générales utilisent SymPy.

## Structure

```text
app.py
config.py
core/                 # calcul, finances, sciences, statistiques, parsing, validation
database/history.py
interface/             # styles, layout et clavier
voice/                 # reconnaissance et synthèse vocale
tests/
```
