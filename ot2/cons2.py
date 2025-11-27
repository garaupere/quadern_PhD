"""
Aquest mòdul avalua les mateixes restriccions OT que l'original,
PERÒ treballant NADIUAMENT sobre una llista de mitjanes de tonicitat
(per síl·laba, valors a [0,1]) i retornant resultats com a percentatges
(0..100) que representen el grau esperat de violació.

Principis de disseny:
- No es converteix la llista de tonicitat a un bitstring discret.
- Per restriccions que originalment buscaven patrons de 0/1 (p.ex. '11',
  '000'), s'utilitza l'expectativa probabilística (productes, sums).
- Cada restricció torna un valor de "violació esperada" normalitzat a [0,1]
  i també es retorna com a percentatge (0..100).
- Les aproximacions són raonables i documentades; es poden ajustar si tens
  una interpretació diferent de la restricció.
"""
from typing import List, Optional, Dict, Tuple
import math


def _check_tonicities(tonicities: List[float]) -> None:
    if not isinstance(tonicities, list):
        raise TypeError("tonicities ha de ser una llista de floats en [0,1]")
    if len(tonicities) == 0:
        raise ValueError("tonicities no pot ser una llista buida")
    for i, t in enumerate(tonicities):
        if not isinstance(t, (float, int)):
            raise TypeError(f"Valor de tonicitat a la posició {i} no és numèric: {t}")
        if not (0.0 <= float(t) <= 1.0):
            raise ValueError(f"Valor de tonicitat a la posició {i} fora de [0,1]: {t}")


def _prod(p: List[float]) -> float:
    """Producte segur de valors (si llista buida -> 1)."""
    res = 1.0
    for x in p:
        res *= x
    return res


