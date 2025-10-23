import io
import tokenize
from typing import List, Tuple, Optional
from .lexer import BRACKETS, REV_BRACKETS, HEADER_KEYWORDS

class SynError(Exception):
    def __init__(self, line: int, col: int, found: str, expected: Optional[List[str]] = None, is_indent=False):
        self.line = line
        self.col = col
        self.found = found
        self.expected = expected or []
        self.is_indent = is_indent
        super().__init__(self.message())

    def message(self):
        if self.is_indent:
            return f"<{self.line},{self.col}> Error sintactico: falla de indentacion"
        exp = ""
        if self.expected:
            exp_list = ', '.join(f'"{e}"' for e in self.expected)
            exp = f"; se esperaba: {exp_list}."
        return f"<{self.line},{self.col}> Error sintactico: se encontro: "{self.found}"{exp}"

def analyze(code: str) -> str:
    # State
    bracket_stack: List[Tuple[str, Tuple[int,int]]] = []  # [(open_char, (line,col))]
    indent_levels: List[int] = [0]
    pending_header_needs_colon: Optional[Tuple[int,int]] = None  # position where ':' must appear
    last_token_end: Tuple[int,int] = (1,0)
    newline_positions = set()  # lines with NL/NEWLINE for checking headers

    # Helper to raise first error
    def err(line, col, found, expected=None, is_indent=False):
        raise SynError(line, col, found, expected, is_indent=is_indent)

    # Tokenize
    reader = io.StringIO(code).readline
    try:
        tokens = list(tokenize.generate_tokens(reader))
    except tokenize.TokenError as e:
        # Typically EOF in multi-line string etc.
        msg = str(e)
        # Fallback position
        line, col = 1, 1
        if e.args and len(e.args) > 1:
            (line, col) = e.args[1]
        raise SynError(line, col, "\n", [")", "]", "}"])

    header_line = None
    header_line_seen_colon = False

    for tok in tokens:
        ttype = tok.type
        tstr = tok.string
        (sline, scol) = tok.start
        (eline, ecol) = tok.end

        # Track newline tokens
        if ttype in (tokenize.NL, tokenize.NEWLINE):
            newline_positions.add(sline)

        # Indentation checks
        if ttype == tokenize.INDENT:
            # Compute indent width (tabs count as 8 by default)
            width = 0
            for ch in tstr:
                width += 8 if ch == '\t' else 1
            if width <= indent_levels[-1]:
                err(sline, scol or 1, tstr.replace("\t", "\t"), is_indent=True)
            indent_levels.append(width)
        elif ttype == tokenize.DEDENT:
            # DEDENT to an existing level
            # tokenize inserts as many DEDENTs as needed; we just pop.
            if len(indent_levels) == 1:
                # cannot dedent below 0
                err(sline, 1, "", is_indent=True)
            else:
                indent_levels.pop()

        # Header detection: after a keyword header, a ':' must appear before NEWLINE/INDENT
        if ttype == tokenize.NAME and tstr in HEADER_KEYWORDS:
            header_line = sline
            header_line_seen_colon = False

        # Bracket handling
        if ttype == tokenize.OP:
            if tstr in BRACKETS:
                bracket_stack.append((tstr, (sline, scol+1)))  # 1-based col
            elif tstr in REV_BRACKETS:
                if not bracket_stack or BRACKETS.get(bracket_stack[-1][0]) != tstr:
                    # unexpected closing
                    err(sline, scol+1, tstr, [BRACKETS.get(bracket_stack[-1][0])] if bracket_stack else None)
                else:
                    bracket_stack.pop()
            elif tstr == ':':
                if header_line is not None and sline == header_line:
                    header_line_seen_colon = True

        # If we hit NEWLINE and there was a header on this line without ':', error
        if ttype in (tokenize.NEWLINE,) and header_line is not None and sline == header_line:
            if not header_line_seen_colon:
                err(sline, ecol, "\n", [":"])
            header_line = None

        last_token_end = (eline, ecol)

    # End of file checks
    if bracket_stack:
        # Unclosed bracket: expect the matching closer at EOF
        opener, (oline, ocol) = bracket_stack[-1]
        exp = BRACKETS[opener]
        # Report at EOF
        err(last_token_end[0], max(1, last_token_end[1]), "\n", [exp])

    # If header pending without colon at EOF (one-liner input without newline)
    if header_line is not None and not header_line_seen_colon:
        err(header_line, last_token_end[1] or 1, "\n", [":"])

    return "El analisis sintactico ha finalizado exitosamente."
