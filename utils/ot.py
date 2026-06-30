import re

class Cons:
    def __init__(self, pattern: str, mod: str):
        self.patro = pattern
        self.patro_net = patro_net = re.sub(r'[\[\](\)]', '', self.patro)
        self.model = mod

        self.longLastCol = self._longLastCol()
        self.ftBin = self._ftBin()
        self.colBin = self._colBin()
        self.nonInit = self._nonInit()
        self.binEnd = self._binEnd()
        self.binEndK1 = self._binEndK1()
        self.binEndK2 = self._binEndK2()
        self.proMod = self._proMod()
        self.longLastFt = self._longLastFt()
        self.lapse = self._lapse()
        self.clash = self._clash()
        self.symmetry = self._symmetry()
        self.fit = self._Fit()
        self.interest = self._Interest()

        self.ftMin = self._ftMin()
        self.iamb = self._iamb()
        self.colMin = self._colMin()
        self.edgeMost = self._edgeMost()

    def _longLastCol(self):
        if self.model == '6+4':
            return 1
        return 0

    def _ftBin(self):
        return len(re.findall(r'\(S\)|\(WWS\)', self.patro)) / 5

    def _colBin(self):
        violacions = 0
        colons = []
        i = 0
        while i < len(self.patro):
            if self.patro[i] == '[':
                j = i + 1
                while j < len(self.patro) and self.patro[j] != ']':
                    j += 1
                colon = self.patro[i + 1:j]
                colons.append(colon)
                i = j + 1
            else:
                i += 1
        # Comprovar binarietat de cada còlon
        for colon in colons:
            # Comptar peus (elements entre parèntesis) i W soltes
            peus = 0
            w_soltes = 0

            j = 0
            while j < len(colon):
                if colon[j] == '(':
                    # Trobar el final del peu
                    k = j + 1
                    while k < len(colon) and colon[k] != ')':
                        k += 1
                    peus += 1
                    j = k + 1
                elif colon[j] == 'W':
                    w_soltes += 1
                    j += 1
                else:
                    j += 1
            # Comprovar binarietat: ha de tenir exactament 2 peus O 1 peu + 1 W
            es_binari = (peus == 2 and w_soltes == 0) or (peus == 1 and w_soltes == 1)

            if not es_binari:
                violacions += 1
        return violacions

    def _nonInit(self):
        return len(re.findall(r'\[\(S', self.patro))

    def _binEnd(self):
        return 1 if len(re.findall(r'\(WS\)]', self.patro)) < 1 else 0

    def _binEndK1(self):
        return 1 if len(re.findall(r'\(WS\)]\[', self.patro)) < 1 else 0

    def _binEndK2(self):
        return 1 if len(re.findall(r'\(WS\)]$', self.patro)) < 1 else 0

    def _proMod(self):
        pass

    def _longLastFt(self):
        violacions = 0
        colons = []
        i = 0
        while i < len(self.patro):
            if self.patro[i] == '[':
                j = i + 1
                while j < len(self.patro) and self.patro[j] != ']':
                    j += 1
                colon = self.patro[i + 1:j]
                colons.append(colon)
                i = j + 1
            else:
                i += 1

        # Comprovar ordre dels peus de cada còlon
        for colon in colons:
            # Extreure els peus (elements entre parèntesis) en ordre
            peus = []

            j = 0
            while j < len(colon):
                if colon[j] == '(':
                    # Trobar el final del peu
                    k = j + 1
                    while k < len(colon) and colon[k] != ')':
                        k += 1
                    peu = colon[j + 1:k]  # Contingut sense parèntesis
                    peus.append(peu)
                    j = k + 1
                else:
                    j += 1

            # Si hi ha més d'un peu, comprovar que estiguin ordenats de menor a major
            if len(peus) > 1:
                peus_desordenats = False

                for idx in range(len(peus) - 1):
                    mida_actual = len(peus[idx])
                    mida_seguent = len(peus[idx + 1])

                    # Si la mida actual és major que la següent, està desordenada
                    if mida_actual > mida_seguent:
                        peus_desordenats = True
                        break

                if peus_desordenats:
                    violacions += 1

        return violacions

    def _lapse(self):

        return len(re.findall('WWW', self.patro_net))

    def _clash(self):
        return len(re.findall('SS', self.patro_net))

    def _ftMin(self):
        return len(re.findall(r'\(W\)', self.patro))

    def _iamb(self):
        return len(re.findall(r'\(SW\)', self.patro))

    def _colMin(self):
        violacions = 0

        # Extreure els colons (text entre [])
        colons = []
        i = 0
        while i < len(self.patro):
            if self.patro[i] == '[':
                j = i + 1
                while j < len(self.patro) and self.patro[j] != ']':
                    j += 1
                colon = self.patro[i + 1:j]
                colons.append(colon)
                i = j + 1
            else:
                i += 1

        # Comprovar mínim de peus de cada colò
        for colon in colons:
            # Comptar peus (elements entre parèntesis) i W soltes
            peus = 0
            w_soltes = 0

            j = 0
            while j < len(colon):
                if colon[j] == '(':
                    # Trobar el final del peu
                    k = j + 1
                    while k < len(colon) and colon[k] != ')':
                        k += 1
                    peus += 1
                    j = k + 1
                elif colon[j] == 'W':
                    w_soltes += 1
                    j += 1
                else:
                    j += 1

            # Comprovar mínim: ha de tenir almenys 2 peus O 1 peu + 1 W
            compleix = (peus >= 2) or (peus == 1 and w_soltes == 1)

            if not compleix:
                violacions += 1

        return violacions

    def _edgeMost(self):
        return len(re.findall(r'W]', self.patro))

    def _symmetry(self):
        return 0 if self.patro_net[0:5] == self.patro_net[5:10] else 1

    def _Interest(self):
        """El vers no ha de presentar les combinacions més usuals."""
        return 1 - self.fit

    def _Fit(self):
        """"El vers ha de maximitzar el cabal lèxic"""
        # estructures rítmiques més comunes dels mots (Rafael, 1996)
        # Penalitzacions per mala encaixada
        ws = len(re.findall(r'\(WS\)', self.patro))
        sw = len(re.findall(r'\(S\)\(W', self.patro))
        wsw = len(re.findall(r'WS\)W', self.patro))
        wws = len(re.findall(r'\(WWS\)', self.patro))
        sww = len(re.findall(r'S\)WW', self.patro))

        total_penalitzacio = (sww * 4) + (wsw * 3)+ (sw * 2) + (ws * 1) + (wws * 0)

        return total_penalitzacio / 5



    def __getattr__(self, item):
        """
        Dispatch dinàmic per a atributs no trobats:
        - Intenta cridar un mètode amb nom '_<item>' (p. ex. item='ftBin' -> '_ftBin').
        - Si item està en snake_case (p. ex. 'ft_bin'), converteix-lo a camelCase ('ftBin')
          i prova '_ftBin'.
        - Si troba el mètode corresponent, l'executa, guarda el resultat a l'objecte i
          el retorna (cache).
        - Si no hi ha cap mètode, llança AttributeError amb missatge clar.
        """
        # Evitar recursió usant object.__getattribute__
        candidates = []

        # prova directa: '_'+item
        candidates.append('_' + item)

        # si item està en snake_case, convertir a camelCase i provar
        if '_' in item:
            parts = item.split('_')
            camel = parts[0] + ''.join(p.title() for p in parts[1:])
            candidates.append('_' + camel)
        else:
            # provar també a convertir un possible snake->camel amb capitalització següent
            camel = item[0].lower() + item[1:] if len(item) > 1 else item
            candidates.append('_' + camel)

        # Provar cada candidat: si és un mètode, cridar-lo i retornar el resultat
        for meth_name in candidates:
            try:
                meth = object.__getattribute__(self, meth_name)
            except AttributeError:
                meth = None
            if callable(meth):
                value = meth()
                # cachejar el valor com a atribut directe per evitar futurs recalculs
                object.__setattr__(self, item, value)
                return value

        # Com a últim recurs, provar obtenir algun atribut similar directe (sense underscore)
        alt_names = [item, item.lower(), item.capitalize()]
        for name in alt_names:
            try:
                return object.__getattribute__(self, name)
            except AttributeError:
                pass

        # No hem trobat res: error clar
        raise AttributeError(
            f"'{type(self).__name__}' object has no attribute '{item}' "
            f"and no corresponding method found (tried: {', '.join(candidates)})"
        )



def eval(patro: str, model: str) -> dict:
    cons = Cons(patro, model)
    return {
        'longLastCol': cons.longLastCol,
        'ftBin': cons.ftBin,
        'colBin': cons.colBin,
        'nonInit': cons.nonInit,
        #'binEnd': cons.binEnd,
        'binEndCol': cons.binEndK1,
        'binEndVers': cons.binEndK2,
        'proMod': cons.proMod,
        'longLastFt': cons.longLastFt,
        'lapse': cons.lapse,
        'clash': cons.clash,
        #'fit': cons.fit,
        #'interest': cons.interest,
        'ftMin': cons.ftMin,
        'iamb': cons.iamb,
        'colMin': cons.colMin,
        'edgeMost': cons.edgeMost,
        'symmetry': cons.symmetry
    }


print(eval('[(WWS)(WS)][(WWS)(WS)]', '5+6'))