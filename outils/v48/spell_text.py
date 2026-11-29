"""V48 MM2 — résolution des variables des descriptions de sorts à partir des seules données du client (aucune valeur devinée).

Variables résolues : $sN $mN $MN (points de l'effet N), $oN (total périodique = points × durée / période, seulement si la division est exacte),
$tN (période), $aN (rayon), $d (durée), $<sort>sN / $<sort>d… (autre sort, seulement s'il est dans le client), $/D;sN (division), ${expression}
(+ - * / et parenthèses sur des variables résolues), $l singulier:pluriel; (accord selon le dernier nombre connu).
Tout le reste ($h, $n, $u, $x, $?s…[…][…], $proccooldown, $SPFR, valeur nulle ou durée infinie…) devient un marqueur « non indiqué » : rien n'est inventé.
Une valeur d'effet égale à 0 est traitée comme manquante (le client ne permet pas de distinguer « 0 » d'une valeur calculée côté serveur)."""
import re

PLACEHOLDER = {'fr': '[non indiqué]', 'en': '[not specified]'}
VAR = re.compile(r'\$(?:/(\d+);)?(\d+)?([sSmMoOtTaAdD])(\d)?')
EXPR = re.compile(r'\$\{([^{}]*)\}')
COND = re.compile(r'\$\?[a-z]?\d+(?:\[[^\[\]]*\]){1,2}')
PLURAL = re.compile(r'\$[lL]([^:;$]*):([^;]*);')
OTHER = re.compile(r'\$(?:[a-zA-Z]+|\d+[a-zA-Z]\d?)')


class Ctx:
    """effects(sid) -> {index(1..): {'points','variance','period','radius'}} ; duration(sid) -> ms | None."""
    def __init__(self, effects, duration): self.effects, self.duration = effects, duration


def fmt(v, lang):
    v = abs(round(v, 2)); s = ('%.2f' % v).rstrip('0').rstrip('.')
    return s.replace('.', ',') if lang == 'fr' else s


def fmt_dur(ms, lang):
    """Durée affichée comme le jeu : « N sec » sous une minute, « N min » au-delà ; None si infinie ou absente."""
    if not ms or ms < 0: return None
    return fmt(ms / 1000, lang) + ' sec' if ms < 60000 else fmt(ms / 60000, lang) + ' min'


def value(letter, spell, idx, ctx):
    """Valeur numérique signée ou None."""
    if letter in 'dD':
        d = ctx.duration(spell); return d / 1000 if d and d > 0 else None
    e = (ctx.effects(spell) or {}).get(idx)
    if not e: return None
    if letter in 'sSmM':
        if letter in 'mM' and e['variance']: return None
        return e['points'] or None
    if letter in 'tT': return e['period'] / 1000 if e['period'] else None
    if letter in 'aA': return e['radius'] or None
    if letter in 'oO':
        d = ctx.duration(spell)
        if not (e['points'] and e['period'] and d and d > 0 and d % e['period'] == 0): return None
        return e['points'] * (d // e['period'])
    return None


def parse_expr(src):
    """Évalue + - * / ( ) sur des nombres ; renvoie None si la syntaxe sort de ce cadre."""
    toks = re.findall(r'\d+(?:\.\d+)?|[()+\-*/]', src.replace(' ', ''))
    if ''.join(toks) != src.replace(' ', ''): return None
    pos = [0]
    def peek(): return toks[pos[0]] if pos[0] < len(toks) else None
    def eat(): pos[0] += 1; return toks[pos[0] - 1]
    def atom():
        t = peek()
        if t is None: raise ValueError
        if t == '(':
            eat(); v = expr()
            if peek() != ')': raise ValueError
            eat(); return v
        if t == '-': eat(); return -atom()
        if t == '+': eat(); return atom()
        eat(); return float(t)
    def term():
        v = atom()
        while peek() in ('*', '/'):
            o = eat(); r = atom()
            if o == '/':
                if r == 0: raise ZeroDivisionError
                v /= r
            else: v *= r
        return v
    def expr():
        v = term()
        while peek() in ('+', '-'):
            o = eat(); r = term(); v = v + r if o == '+' else v - r
        return v
    try:
        v = expr()
        return v if pos[0] == len(toks) else None
    except (ValueError, ZeroDivisionError):
        return None


def resolve(text, spell, ctx, lang):
    """Renvoie (texte résolu, nombre de marqueurs « non indiqué »)."""
    ph = PLACEHOLDER[lang]; miss = [0]; last = [None]
    text = re.sub(r'\|[cC][0-9a-fA-F]{8}|\|[rR]', '', text)   # codes de couleur du jeu
    def bad():
        miss[0] += 1; return ph
    def sub_var(m):
        div, sid, letter, idx = m.groups()
        v = value(letter, int(sid) if sid else spell, int(idx or 1), ctx)
        if v is None: return None
        if div: v = v / int(div)
        return v
    def expr(m):
        body = m.group(1); ok = [True]
        def rep(vm):
            v = sub_var(vm)
            if v is None: ok[0] = False; return '0'
            return repr(v)
        body2 = VAR.sub(rep, body)
        if not ok[0]: return bad()
        r = parse_expr(body2)
        if r is None or r == 0: return bad()
        last[0] = abs(r); return fmt(r, lang)
    def var(m):
        v = sub_var(m)
        if v is None: return bad()
        if m.group(3) in 'dD':
            r = fmt_dur(round(v * 1000), lang)
            if r is None: return bad()
            last[0] = abs(v); return r
        last[0] = abs(v); return fmt(v, lang)
    def plural(m):
        one, many = m.group(1), m.group(2)
        if last[0] is None: return f'{one}/{many}'
        return one if abs(last[0] - 1) < 1e-9 else many
    # ordre : conditions, expressions, variables simples, pluriels (selon le dernier nombre), reste
    out = COND.sub(lambda m: bad(), text)
    out = EXPR.sub(expr, out)
    # variables et pluriels de gauche à droite pour que « $l » suive le bon nombre
    out = re.sub(r'\$[lL][^:;$]*:[^;]*;|\$(?:/\d+;)?(?:\d+)?[sSmMoOtTaAdD]\d?', lambda m: plural(PLURAL.match(m.group(0))) if m.group(0)[1] in 'lL' else var(VAR.match(m.group(0))), out)
    out = OTHER.sub(lambda m: bad(), out)
    return out, miss[0]
