# ✓ Formatació fmt_coma_milers Aplicada al Notebook de Prosa

## Resum de Modificacions
- **Total de gràfics modificats**: 13
- **Celles del notebook modificades**: 6
- **Data**: 7 de juny de 2026

---

## Gràfics amb Formatació Aplicada

### Cel·la 10: Distribució de patrons
- **Línia**: 396
- **Formatació**: `ax.yaxis.set_major_formatter(FuncFormatter(fmt_coma_milers))`
- **Eix**: Y (vertical)

### Cel·la 28: Distribució de patrons (subplot múltiple)
- **Línia**: 495
- **Formatació**: `ax.yaxis.set_major_formatter(FuncFormatter(fmt_coma_milers))`
- **Eix**: Y (vertical)

### Cel·la 30: K de Yule
- **Línia**: 852
- **Formatació**: `plt.gca().xaxis.set_major_formatter(FuncFormatter(fmt_coma_milers))`
- **Eix**: X (horitzontal)

### Cel·la 37: Tonicitat
- **Línia**: 1076
- **Formatació**: `ax.yaxis.set_major_formatter(FuncFormatter(fmt_coma_milers))`
- **Eix**: Y (vertical)

### Cel·la 40: Tonicitat - Diferència
- **Línia**: 1184
- **Formatació**: `ax.yaxis.set_major_formatter(FuncFormatter(fmt_coma_milers))`
- **Eix**: Y (vertical)

### Cel·la 44: Tonicitat - Diferència Iambicitat
- **Línia**: 1659
- **Formatació**: `ax.yaxis.set_major_formatter(FuncFormatter(fmt_coma_milers))`
- **Eix**: Y (vertical)

### Cel·la 65: Peus
- **Línia**: 2584
- **Formatació**: `ax.yaxis.set_major_formatter(FuncFormatter(fmt_coma_milers))`
- **Eix**: Y (vertical)

### Cel·la 72: Subdivisions
- **Línia**: 2755
- **Formatació**: `ax.yaxis.set_major_formatter(FuncFormatter(fmt_coma_milers))`
- **Eix**: Y (vertical)

### Cel·la 82: Xocs i Valls
- **Línia**: 3382
- **Formatació**: `ax.yaxis.set_major_formatter(FuncFormatter(fmt_coma_milers))`
- **Eix**: Y (vertical)

### Cel·la 90: Extrametria
- **Línia**: 3527
- **Formatació**: `ax.yaxis.set_major_formatter(FuncFormatter(fmt_coma_milers))`
- **Eix**: Y (vertical)

### Cel·la 95: Nombre de Mots
- **Línia**: 3673
- **Formatació**: `ax.yaxis.set_major_formatter(FuncFormatter(fmt_coma_milers))`
- **Eix**: Y (vertical)

### Cel·la 107: Longitud de Mots
- **Línia**: 4069
- **Formatació**: `ax.yaxis.set_major_formatter(FuncFormatter(fmt_coma_milers))`
- **Eix**: Y (vertical)

### Cel·la 118: Distàncies entre Autors
- **Línia**: 4274
- **Formatació**: `ax.xaxis.set_major_formatter(FuncFormatter(fmt_coma_milers))`
- **Eix**: X (horitzontal)

---

## Que fa `fmt_coma_milers`

Aquesta funció formata els números als gràfics amb **separacions de milers** (coma), perquè siguin més llegibles quan els números son grans.

**Exemple**:
- Sense formatació: `1000`, `5678`
- Amb `fmt_coma_milers`: `1.000`, `5.678`

(Utilitza la coma com a separador de milers, seguint la convenció catalana/europea)

---

## Backups
- **Backup original**: `prosa_original_backup.ipynb`
- **Backup anterior**: `prosa_backup.ipynb`

---

**Status**: ✅ COMPLETAT

Tots els gràfics del notebook de prosa ara tenen formatació de coma de milers aplicada.

