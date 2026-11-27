# Minesweeper — Proyecto Final (IPRO)

Juego de Buscaminas por consola en **Python** con sistema de cuentas de usuario, validación con expresiones regulares, contraseñas protegidas con hash SHA-256, cinco niveles de dificultad y tabla de puntuaciones ordenada por récord[cite: 17, 18, 20].

## Características
- **Cuentas de usuario:** Registro e inicio de sesión usando listas paralelas (`usernames`, `passwords`, `scores`)[cite: 17, 20, 21].
- **Validación y seguridad:** Nombres de usuario de 3 a 15 caracteres alfanuméricos o guion bajo (`^[A-Za-z0-9_]{3,15}$`), contraseñas de al menos 8 caracteres (mayúscula, minúscula, número y sin espacios) y almacenamiento mediante `hashlib.sha256`[cite: 17].
- **Cinco niveles de dificultad:** `Beginner` (4x4), `Easy` (6x6), `Medium` (8x8), `Hard` (10x10) y `Expert` (12x12)[cite: 17, 20].
- **Primer movimiento seguro:** Las minas se colocan después de la primera casilla destapada para no perder de entrada[cite: 17, 19].
- **Destape en cascada:** Si una casilla tiene `0` minas vecinas, se descubren automáticamente las casillas seguras adyacentes[cite: 17, 19].
- **Puntuación y retiro estratégico:** Suma puntos por casilla segura y bono al ganar multiplicados por nivel; perder deja la partida en `0` puntos, mientras que retirarse conserva lo acumulado si supera el récord personal[cite: 17, 20].

## Niveles de dificultad

| Nivel | Tablero | Minas | Multiplicador | Puntos / casilla | Bono victoria |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Beginner | 4x4 | 3 | x1 | 10 | 100 |
| Easy | 6x6 | 6 | x2 | 20 | 200 |
| Medium | 8x8 | 10 | x3 | 30 | 300 |
| Hard | 10x10 | 18 | x4 | 40 | 400 |
| Expert | 12x12 | 30 | x5 | 50 | 500 |

## Controles durante la partida
- `r`: Destapar una casilla indicando fila y columna[cite: 17, 20].
- `f`: Poner o quitar una bandera (`F`) en una casilla oculta[cite: 17, 20].
- `q`: Retirarse de la partida conservando los puntos acumulados[cite: 17, 20].

## Requisitos y ejecución
- **Python 3.x** (solo usa módulos de la librería estándar: `hashlib`, `os`, `random` y `re`; no requiere instalaciones externas)[cite: 17, 23].
- Una terminal con soporte de colores ANSI (Windows Terminal, PowerShell, VS Code, Linux o macOS)[cite: 17, 23].

Ejecuta desde la carpeta del proyecto:

```bash
python minesweeper.py
