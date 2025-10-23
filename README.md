# Proyecto 2 — Analizador Sintáctico (Subconjunto de Python)

> Implementación **sin** herramientas de *parser generators* (Bison/PLY/ANTLR, etc.).
> Usa `tokenize` de la biblioteca estándar para **lexing** y una verificación
> sintáctica de alto nivel con reglas específicas + balanceo de paréntesis/brackets/braces.

## Entregables
- CLI `syncheck` que lee un **programa en Python por STDIN** o desde `--in archivo.py` y genera:
  - Mensaje de éxito cuando no hay errores detectados.
  - O reporta el **primer error sintáctico** en el formato pedido.

### Formato de error
```
<linea,col> Error sintactico: se encontro: "lexema"; se esperaba: "token1", "token2".
```

## Alcance de la gramática (v0.1)
Cobertura principal:
- Balanceo de `()`, `[]`, `{}` con reporte del primer desbalanceo.
- Detección de `:` obligatorio tras `def`, `if`, `elif`, `else`, `for`, `while`, `try`, `except`, `finally`, `class`, `with`.
- Verificación básica de **indentación** (niveles consistentes, *unexpected dedent*).
- Detección simple de **tokens inesperados** finales en línea (p.ej., coma colgante antes de `]`).
- Comentarios y cadenas de texto correctamente ignorados como contenido sintáctico.

Limitaciones conocidas (documentadas por la rúbrica):
- No valida la totalidad de la gramática de Python (no construye AST completo).
- No valida semántica/alcance/typing; se centra en **errores de forma** y **estructurales típicos**.
- En firmas complejas de funciones/annotations, se confía en balanceo de paréntesis + `:` tras encabezado.

> Estas decisiones siguen la guía del enunciado: si no se cubre toda la gramática, **especificar el alcance** y los **casos de prueba**.

## Uso rápido

### Opción A: por `stdin`
```bash
python -m syncheck.cli < ejemplo_ok.py
```

### Opción B: archivo de entrada
```bash
python -m syncheck.cli --in ejemplo_ok.py
# o
syncheck --in ejemplo_ok.py
```

### Salida en archivo `.txt`
```bash
python -m syncheck.cli --in ejemplo_error.py --out reporte.txt
```

## Ejemplos

### Éxito
Entrada:
```py
def is_even(x: int):
    if x % 2 == 0:
        return True
    else:
        return False
```

Salida:
```
El analisis sintactico ha finalizado exitosamente.
```

### Error (dos puntos faltantes)
Entrada:
```py
def contains(items: list[int], x: int)
    return x in items
```
Salida:
```
<1,39> Error sintactico: se encontro: "\n"; se esperaba: ":".
```

### Error (desbalanceo)
Entrada:
```py
if (1 + 2:
    print("x")
```
Salida:
```
<1,10> Error sintactico: se encontro: "\n"; se esperaba: ")" .
```

### Error (indentación)
Entrada:
```py
def f():
print("x")
```
Salida:
```
<2,1> Error sintactico: falla de indentacion
```

> Más casos en `tests/`

## Cómo correr pruebas rápidas
```bash
python tests/run_samples.py
```

## Publicar en GitHub
1. Crea un repo vacío en tu cuenta: **syncheck-python** (privado o público).
2. En tu máquina:
```bash
git init
git remote add origin <URL-de-tu-repo>
git checkout -b main
```
3. Copia los archivos de este proyecto y luego:
```bash
git add .
git commit -m "feat: analizador sintactico basico sin parser generators"
git push -u origin main
```
