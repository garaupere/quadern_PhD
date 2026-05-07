from pathlib import Path
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib import font_manager
import numpy as np
import pandas as pd
import locale
import pandas as pd
from utils.latex_utils import wrap_dataframe_to_latex

fpath = Path(mpl.get_data_path(), r"C:\Users\pereg\AppData\Local\Microsoft\Windows\Fonts\cmunrm.ttf")
font_manager.fontManager.addfont(fpath)

locale.setlocale(locale.LC_ALL, "ca_ES.UTF-8")

mpl.rcParams["axes.formatter.use_locale"] = True

#prop = font_manager.FontProperties(fname=fpath)
#plt.rcParams['font.family'] = 'sans-serif'
#plt.rcParams['font.sans-serif'] = prop.get_name()
#plt.rcParams.update({'font.size': 12})
tex_fonts = {
    # Use LaTeX to write all text
    "text.usetex": True,
    "font.family": "serif",
    # Use 10pt font in plots, to match 10pt font in document
    "axes.labelsize": 12,
    "font.size": 12,
    # Make the legend/label fonts a little smaller
    "legend.fontsize": 12,
    "xtick.labelsize": 12,
    "ytick.labelsize": 12
}

plt.rcParams.update(tex_fonts)
#plt.rcParams["svg.fonttype"] = "none"


mpl.rcParams["xtick.color"] = "black"      # color de ticks (opcional però recomanat)
mpl.rcParams["ytick.color"] = "black"
mpl.rcParams["xtick.labelcolor"] = "black" # color de les etiquetes dels ticks (opcional)
mpl.rcParams["ytick.labelcolor"] = "black"

mpl.rcParams["axes.spines.left"] = True
#mpl.rcParams["axes.spines.right"] = True
mpl.rcParams["axes.spines.bottom"] = True
#mpl.rcParams["axes.spines.top"] = True
mpl.rcParams["axes.edgecolor"] = "black"
mpl.rcParams["axes.linewidth"] = 0.45
mpl.rcParams['patch.linewidth'] = 0.4
# opcional:
# mpl.rcParams['axes.linewidth'] = 0.6
from utils.style import style_verse, style_autor
onepath = r"C:\Users\pereg\OneDrive - Universitat de les Illes Balears\Documents\UIB\Estudis oficials\Doctorat en Filologia i Filosofia\Tesi\TESI ESPAI DE TREBALL NET\REDACCIÓ\LaTeX\03_Resultats\figures"
from resultats_.utils.scale_plots import set_size
width = 418.25368