# Quadern d'Anàlisis

Aquest projecte conté un conjunt d'eines i anàlisis per a l'estudi d'un corpus de dades.

## Estructura del Projecte
``quadern d'anàlisis/ ├── descripcio_corpus/ # Descripció i anàlisi del corpus │ ├── gràfics/ # Visualitzacions generades │ ├── mapa.json # Dades geogràfiques │ └── descripció del corpus.ipynb ├── resultats/ # Resultats de les anàlisis │ └── distribucio_ritme/ # Anàlisis de distribució rítmica ├── utils/ # Utilitats i funcions auxiliars │ ├── anys.py # Anàlisi per anys │ ├── autors.py # Anàlisi d'autors │ ├── autors_patrons.py # Patrons per autor │ ├── dendrograma.py # Generació de dendrogrames │ ├── font.py # Anàlisi de fonts │ ├── genere.py # Anàlisi de gènere │ ├── mapa.py # Visualització de mapes │ ├── patrons.py # Anàlisi de patrons │ ├── stress.py # Anàlisi d'accent/stress │ ├── style.py # Configuració d'estils │ └── varietat.py # Anàlisi de varietats ├── importació.ipynb # Notebook d'importació de dades ├── impo.ipynb # Notebook auxiliar d'importació └── readme.md # Aquest fitxer``

## Requisits

El projecte utilitza Python 3.13.9 amb els següents paquets principals:
- pandas
- numpy
- matplotlib
- seaborn
- scikit-learn
- scipy
- spacy

## Ús

1. **Importació de dades**: Utilitza els notebooks `importació.ipynb` o `impo.ipynb` per importar i processar les dades inicials.

2. **Descripció del corpus**: Consulta el notebook `descripcio_corpus/descripció del corpus.ipynb` per obtenir una visió general del corpus analitzat.

3. **Anàlisis específiques**: Els mòduls a la carpeta `utils/` contenen funcions especialitzades per a diferents tipus d'anàlisi:
   - Anàlisi temporal (anys)
   - Anàlisi d'autors i patrons
   - Visualització geogràfica
   - Anàlisi de gènere i varietats lingüístiques
   - Anàlisi rítmica i d'accent

