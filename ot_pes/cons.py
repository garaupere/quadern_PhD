"""Aquest mòdul conté les funcions per a detectar la violació de les restriccions de l'OT."""
import re

def group_feet(s: str) -> list:
    """
    Separa el string en peus mètrics amb preferència: `01` > `10` > `001` > `1`.
    Cada peu ha de contenir exactament una '1'. Si troba un peu llarg (>=4)
    amb exactament una '1', el divideix en dos peus: un prefix degenerat (només '0',
    mínim 2 síl·labes) i un peu final que conté la '1' (tail de 2-3 quan és possible).
    """
    out = []
    i = 0
    N = len(s)

    while i < N:
        # 1) Preferir iambe `01`
        if i + 2 <= N and s[i:i + 2] == '01':
            out.append('01')
            i += 2
            continue

        # 2) Preferir troqueu `10` (sense dividir-lo en `1`)
        if i + 2 <= N and s[i:i + 2] == '10':
            out.append('10')
            i += 2
            continue

        # 3) Peu ternari (qualssevol 3 caràcters amb exactament una '1')
        if i + 3 <= N:
            piece3 = s[i:i + 3]
            if piece3.count('1') == 1:
                out.append(piece3)
                i += 3
                continue

        # 4) Peu d'una síl·laba (ha de ser '1')
        if s[i] == '1':
            out.append('1')
            i += 1
            continue

        # 5) Buscar el peu més llarg possible (mínim 4) amb exactament una '1'
        found = False
        for l in range(4, N - i + 1):
            piece = s[i:i + l]
            if piece.count('1') == 1:
                # try to split into a degenerate prefix (zeros-only) and a trailing foot
                idx = piece.index('1')  # position of the single '1' inside piece
                # minimal tail length needed so that tail includes the '1'
                minimal_tail = l - idx
                # prefer tail lengths 2..3 but ensure it includes the '1'
                tail_len = min(max(minimal_tail, 2), 3)
                lead_len = l - tail_len

                if lead_len >= 2 and piece[:lead_len].count('1') == 0:
                    out.append(piece[:lead_len])    # degenerate zero-only foot
                    out.append(piece[lead_len:])    # trailing foot containing the '1'
                else:
                    # fallback: append whole piece if a safe split isn't possible
                    out.append(piece)

                i += l
                found = True
                break
        if found:
            continue

        # Si no s'ha trobat cap peu vàlid
        raise ValueError(f"Impossible dividir: no es pot crear peu mètric amb '1' únic a partir de la posició {i}")

    return out

def group_kola(feet: list) -> list:
    """
    Agrupa els peus en còlons.
    Regla:
      - Un còlon = dos peus mètrics binaris (len == 2)
      - O un sol peu ternari (len == 3)
      - O un còlon ternari format per tres peus binaris consecutius (permetre 3 binaris com a còlon)
    Estratègia per a seqüències de peus binaris: fer parells al davant i, si el nombre és
    imparell i >= 3, deixar els tres últims com a còlon ternari (asignar el triple al final).
    """
    kola = []
    i = 0
    N = len(feet)
    while i < N:
        f = feet[i]
        L = len(f)

        # Peu ternari explícit: forma un còlon sol
        if L == 3:
            kola.append([f])
            i += 1
            continue

        # Seqüència de peus binaris: comptar quants hi ha consecutius
        if L == 2:
            # comptar k peus binaris consecutius començant a i
            k = 0
            while i + k < N and len(feet[i + k]) == 2:
                k += 1

            if k == 1:
                # un binari sol → còlon incomplet
                kola.append([feet[i]])
            else:
                if k % 2 == 0:
                    # si són parells, agrupar tots en parelles
                    for j in range(0, k, 2):
                        kola.append([feet[i + j], feet[i + j + 1]])
                else:
                    # imparell i >= 3: fer parells per davant i deixar els 3 últims com a còlon ternari
                    # nombres de parelles abans del triple
                    pairs_before_triple = (k - 3) // 2
                    for j in range(0, pairs_before_triple * 2, 2):
                        kola.append([feet[i + j], feet[i + j + 1]])
                    # afegir el triple amb els 3 últims del bloc
                    start_triple = i + pairs_before_triple * 2
                    kola.append([feet[start_triple], feet[start_triple + 1], feet[start_triple + 2]])
            i += k
            continue

        # Peus més llargs o inesperats: formar còlon amb el peu sol
        kola.append([f])
        i += 1

    return kola


