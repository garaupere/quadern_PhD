"""Aquest mòdul conté les funcions per a detectar la violació de les restriccions de l'OT."""
import re

from fontTools.misc.cython import returns


def group_feet(s: str) -> list:
    """
        Separa el string en peus mètrics donant prioritat a:
          - peus de 2 síl·labes,
          - després peus de 3 síl·labes,
          - després peus d'1 síl·laba,
          - després peus més llargs (>3 síl·labes) *si només contenen un '1'*.
        Cada peu ha de contenir exactament una '1' (síl·laba forta).
        """
    out = []
    i = 0
    N = len(s)
    priorities = [2, 3, 1]
    while i < N:
        found = False
        for l in priorities:
            if i + l <= N:
                piece = s[i:i + l]
                if piece.count('1') == 1:
                    out.append(piece)
                    i += l
                    found = True
                    break
        if not found:
            # Busca el peu més llarg possible (mínim 4) amb exactament un '1'
            for l in range(4, N - i + 1):
                piece = s[i:i + l]
                if piece.count('1') == 1:
                    out.append(piece)
                    i += l
                    found = True
                    break
        if not found:
            raise ValueError(f"Impossible dividir: no es pot crear peu mètric amb '1' únic a partir de la posició {i}")
    return out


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
        self.clash = self.clash()
        #self.extra_clash = self.extra_clash()
        self.lapse = self.lapse()
        #self.extra_lapse = self.extra_lapse()
        #self.global_ws_hl = self.global_ws_hl()
        self.strict_ws_hl = self.strict_ws_hl()
        self.non_initial = self.non_initial()
        #self.symetry = self.symetry()
        #self.foot_bin_min = self.foot_bin_min()
        #self.foot_bin_max = self.foot_bin_max()
        #self.colon_bin = self.colon_bin()
        #self.verse_bin = self.verse_bin()
        #self.fit = self.fit()
        #self.interest = self.interest()
        self.long_last = self.long_last()
        self.strict_end = self.strict_end()
        #self.align_foot_rightStress = self.align_foot_rightStress()
        #self.M_colon_division_4_6 = self.M_colon_division_4_6()
        #self.M_colon_division_6_4 = self.M_colon_division_6_4()
        #self.M_colon_division_5_5 = self.M_colon_division_5_5()
        self.M_even_strong = self.M_even_strong()
        self.M_odd_weak = self.M_odd_weak()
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
        long_index = [i for i, x in enumerate(self.feet) if '001' in x]
        last_feet = len(self.feet) / 2
        cons = 0
        for index in long_index:
            if index < last_feet:
                cons = 1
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
                cons += 1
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
            if i % 2 == 0 and self.pattern[i-1] != '1':
                cons += 1
        return cons

    def M_odd_weak(self):
        """Les posicions senars han de ser febles"""
        pattern = self.pattern.split()
        cons = 0
        for i in range(1, len(self.pattern)+1):
            if i % 2 != 0 and self.pattern[i-1] != '0':
                cons += 1
        return cons

    def list_constraints(self) -> list:
        """Retorna una llista amb les restriccions de l'OT segons apareixen a la __init__"""
        cons = []
        for key in self.__dict__.items():
            if key[0] not in ['__module__', '__firstlineno__', '__init__', 'eval', 'weigth', 'pattern', 'feet',
                              '__static_attributes__', '__dict__', '__weakref__', '__doc__', 'list_constraints']:
                cons.append(key[0])
        return cons


if __name__ == "__main__":
    pattern = '1001010101'
    print(group_feet(pattern))
    ot = OT_constraints(pattern)
    print(ot.frequency(1))