class OT_constraints:
    """
    Classe per calcular les violacions esperades de cada restricció
    exclusivament a partir d'una llista de tonicitat.

    Paràmetres:
    - tonicities: List[float] valors a [0,1], una per síl·laba
    - separators: Optional[List[int]] posicions (entre 1 i n-1) on hi ha una
      barra d'hemistiqui (equivalent a '|' en l'antiga representació).
      Per exemple separators=[5] indica una barra després de la 5a síl·laba.
    """

    def __init__(self, tonicities: List[float], separators: Optional[List[int]] = None):
        _check_tonicities(tonicities)
        self.tonicities = [float(x) for x in tonicities]
        self.n = len(self.tonicities)
        # separators validation
        if separators is None:
            self.separators = []
        else:
            if not all(isinstance(s, int) for s in separators):
                raise TypeError("separators ha de ser una llista d'enters")
            for s in separators:
                if not (1 <= s <= self.n - 1):
                    raise ValueError("cada separator ha de ser entre 1 i n-1 (excloent extrems)")
            self.separators = sorted(set(separators))

        # Precompute complements (probabilitat de zero)
        self._z = [1.0 - p for p in self.tonicities]

        # Calcular tots els valors esperats normalitzats (0..1) i en %
        # Exposem .values (dict) amb (raw_expected, percent)
        self.values = self._compute_all()

    def _compute_all(self) -> Dict[str, Dict[str, float]]:
        """Crida tots els calculs i retorna un dict amb {'raw': , 'percent': }."""
        res = {}
        res['clash'] = self._clash()
        res['extra_clash'] = self._extra_clash()
        res['lapse'] = self._lapse()
        res['extra_lapse'] = self._extra_lapse()
        res['global_ws_hl'] = self._global_ws_hl()
        res['strict_ws_hl'] = self._strict_ws_hl()
        res['non_initial'] = self._non_initial()
        res['symetry'] = self._symetry()
        res['foot_bin'] = self._foot_bin()
        res['colon_bin'] = self._colon_bin()
        res['verse_bin'] = self._verse_bin()
        res['fit'] = self._fit()
        res['interest'] = self._interest()
        res['long_last'] = self._long_last()
        return res

    # ---------------------------
    # Helpers for normalisation
    # ---------------------------
    def _to_percent(self, raw: float) -> float:
        """Convertir raw (esperat) a percentatge 0..100.
        raw s'espera que estigui en [0,1] (si no ho està, es limita)."""
        r = max(0.0, min(1.0, raw))
        return r * 100.0

    # ---------------------------
    # Restriccions (implementacions natives)
    # ---------------------------

    def _clash(self) -> Dict[str, float]:
        """
        CLASH: compta parelles adjacents de síl·labes tònicas: '11'
        Esperança per a cada parella (i,i+1) = p_i * p_{i+1}
        Raw normalitzat = expected_sum / max_possible (n-1)
        """
        if self.n < 2:
            raw = 0.0
        else:
            expected = 0.0
            for i in range(self.n - 1):
                expected += self.tonicities[i] * self.tonicities[i + 1]
            max_possible = float(self.n - 1)
            raw = expected / max_possible
        return {'raw': raw, 'percent': self._to_percent(raw)}

    def _extra_clash(self) -> Dict[str, float]:
        """
        EXTRA-CLASH: triples '111'
        Esperança triple a la posició i = p_i * p_{i+1} * p_{i+2}
        Normalitzat per (n-2)
        """
        if self.n < 3:
            raw = 0.0
        else:
            expected = 0.0
            for i in range(self.n - 2):
                expected += self.tonicities[i] * self.tonicities[i + 1] * self.tonicities[i + 2]
            raw = expected / float(self.n - 2)
        return {'raw': raw, 'percent': self._to_percent(raw)}

    def _lapse(self) -> Dict[str, float]:
        """
        LAPSE: seqüències de tres zeros '000'
        Esperança per triple zeros = (1-p_i)*(1-p_{i+1})*(1-p_{i+2})
        Normalitzat per (n-2)
        """
        if self.n < 3:
            raw = 0.0
        else:
            expected = 0.0
            for i in range(self.n - 2):
                expected += self._z[i] * self._z[i + 1] * self._z[i + 2]
            raw = expected / float(self.n - 2)
        return {'raw': raw, 'percent': self._to_percent(raw)}

    def _extra_lapse(self) -> Dict[str, float]:
        """
        EXTRA-LAPSE: quatre zeros consecutius '0000'
        Esperança producte de quatre complements
        Normalitzat per (n-3)
        """
        if self.n < 4:
            raw = 0.0
        else:
            expected = 0.0
            for i in range(self.n - 3):
                expected += self._z[i] * self._z[i + 1] * self._z[i + 2] * self._z[i + 3]
            raw = expected / float(self.n - 3)
        return {'raw': raw, 'percent': self._to_percent(raw)}

    def _global_ws_hl(self) -> Dict[str, float]:
        """
        *WS-HL global: final '11' (les dues últimes síl·labes són tònques)
        Esperança = p_{n-2} * p_{n-1} (si n>=2)
        Normalitzat per 1
        """
        if self.n < 2:
            raw = 0.0
        else:
            raw = self.tonicities[-2] * self.tonicities[-1]
        return {'raw': raw, 'percent': self._to_percent(raw)}

    def _strict_ws_hl(self) -> Dict[str, float]:
        """
        *WS-HL estricta: '11' just abans d'un separador '|'
        Per cada separator en separators, considerem la parella que acaba immediatament
        abans del separador (pos-2, pos-1) (si existeix).
        Raw = mean de p[pos-2]*p[pos-1] sobre separators (o 0 si no n'hi ha).
        """
        if not self.separators:
            raw = 0.0
        else:
            vals = []
            for pos in self.separators:
                # el separator està després de la síl·laba pos (1-based), en 0-based l'índex final de la parella és pos-1
                # la parella que acaba abans del separator és (pos-2, pos-1) en 0-based
                idx1 = pos - 2
                idx2 = pos - 1
                if 0 <= idx1 < self.n and 0 <= idx2 < self.n:
                    vals.append(self.tonicities[idx1] * self.tonicities[idx2])
            raw = (sum(vals) / len(vals)) if vals else 0.0
        return {'raw': raw, 'percent': self._to_percent(raw)}

    def _non_initial(self) -> Dict[str, float]:
        """
        *NON-INITIAL: primer element no ha de ser tònica. Esperança = p_0
        """
        raw = self.tonicities[0] if self.n >= 1 else 0.0
        return {'raw': raw, 'percent': self._to_percent(raw)}

    def _symetry(self) -> Dict[str, float]:
        """
        *SYMETRY: compara primera meitat amb segona meitat.
        Raw = mitjana de |p_i - p_{i+mid}| per posicions corresponents.
        Valor 0 -> perfectament simètric; 1 -> màxima asimetria.
        """
        if self.n < 2:
            raw = 0.0
        else:
            mid = self.n // 2
            # si n és imparell, ignorem la síl·laba central per a la comparació
            if self.n % 2 == 0:
                left = self.tonicities[:mid]
                right = self.tonicities[mid:]
            else:
                left = self.tonicities[:mid]
                right = self.tonicities[mid + 1:]
            if not left or not right:
                raw = 0.0
            else:
                diffs = [abs(a - b) for a, b in zip(left, right)]
                raw = sum(diffs) / len(diffs)
        return {'raw': raw, 'percent': self._to_percent(raw)}

    def _foot_bin(self) -> Dict[str, float]:
        """
        *FOOT-BIN: originalment detectava peus amb longitud != 2.
        A causa de no tenir segmentació discreta, usem una aproximació:
        - Segmentem en peus candidates de mida 2 (0..1,2..3,...).
        - Per cada peu (i,i+1), definim probabilitat de 'violació' com:
            prob_deg = prob.que ambdós són no-tònics  (degenerat) = (1-p_i)*(1-p_{i+1})
            prob_tern = si existeix i+2, una mesura de probabilitat que un ternari englobi (p_i*p_{i+1}*p_{i+2})
            violation_prob = clamp(prob_deg + 0.75*prob_tern, 0, 1)
        - Raw = mitjana de violation_prob sobre tots els peus candidates.
        Aquesta és una aproximació heurística; la podem revisar segons la teva definició.
        """
        if self.n < 2:
            raw = 0.0
        else:
            viols = []
            # peus candidates començant a 0,2,4,...
            for start in range(0, self.n, 2):
                i = start
                j = start + 1
                if j >= self.n:
                    # peu degenerat perquè falta la síl·laba par
                    # probabilitat de degeneració depèn de (1 - p_i)
                    viols.append(self._z[i])
                    continue
                prob_deg = self._z[i] * self._z[j]
                prob_tern = 0.0
                if start + 2 < self.n:
                    prob_tern = self.tonicities[i] * self.tonicities[j] * self.tonicities[start + 2]
                violation = min(1.0, prob_deg + 0.75 * prob_tern)
                viols.append(violation)
            raw = sum(viols) / len(viols) if viols else 0.0
        return {'raw': raw, 'percent': self._to_percent(raw)}

    def _colon_bin(self) -> Dict[str, float]:
        """
        *COLON-BIN: l'original usava la compte d'ocurrències '0101' i la comparava
        amb len(pattern)/5. Aquí calculem l'esperança d'ocurrències '0101'
        com: E = sum over i of (1-p_i)*p_{i+1}*(1-p_{i+2})*p_{i+3}
        després mesurem la discrepància respecte a l'ideal = n/5.
        Normalització: ratio = |ideal - E| / max(ideal, 1) (clamp 0..1).
        """
        if self.n < 4:
            raw = 0.0
        else:
            expected_0101 = 0.0
            for i in range(self.n - 3):
                expected_0101 += self._z[i] * self.tonicities[i + 1] * self._z[i + 2] * self.tonicities[i + 3]
            ideal = float(self.n) / 5.0
            raw = abs(ideal - expected_0101) / max(ideal, 1.0)
            raw = min(1.0, raw)
        return {'raw': raw, 'percent': self._to_percent(raw)}

    def _verse_bin(self) -> Dict[str, float]:
        """
        *VERSE-BIN: l'antiga funció mirava posicions 3,4,5 (0-based +1 en comentari).
        Així que mirem si alguna d'aquestes posicions té una alta probabilitat de ser tònica.
        Raw = 1 - max(p[pos]) per posicions candidates dins el rang; si no hi ha,
              si no hi ha separators originals, l'antiga lògica retornava 1, així que retornem 1.
        """
        colon_part = [3, 4, 5]  # positions (0-based indexing aplicat a clean sequence)
        # si no hi ha suficients síl·labes i no hi ha separators, retornem 1 (segons lògica antiga)
        present_positions = [pos for pos in colon_part if pos < self.n]
        if not present_positions:
            return {'raw': 1.0, 'percent': self._to_percent(1.0)}
        max_p = max(self.tonicities[pos] for pos in present_positions)
        raw = 1.0 - max_p
        return {'raw': raw, 'percent': self._to_percent(raw)}

    def _fit(self) -> Dict[str, float]:
        """
        FIT: l'original retornava feet - trochees (trochees comptava '01').
        Fem una versió esperada:
        - expected_trochees = sum (1-p_i)*p_{i+1} for i in 0..n-2 (comptes '01' esperats)
        - expected_feet = sum p_i (nombre esperat de síl·labes tònics) -> s'utilitza com a proxy
        - Raw = clamp((expected_feet - expected_trochees) / max(expected_feet,1), -1..1),
                però per una mesura de violació convertim a [0,1] com a positive part / (1 + positive part)
        """
        if self.n < 2:
            raw = 0.0
        else:
            expected_tro = sum(self._z[i] * self.tonicities[i + 1] for i in range(self.n - 1))
            expected_feet = sum(self.tonicities)
            diff = expected_feet - expected_tro
            # convertim a mesura de violació: si diff <= 0 => poca violació
            positive = max(0.0, diff)
            # normalitzem amb una funció suau: positive / (positive + 1)
            raw = positive / (positive + 1.0)
        return {'raw': raw, 'percent': self._to_percent(raw)}

    def _interest(self) -> Dict[str, float]:
        """
        INTEREST: l'antiga retornava 1 si el patró coincidia exactament amb algun
        patró típic. Aquí calculem la probabilitat que les tonicities generin
        exactament algun dels patrons típics (com a producte de probabilitats).
        Tipic def: '0101010101', '0101001001', '0010010101' (si la llargada ho permet).
        Raw = max probabilitat entre aquests patrons (0..1).
        """
        typical = ['0101010101', '0101001001', '0010010101']
        max_prob = 0.0
        for pat in typical:
            if len(pat) != self.n:
                continue
            prob = 1.0
            for i, ch in enumerate(pat):
                prob *= (self.tonicities[i] if ch == '1' else self._z[i])
            max_prob = max(max_prob, prob)
        raw = max_prob
        return {'raw': raw, 'percent': self._to_percent(raw)}

    def _long_last(self) -> Dict[str, float]:
        """
        LONG-LAST: l'antiga buscava patrons concrets a l'inici.
        Fem la probabilitat que el prefix coincideixi amb algun dels patrons
        ['001001','000001','0010001','0001001'].
        Raw = suma de probabilitats (clamp 0..1).
        """
        patterns = ['001001', '000001', '0010001', '0001001']
        prob_sum = 0.0
        for pat in patterns:
            if len(pat) > self.n:
                continue
            prob = 1.0
            for i, ch in enumerate(pat):
                prob *= (self.tonicities[i] if ch == '1' else self._z[i])
            prob_sum += prob
        raw = min(1.0, prob_sum)
        return {'raw': raw, 'percent': self._to_percent(raw)}

    # ---------------------------
    # Exposed mètodes públics
    # ---------------------------

    def eval(self) -> Dict[str, float]:
        """
        Retorna un diccionari amb cada restricció mapejada al seu percentatge
        de violació (0..100). Útil per a interoperar amb el codi anterior
        que esperava un valor numèric per cada restricció.
        """
        return {k: v['percent'] for k, v in self.values.items()}

    def raw(self) -> Dict[str, float]:
        """
        Retorna els valors "raw" (esperances normalitzades 0..1) per a cada restricció.
        """
        return {k: v['raw'] for k, v in self.values.items()}

    def list_constraints(self) -> List[str]:
        """Retorna la llista de restriccions (mateix ordre de .values)."""
        return list(self.values.keys())


# ---------------------------
# Exemple d'ús
# ---------------------------
if __name__ == "__main__":
    tonicities_example = [0.1, 0.5, 0.01, 0.8, 0.2, 0.7, 0.3, 0.85, 0.08, 1.0]

    # Sense separators
    ot = OT_constraints(tonicities_example)
    print("Percentatge de violació per restricció (sense separators):")
    for k, v in ot.eval().items():
        print(f"{k}: {v:.2f}% (raw={ot.raw()[k]:.4f})")

    # Amb separator després de la cinquena síl·laba
    ot2 = OT_constraints(tonicities_example, separators=[4])
    print("\nAmb separator després de la 5a síl·laba:")
    for k, v in ot2.eval().items():
        print(f"{k}: {v:.2f}% (raw={ot2.raw()[k]:.4f})")