def enjambment(encavalcament):
    """ALIGN-L (Line, L, Intonational phrase, L)-lines align with intonational
    phrases (Hayes 2009: 139)"""
    if encavalcament is True:
        return 1
    else:
        return 0


def extrametrical(sillabes_extrametriques):
    return sillabes_extrametriques


class OT_constraints:
    def __init__(self, pattern):
        self.pattern = pattern
        self.feet = group_feet(self.pattern)
        #self.cola = group_kola(self.feet)
        self.clash = self.clash()
        self.extra_clash = self.extra_clash()
        self.lapse = self.lapse()
        self.extra_lapse = self.extra_lapse()
        #self.global_ws_hl = self.global_ws_hl()
        #self.strict_ws_hl = self.strict_ws_hl()
        #self.non_initial = self.non_initial()
        #self.symetry = self.symetry()
        self.foot_bin_min = self.foot_bin_min()
        self.foot_bin_max = self.foot_bin_max()
        #self.colon_bin = self.colon_bin()
        #self.verse_bin = self.verse_bin()
        #self.fit = self.fit()
        #self.interest = self.interest()
        self.long_last = self.long_last()
        #self.strict_end = self.strict_end()
        #self.align_foot_rightStress = self.align_foot_rightStress()

        #self.M_colon_division_4_6 = self.M_colon_division_4_6()
        #self.M_colon_division_6_4 = self.M_colon_division_6_4()
        #self.M_colon_division_5_5 = self.M_colon_division_5_5()
        #self.M_even_strong = self.M_even_strong()
        #self.M_odd_weak = self.M_odd_weak()

        self.iamb = self.iamb()
        self.trochee = self.trochee()
        self.anapest = self.anapest()
        #self.parse_syl = self.parse_syl()
        #self.long_last_cola = self.long_last_cola()
        #self.ft_bin = self.ft_bin()
        #self.foot_bin = self.foot_bin()
        #self.no_trochee = self.no_trochee()
        #self.evenness = self.evenness()
        #self.odness = self.oddness()
        #self.kola_bin = self.kola_bin()
        self.list_constraints = self.list_constraints()


    def eval(self):
        """Aquesta funció avalua les restriccions OT per a cada patró"""
        eval = []
        cons = self.list_constraints
        for con in cons:
            eval.append(getattr(self, con))
        return eval

    def frequency(self, frequency):
        """Calcula el pes de cada restricció"""

        # Per a cada argument de la funció, multiplica el valor de la restricció per la freqüència del patró
        cons = self.list_constraints
        weigth = {con: getattr(self, con) * frequency for con in cons}
        return weigth

    def clash(self):
        """Compta les violacions de *CLASH, Jiménez (2019)"""
        if self.pattern is not None:
            return len(re.findall('11', self.pattern))
        else:
            return 0

    def extra_clash(self):
        """Compta les violacions de *EXTRA-CLASH, Jiménez (2019)"""
        if self.pattern is not None:
            return len((re.findall('111', self.pattern)))
        else:
            return 0

    def lapse(self):
        """Compta les violacions de *LAPSE, Jiménez (2019)"""
        if self.pattern is not None:
            return len(re.findall('000', self.pattern))
        else:
            return 0

    def extra_lapse(self):
        """Compta les violacions de *EXTRA-LAPSE, Jiménez (2019)"""
        if self.pattern is not None:
            return len(re.findall('0000', self.pattern))
        else:
            return 0

    def global_ws_hl(self):
        """Compta les violacions de *WS-HL, Jiménez (2019)"""
        if self.pattern is not None:
            return len(re.findall('11$', self.pattern))
        else:
            return 0

    def strict_ws_hl(self):
        """Compta les violacions de *WS-HL, Jiménez (2019)"""
        if self.pattern is not None:
            return len(re.findall(r'^(..11|....11|...11)', self.pattern))
        else:
            return 0

    def non_initial(self):
        """Compta les violacions de *NON-INITIAL, Jiménez (2019)"""
        if self.pattern is not None:
            return len(re.findall('^1', self.pattern))
        else:
            return 0

    def symetry(self):
        """Compta les violacions de *SYMETRY, Jiménez (2019)"""
        if self.pattern is not None:
            part_1 = self.pattern[:len(self.pattern) // 2]
            part_2 = self.pattern[len(self.pattern) // 2:]
            if part_1 == part_2:
                return 0
            else:
                return 1
        else:
            return 0

    def colon_bin(self):
        """Els hemistiquis han de contenir dos peus mètrics. (Violat pels hemistiquis ternaris o pels hemistiquis amb un únic peu, i. e., amb una sola posició tònica.)"""
        bin_col = len(re.findall('0101', self.pattern))
        if bin_col < 4:
            return int(abs((len(self.pattern) / 5) - bin_col))
        else:
            return int(abs((len(self.pattern) / 5) - (bin_col / 2)))

    def verse_bin(self):
        """Els versos han de contenir dos hemistiquis. (Violat pels dodecasíl·labs continus, sense particions, i pels alexandrins trimembres amb tres còlons.)"""
        colon_part = [3, 4,
                      5]  # Talls més freqüents en el decasíl·lab català (cal sumar-los-hi 1) = [4, 5, 6] (ordenats per freqüència d'ús)
        for position in colon_part:
            if self.pattern != '' and list(self.pattern)[position] == '1':
                return 0
            elif not '|' in self.pattern:
                return 1

    def fit(self):
        """Les llengües seleccionen metres en què el vocabulari complet pot ser usat en una varietat més gran de formes.
        Assumim que el peu mètric prototipic del català és el troqueu (Lloret). Comptam l'ocurrència de troqueus en el patró i restam l'ocurrència de peus."""
        # Divideix el pattern en grups de dos
        pattern = [self.pattern[i:i + 2] for i in range(0, len(self.pattern), 2)]
        # Compta el nombre de troqueus
        trochees = self.feet.count('10')
        # Compta el nombre de peus
        feet = len(self.feet)
        return feet - trochees

    def interest(self):
        """"Els paràmetres del vers es configuren de manera que es maximitze l’interès estètic del vers. Plantejat com: el vers no ha de presentar l'estructura tipificada del decasíl·lab"""
        tipic = ['0101010101', '0101001001', '0010010101']  # Segons Oliva (2008)
        if self.pattern in tipic:
            return 1
        else:
            return 0

    def long_last(self):
        """"En una seqüència de grups de llargària desigual, els membres més llargs han d’anar els últims."""
        lengths = [len(foot) for foot in self.feet]
        cons = 0
        for i in range(len(lengths) - 1):
            if lengths[i] > lengths[i + 1]:
                cons += 1
        return cons

    def strict_end(self):
        """El final de vers és més estricte que la resta del vers."""
        if self.feet[-2:] != ['01', '01']:
            return 1
        else:
            return 0

    def foot_bin_min(self):
        """Els peus són mínimament binaris"""
        cons = 0
        for foot in self.feet:
            if len(foot) < 2:
                cons += 1
        return cons

    def foot_bin_max(self):
        """Els peus són màximament binaris"""
        cons = 0
        for foot in self.feet:
            if len(foot) > 2:
                cons += len(foot) - 2
        return cons

    def align_foot_rightStress(self):
        """ALIGN-Ft(Right, Stress)-Els peus s'alineen a la dreta amb les síl·labes tònica"""
        cons = 0
        for foot in self.feet:
            if foot.endswith('1'):
                continue
            else:
                cons += 1
        return cons

    def M_colon_division_4_6(self):
        """El vers ha de ser divisible en dos còlons (4+6, 6+4 o 5+5)"""
        if not re.match('^...1', self.pattern):
            return 1
        return 0

    def M_colon_division_6_4(self):
        if not re.match('^.....1', self.pattern):
            return 1
        return 0

    def M_colon_division_5_5(self):
        if not re.match('^....1', self.pattern):
            return 1
        return 0

    def M_even_strong(self):
        """Les posicions parells han de ser fortes"""
        cons = 0
        for i in range(1, len(self.pattern)):
            if i % 2 == 0 and self.pattern[i - 1] != '1':
                cons += 1
        return cons

    def M_odd_weak(self):
        """Les posicions senars han de ser febles"""
        pattern = self.pattern.split()
        cons = 0
        for i in range(1, len(self.pattern) + 1):
            if i % 2 != 0 and self.pattern[i - 1] != '0':
                cons += 1
        return cons

    def iamb(self):
        cons = 0
        for foot in self.feet:
            if not '01' in foot:
                cons += 1
        return cons

    def trochee(self):
        cons = 0
        for foot in self.feet:
            if not '10' in foot:
                cons += 1
        return cons

    def anapest(self):
        cons = 0
        for foot in self.feet:
            if not '001' in foot:
                cons += 1
        return cons

    def parse_syl(self):
        cons = 0
        for foot in self.feet:
            if len(foot) > 2:
                cons += len(foot) - 2
        return cons

    def long_last_cola(self):
        """
        Penalitza 1 punt per cada còlon llarg (aquell amb més peus que la resta)
        que NO estigui al final del vers. Retorna el nombre de penalitzacions (int).
        """
        if self.pattern is None:
            return 0
        cola = getattr(self, "cola", []) or []
        if not cola:
            return 0

        lengths = [len(col) for col in cola]
        # Si totes les longituts són iguals, no hi ha còlon "més llarg que la resta"
        if len(set(lengths)) == 1:
            return 0

        max_len = max(lengths)
        last_index = len(cola) - 1
        cons = 0
        for i, l in enumerate(lengths):
            if l == max_len and i != last_index:
                cons += 1
        return cons

    def ft_bin(self):
        cons = 0
        for foot in self.feet:
            if len(foot) < 2:
                cons += 1
        return cons

    def kola_bin(self):
        cons = 0
        for col in self.cola:
            if len(col) < 2 or len(col) > 2:
                cons += 1
        return cons

    def foot_bin(self):
        """Compta les violacions de *FT-BIN (peus han de ser binaris)"""
        cons = 0
        for foot in self.feet:
            if len(foot) != 2:
                cons += 1
        return cons

    def no_trochee(self):
        """Compta les violacions de *TROCHEE (no permetis la formació de troqueus)"""
        for foot in self.feet:
            if foot == '10' or foot == '1':
                return 1
        return 0

    def evenness(self):
        """In a prosodic domain, phonological weight should be evenly distributed across the prosodic units therein (Zuo, 2002)."""
        cons = 0
        for i in range(1, len(self.pattern)):
            if i % 2 == 0 and self.pattern[i - 1] != '1':
                cons += 1
        return cons

    def oddness(self):
        """Les posicions senars han de ser febles."""
        cons = 0
        for i in range(1, len(self.pattern) + 1):
            if i % 2 != 0 and self.pattern[i - 1] != '0':
                cons += 1
        return cons




# python
    def list_constraints(self) -> list:
        """Return constraint names in the order they were created in __init__.
        Only include instance attributes whose values are numeric (int/float/bool),
        excluding structural attributes.
        """
        exclude = {'pattern', 'feet', 'cola', 'list_constraints'}
        return [name for name, val in self.__dict__.items()
                if name not in exclude and isinstance(val, (int, float))]




if __name__ == "__main__":
    pattern = '1001010001'
    print(group_feet(pattern))
    #print(group_kola(group_feet(pattern)))
    ot = OT_constraints(pattern)
    print(ot.frequency(1))
