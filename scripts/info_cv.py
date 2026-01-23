import os
import json
import csv
from collections import defaultdict, Counter

from gestor import getUSB
import pandas as pd


def sumaritzar_contactes(input_dir, output_csv):
    # stats[autor][(tipus, tonicitat, frontera)][vocals] = comptador
    global posicio
    stats = defaultdict(lambda: defaultdict(Counter))

    for filename in os.listdir(input_dir):
        if not filename.endswith(".json"):
            continue

        filepath = os.path.join(input_dir, filename)
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)

        author_name = data.get("name") or data.get("author_id")
        if not author_name:
            continue

        books = data.get("books", {})
        for _book_id, book in books.items():
            poems = book.get("poems", {})

            for _poem_id, poem in poems.items():
                verses = poem.get("verses", {})
                for _verse_text, verse_info in verses.items():
                    cv_info = verse_info.get("cv_info", None)

                    # Pot ser null -> ho ignorem
                    if not isinstance(cv_info, dict):
                        continue

                    # Nou format:
                    # "cv_info": {
                    #   "1": {
                    #       "tipus": "diftong",
                    #       "tonicitat": false,
                    #       "frontera": "exterior",
                    #       "vocals": "ia"
                    #   },
                    #   "2": { ... }
                    # }
                    for _cid, contact in cv_info.items():
                        if not isinstance(contact, dict):
                            continue

                        tipus = contact.get("tipus")
                        tonicitat = contact.get("tonicitat")
                        frontera = contact.get("frontera")
                        vocals = contact.get("vocals")
                        posicio = contact.get('s_index')

                        if tipus is None or vocals is None:
                            continue

                        # Clau de nivell 2: (tipus, tonicitat, frontera)
                        key = (tipus, tonicitat, frontera, posicio)
                        stats[author_name][key][vocals] += 1

    # Escriure resultat a CSV
    os.makedirs(os.path.dirname(output_csv), exist_ok=True)
    rows = []
    for author, key_dict in sorted(stats.items()):
        for (tipus, tonicitat, frontera, posicio), counter in sorted(key_dict.items()):
            for vocals, count in sorted(counter.items()):
                rows.append({
                    'autor': author,
                    'tipus de contacte': tipus,
                    'tonicitat': "tònic" if tonicitat is True else "àton" if tonicitat is False else "",
                    'frontera': frontera if frontera is not None else "",
                    'posicio': posicio,
                    'vocals': vocals,
                    'ocurrències': int(count),
                })

    # Create DataFrame and write CSV
    df = pd.DataFrame(rows, columns=['autor', 'tipus de contacte', 'tonicitat', 'frontera', 'posicio', 'vocals', 'ocurrències'])
    df.to_csv(output_csv, index=False, encoding='utf-8')

    print(f"Sumari creat a: {output_csv}")
    return df


if __name__ == "__main__":
    corpus = "__test"
    input_directory = f"{getUSB()}/corpora/{corpus}/etiquetat/json"
    output_file = f"{getUSB()}/sumaris/{corpus}_cv_info.csv"
    df = sumaritzar_contactes(input_directory, output_file)
    print(df.head().to_string())
