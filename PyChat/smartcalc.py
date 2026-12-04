# -*- coding: utf-8 -*-
"""Xavfsiz ifoda hisoblagich. Foydalanuvchi matni eval() ga berilmaydi."""
import math
import re

FUNCS = {
    "sqrt": math.sqrt,
    "sin": lambda a: math.sin(math.radians(a)),
    "cos": lambda a: math.cos(math.radians(a)),
    "tan": lambda a: math.tan(math.radians(a)),
    "log": math.log,
    "ln": math.log,
    "log10": math.log10,
    "ceil": math.ceil,
    "floor": math.floor,
    "abs": abs,
    "fact": math.factorial,
}
OPS = {"+", "-", "*", "/", "%", "**", "u-"}
PREC = {"u-": 4, "**": 3, "*": 2, "/": 2, "%": 2, "+": 1, "-": 1}
RIGHT = {"**", "u-"}
_NAMES = sorted(FUNCS, key=len, reverse=True)


class CalcError(ValueError):
    pass


def normalize(expr):
    s = str(expr).strip().lower()
    for ch in ("’", "‘", "`", "ʻ", "ʼ"):
        s = s.replace(ch, "'")
    s = s.replace("×", "*").replace("÷", "/").replace("^", "**").replace(",", ".")
    s = re.sub(r"\s+x\s+", " * ", s)
    s = re.sub(r"(\d+(?:\.\d+)?)\s+ning\s+(\d+(?:\.\d+)?)\s*-?\s*darajasi", r"(\1 ** \2)", s)
    s = re.sub(r"(\d+(?:\.\d+)?)\s+ning\s+(\d+(?:\.\d+)?)\s+foizi", r"(\1 * \2 / 100)", s)
    s = re.sub(
        r"\b(sqrt|sin|cos|tan|log10|log|ln|ceil|floor|abs|fact)\s+(\d+(?:\.\d+)?)",
        r"\1(\2)",
        s,
    )
    return s


def looks_like_math(expr):
    if not str(expr).strip() or len(str(expr)) > 200:
        return False
    t = normalize(expr)
    bare = t
    for name in _NAMES:
        bare = bare.replace(name, "")
    if re.search(r"[a-z]", bare):
        return False
    if re.search(r"[^0-9+\-*/%().,\s]", bare):
        return False
    return bool(re.search(r"\d", t)) and bool(re.search(r"[+\-*/%()]|sqrt|sin|cos|tan|log|ceil|floor|abs|fact", t))


def _num(tok):
    return bool(re.fullmatch(r"\d+(?:\.\d+)?", tok))


def tokenize(s):
    token = re.compile(
        r"\s*(\d+(?:\.\d+)?|log10|sqrt|sin|cos|tan|log|ln|ceil|floor|abs|fact|\*\*|[%+\-*/()])"
    )
    pos, out = 0, []
    while pos < len(s):
        if s[pos].isspace():
            pos += 1
            continue
        m = token.match(s, pos)
        if not m:
            raise CalcError("Ifoda noto'g'ri. Masalan: 25 + 15 * 2 yoki sqrt 144")
        tok = m.group(1)
        if tok.isalpha() and tok not in FUNCS:
            raise CalcError(f"Noma'lum amal: {tok}")
        out.append(tok)
        pos = m.end()
    if not out:
        raise CalcError("Ifoda bo'sh.")
    return out


def absorb_percent(tokens):
    out, i = [], 0
    while i < len(tokens):
        nxt = tokens[i + 1] if i + 1 < len(tokens) else ""
        after = tokens[i + 2] if i + 2 < len(tokens) else ""
        if _num(tokens[i]) and nxt == "%" and not _num(after):
            out.append(str(float(tokens[i]) / 100.0))
            i += 2
        else:
            out.append(tokens[i])
            i += 1
    return out


def fix_unary(tokens):
    out = []
    for i, tok in enumerate(tokens):
        prev = tokens[i - 1] if i else None
        if tok == "-" and (prev is None or prev in OPS or prev in FUNCS or prev == "("):
            out.append("u-")
        else:
            out.append(tok)
    return out


def to_rpn(tokens):
    out, ops = [], []
    for tok in tokens:
        if _num(tok):
            out.append(tok)
        elif tok in FUNCS:
            ops.append(tok)
        elif tok == "(":
            ops.append(tok)
        elif tok == ")":
            while ops and ops[-1] != "(":
                out.append(ops.pop())
            if not ops:
                raise CalcError("Qavslar noto'g'ri.")
            ops.pop()
            if ops and ops[-1] in FUNCS:
                out.append(ops.pop())
        elif tok in PREC:
            while ops and ops[-1] in PREC:
                top = ops[-1]
                if (tok in RIGHT and PREC[tok] < PREC[top]) or (tok not in RIGHT and PREC[tok] <= PREC[top]):
                    out.append(ops.pop())
                else:
                    break
            ops.append(tok)
        else:
            raise CalcError("Ifoda noto'g'ri.")
    while ops:
        if ops[-1] in ("(", ")"):
            raise CalcError("Qavslar noto'g'ri.")
        out.append(ops.pop())
    return out


def _apply(op, st):
    if op == "u-":
        if not st:
            raise CalcError("Ifoda to'liq emas.")
        st.append(-st.pop())
        return
    if op in FUNCS:
        if not st:
            raise CalcError("Ifoda to'liq emas.")
        a = st.pop()
        if op == "fact":
            if a < 0 or not float(a).is_integer() or abs(a) > 1000:
                raise CalcError("Faktorial uchun 0 dan 1000 gacha butun son kerak.")
            st.append(float(math.factorial(int(a))))
            return
        if op == "sqrt" and a < 0:
            raise CalcError("Manfiy sondan haqiqiy ildiz olinmaydi.")
        if op == "tan" and math.isclose(math.cos(math.radians(a)), 0, abs_tol=1e-12):
            raise CalcError("Bu burchakda tangens aniqlanmagan.")
        if op in ("log", "ln", "log10") and a <= 0:
            raise CalcError("Logarifm uchun son musbat bo'lishi kerak.")
        st.append(float(FUNCS[op](a)))
        return
    if len(st) < 2:
        raise CalcError("Ifoda to'liq emas.")
    b, a = st.pop(), st.pop()
    if op == "/" and b == 0:
        raise CalcError("Nolga bo'lish mumkin emas.")
    if op == "%" and b == 0:
        raise CalcError("Nolga bo'lib qoldiq olib bo'lmaydi.")
    ops = {
        "+": a + b, "-": a - b, "*": a * b, "/": a / b, "%": a % b, "**": a ** b,
    }
    st.append(ops[op])


def evaluate(expr):
    s = normalize(expr)
    tokens = fix_unary(absorb_percent(tokenize(s)))
    st = []
    try:
        for tok in to_rpn(tokens):
            if _num(tok):
                st.append(float(tok))
            else:
                _apply(tok, st)
    except OverflowError:
        raise CalcError("Son juda katta.")
    except CalcError:
        raise
    except Exception:
        raise CalcError("Ifoda hisoblanmadi. Qavslar va amallarni tekshiring.")
    if len(st) != 1 or isinstance(st[0], complex) or math.isnan(st[0]) or math.isinf(st[0]):
        raise CalcError("Ifoda hisoblanmadi.")
    return st[0]
