"""
Minesweeper - Proyecto Final (Introducción a la Programación)

Buscaminas en consola con cuentas de usuario (contraseñas protegidas con
hash y validación con expresiones regulares), cinco niveles de dificultad
y una tabla de puntuaciones global.
"""

import hashlib
import os
import random
import re

os.system("")  # activa los colores ANSI en la consola de Windows

# ---------------------------------------------------------------
# Constantes
# ---------------------------------------------------------------

# Colores de la consola (códigos de escape ANSI)
RESET = "\033[0m"
BOLD = "\033[1m"
GRAY = "\033[90m"
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
MAGENTA = "\033[95m"
CYAN = "\033[96m"

# Color de cada número (el índice es la cantidad de minas vecinas)
NUMBER_COLORS = ["", BLUE, GREEN, RED, MAGENTA, YELLOW, CYAN, RED, GRAY]

# Niveles de dificultad: la misma posición en cada lista corresponde al mismo nivel
DIFFICULTY_NAMES = ["Beginner", "Easy", "Medium", "Hard", "Expert"]
BOARD_SIZES = [4, 6, 8, 10, 12]
MINE_COUNTS = [3, 6, 10, 18, 30]
SCORE_MULTIPLIERS = [1, 2, 3, 4, 5]

# Puntuación
POINTS_PER_CELL = 10
WIN_BONUS = 100

# Valor que se guarda en el tablero de minas cuando hay una mina
MINE = -1

# Estados de una casilla en el tablero visible
HIDDEN = "?"
REVEALED = "R"
FLAGGED = "F"

# Resultados posibles de una partida
RESULT_WIN = "win"
RESULT_LOSS = "loss"
RESULT_QUIT = "quit"

# Reglas para los datos de los usuarios
# Usuario: de 3 a 15 caracteres entre letras, números y guion bajo
USERNAME_PATTERN = r"^[A-Za-z0-9_]{3,15}$"
MIN_PASSWORD_LENGTH = 8


# ---------------------------------------------------------------
# Funciones auxiliares
# ---------------------------------------------------------------

def read_number(prompt, minimum, maximum):
    """Pide un número hasta que el usuario ingrese uno válido entre minimum y maximum."""
    while True:
        text = input(prompt)
        if text.isdigit():
            number = int(text)
            if minimum <= number <= maximum:
                return number
        print(f"{RED}Invalid input. Enter a number between {minimum} and {maximum}.{RESET}")


def create_matrix(rows, columns, value):
    """Devuelve una matriz (lista de listas) de rows x columns llena con el valor dado."""
    matrix = []
    for i in range(0, rows):
        row = []
        for j in range(0, columns):
            row.append(value)
        matrix.append(row)
    return matrix


def print_title(text):
    """Imprime un título centrado entre dos líneas decorativas."""
    print("\n" + CYAN + "=" * 40 + RESET)
    print(CYAN + BOLD + text.center(40) + RESET)
    print(CYAN + "=" * 40 + RESET)


# ---------------------------------------------------------------
# Seguridad y validación de usuarios
# ---------------------------------------------------------------

def hash_password(password):
    """Convierte la contraseña en un hash SHA-256 (texto de 64 caracteres).

    Un hash no se puede revertir: así el programa nunca guarda la contraseña
    real. Para comparar, se calcula el hash de lo que escribe el usuario y se
    compara con el hash guardado.
    """
    password_bytes = password.encode("utf-8")  # hashlib trabaja con bytes, no con texto
    return hashlib.sha256(password_bytes).hexdigest()


def is_valid_username(username):
    """Valida el formato del usuario usando una expresión regular (regex)."""
    return re.fullmatch(USERNAME_PATTERN, username) is not None


def is_valid_password(password):
    """Valida que la contraseña cumpla todas las reglas de seguridad.

    Reglas: mínimo 8 caracteres, al menos una mayúscula, una minúscula,
    un número y sin espacios.
    """
    if len(password) < MIN_PASSWORD_LENGTH:
        return False
    if re.search(r"[A-Z]", password) is None:  # alguna mayúscula
        return False
    if re.search(r"[a-z]", password) is None:  # alguna minúscula
        return False
    if re.search(r"[0-9]", password) is None:  # algún número
        return False
    if re.search(r"\s", password) is not None:  # ningún espacio
        return False
    return True


# ---------------------------------------------------------------
# Gestión de usuarios
# ---------------------------------------------------------------

def register_user(usernames, passwords, scores):
    """Crea una cuenta nueva validando el formato y rechazando usuarios repetidos."""
    print_title("NEW PLAYER REGISTRATION")
    print(f"{GRAY}Username: 3-15 characters (letters, numbers or underscore).{RESET}")
    new_username = input("Choose a username: ")

    if not is_valid_username(new_username):
        print(RED + "Invalid username. Use 3-15 letters, numbers or underscores (no spaces)." + RESET)
        return

    for i in range(0, len(usernames)):
        if usernames[i] == new_username:
            print(RED + "That username already exists. Please choose another one." + RESET)
            return

    print(f"{GRAY}Password: at least {MIN_PASSWORD_LENGTH} characters, with an uppercase "
          f"letter, a lowercase letter and a number (no spaces).{RESET}")
    new_password = input("Choose a password: ")

    if not is_valid_password(new_password):
        print(RED + "Weak password. It does not meet the requirements above." + RESET)
        return

    usernames.append(new_username)
    passwords.append(hash_password(new_password))  # se guarda el hash, no la contraseña
    scores.append(0)
    print(GREEN + "Registration successful! You can now log in." + RESET)


def login(usernames, passwords, scores):
    """Valida las credenciales y abre el menú del juego si son correctas."""
    print_title("LOG IN")
    username = input("Username: ")
    password = input("Password: ")

    # Se compara el hash de lo que escribió el usuario con el hash guardado
    password_hash = hash_password(password)

    user_index = -1
    for i in range(0, len(usernames)):
        if usernames[i] == username and passwords[i] == password_hash:
            user_index = i
            break

    if user_index != -1:
        print(GREEN + "\nWelcome to Minesweeper, " + username + "!" + RESET)
        game_menu(username, user_index, scores, usernames)
    else:
        print(RED + "Error: incorrect username or password." + RESET)


def show_leaderboard(usernames, scores):
    """Imprime todos los jugadores ordenados por récord (de mayor a menor)."""
    print_title("LEADERBOARD")

    # Se ordenan los índices de los usuarios (método burbuja) sin modificar las listas originales
    order = []
    for i in range(0, len(usernames)):
        order.append(i)

    for i in range(0, len(order)):
        for j in range(0, len(order) - 1 - i):
            if scores[order[j]] < scores[order[j + 1]]:
                temp = order[j]
                order[j] = order[j + 1]
                order[j + 1] = temp

    for rank in range(0, len(order)):
        index = order[rank]
        print(f" {rank + 1}. {usernames[index]:<15} {YELLOW}{scores[index]:>6} pts{RESET}")
    print(CYAN + "=" * 40 + RESET)


# ---------------------------------------------------------------
# Lógica del juego
# ---------------------------------------------------------------

def place_mines(mine_board, rows, columns, mine_count, safe_row, safe_column):
    """Coloca las minas al azar y calcula las minas vecinas de cada casilla.

    La casilla (safe_row, safe_column) nunca recibe una mina, así el primer
    movimiento del jugador siempre es seguro.
    """
    placed = 0
    while placed < mine_count:
        row = random.randint(0, rows - 1)
        column = random.randint(0, columns - 1)
        is_safe_cell = (row == safe_row and column == safe_column)
        if mine_board[row][column] != MINE and not is_safe_cell:
            mine_board[row][column] = MINE
            placed = placed + 1

    # Se cuentan las minas alrededor de cada casilla que no es mina
    for row in range(0, rows):
        for column in range(0, columns):
            if mine_board[row][column] != MINE:
                adjacent_mines = 0
                for d_row in range(-1, 2):
                    for d_column in range(-1, 2):
                        neighbor_row = row + d_row
                        neighbor_column = column + d_column
                        if 0 <= neighbor_row < rows and 0 <= neighbor_column < columns:
                            if mine_board[neighbor_row][neighbor_column] == MINE:
                                adjacent_mines = adjacent_mines + 1
                mine_board[row][column] = adjacent_mines


def reveal_cells(row, column, mine_board, visible_board, rows, columns):
    """Destapa una casilla. Si no tiene minas vecinas, destapa también sus vecinas.

    Devuelve la cantidad de casillas que se destaparon.
    """
    revealed_count = 0
    pending = [[row, column]]  # casillas que faltan por procesar

    while len(pending) > 0:
        current = pending.pop()
        current_row = current[0]
        current_column = current[1]

        if visible_board[current_row][current_column] != HIDDEN:
            continue  # ya estaba destapada o tiene bandera

        visible_board[current_row][current_column] = REVEALED
        revealed_count = revealed_count + 1

        if mine_board[current_row][current_column] == 0:
            for d_row in range(-1, 2):
                for d_column in range(-1, 2):
                    neighbor_row = current_row + d_row
                    neighbor_column = current_column + d_column
                    if 0 <= neighbor_row < rows and 0 <= neighbor_column < columns:
                        pending.append([neighbor_row, neighbor_column])

    return revealed_count


def get_cell_symbol(visible_board, mine_board, row, column, reveal_all):
    """Devuelve el texto con color que se usa para dibujar una casilla."""
    state = visible_board[row][column]
    value = mine_board[row][column]

    if reveal_all and value == MINE:
        if state == FLAGGED:
            return GREEN + "F" + RESET  # mina marcada correctamente
        return RED + "*" + RESET        # mina
    if state == FLAGGED:
        return YELLOW + "F" + RESET
    if state == HIDDEN:
        return GRAY + "■" + RESET
    if value == 0:
        return " "
    return NUMBER_COLORS[value] + str(value) + RESET


def print_board(visible_board, mine_board, rows, columns, reveal_all):
    """Imprime el tablero con las coordenadas de filas y columnas."""
    print()
    header = "    "
    for j in range(0, columns):
        header = header + f"{j:^3}"
    print(BOLD + header + RESET)
    print("    " + "---" * columns)

    for i in range(0, rows):
        line = f"{i:>2} |"
        for j in range(0, columns):
            line = line + " " + get_cell_symbol(visible_board, mine_board, i, j, reveal_all) + " "
        print(line)
    print()


def choose_difficulty():
    """Muestra el menú de dificultad y devuelve el índice del nivel elegido."""
    print("\n" + BOLD + "--- SELECT DIFFICULTY ---" + RESET)
    for i in range(0, len(DIFFICULTY_NAMES)):
        print(f"{i + 1}. {DIFFICULTY_NAMES[i]:<9} ({BOARD_SIZES[i]}x{BOARD_SIZES[i]} board, "
              f"{MINE_COUNTS[i]} mines, x{SCORE_MULTIPLIERS[i]} points)")
    return read_number("Choose an option: ", 1, len(DIFFICULTY_NAMES)) - 1


def play_minesweeper(user_index, scores):
    """Juega una partida y actualiza el récord del jugador si lo supera."""
    level = choose_difficulty()
    rows = BOARD_SIZES[level]
    columns = BOARD_SIZES[level]
    mine_count = MINE_COUNTS[level]
    multiplier = SCORE_MULTIPLIERS[level]

    mine_board = create_matrix(rows, columns, 0)          # minas y conteo de minas vecinas
    visible_board = create_matrix(rows, columns, HIDDEN)  # lo que ve el jugador

    mines_placed = False
    game_active = True
    result = ""
    game_score = 0
    safe_cells_left = (rows * columns) - mine_count
    flags_placed = 0

    print_title("LEVEL: " + DIFFICULTY_NAMES[level].upper())
    print("Actions: " + BOLD + "r" + RESET + " = reveal | " + BOLD + "f" + RESET +
          " = flag/unflag | " + BOLD + "q" + RESET + " = quit with your points")

    while game_active:
        print_board(visible_board, mine_board, rows, columns, False)
        print(f"Mines left: {RED}{mine_count - flags_placed}{RESET}   "
              f"Score: {YELLOW}{game_score}{RESET}")

        action = input("Action (r / f / q): ").lower()

        if action == "q":
            result = RESULT_QUIT
            game_active = False

        elif action == "r" or action == "f":
            row = read_number(f"Choose row (0 to {rows - 1}): ", 0, rows - 1)
            column = read_number(f"Choose column (0 to {columns - 1}): ", 0, columns - 1)

            if action == "f":
                if visible_board[row][column] == HIDDEN:
                    visible_board[row][column] = FLAGGED
                    flags_placed = flags_placed + 1
                elif visible_board[row][column] == FLAGGED:
                    visible_board[row][column] = HIDDEN
                    flags_placed = flags_placed - 1
                else:
                    print(RED + "You cannot flag a revealed cell." + RESET)

            else:  # action == "r"
                if visible_board[row][column] == FLAGGED:
                    print(RED + "That cell is flagged. Remove the flag first with 'f'." + RESET)
                elif visible_board[row][column] == REVEALED:
                    print(RED + "That cell is already revealed. Try another one." + RESET)
                else:
                    # Las minas se colocan en el primer movimiento para que siempre sea seguro
                    if not mines_placed:
                        place_mines(mine_board, rows, columns, mine_count, row, column)
                        mines_placed = True

                    if mine_board[row][column] == MINE:
                        result = RESULT_LOSS
                        game_active = False
                    else:
                        revealed = reveal_cells(row, column, mine_board, visible_board, rows, columns)
                        game_score = game_score + revealed * POINTS_PER_CELL * multiplier
                        safe_cells_left = safe_cells_left - revealed

                        if safe_cells_left == 0:
                            result = RESULT_WIN
                            game_active = False
        else:
            print(RED + "Invalid action. Use r, f or q." + RESET)

    # Fin de la partida
    if result == RESULT_LOSS:
        print_board(visible_board, mine_board, rows, columns, True)
        print(RED + BOLD + "BOOM! You stepped on a mine. You lost the game." + RESET)
        print("You score no points when you lose. Quit in time next game!")
        game_score = 0
    elif result == RESULT_WIN:
        print_board(visible_board, mine_board, rows, columns, True)
        bonus = WIN_BONUS * multiplier
        game_score = game_score + bonus
        print(GREEN + BOLD + "CONGRATULATIONS! You cleared the whole board." + RESET)
        print(f"Victory bonus: +{bonus} points")
    else:
        print(YELLOW + "You quit in time and kept your points." + RESET)

    print(f"\nScore for this game: {YELLOW}{game_score}{RESET}")
    if game_score > scores[user_index]:
        scores[user_index] = game_score
        print(GREEN + "New personal record saved to the leaderboard!" + RESET)


# ---------------------------------------------------------------
# Menús
# ---------------------------------------------------------------

def game_menu(username, user_index, scores, usernames):
    """Menú que se muestra después de iniciar sesión correctamente."""
    option = ""
    while option != "3":
        print_title("MINESWEEPER MENU")
        print(f"Player: {BOLD}{username}{RESET}   "
              f"High score: {YELLOW}{scores[user_index]}{RESET} pts\n")
        print("1. Play a game")
        print("2. View global leaderboard")
        print("3. Log out")
        option = input("Choose an option: ")

        if option == "1":
            play_minesweeper(user_index, scores)
        elif option == "2":
            show_leaderboard(usernames, scores)
        elif option == "3":
            print("Logging out...")
        else:
            print(RED + "Invalid option." + RESET)


def main():
    """Punto de entrada del programa: ciclo del menú principal."""
    # Usuario de prueba. Su contraseña también se guarda como hash.
    usernames = ["pro_gamer"]
    passwords = [hash_password("1234")]
    scores = [150]

    option = ""
    while option != "4":
        print_title("FINAL PROJECT - MINESWEEPER")
        print("1. Register")
        print("2. Log in")
        print("3. View leaderboard")
        print("4. Exit")
        option = input("Choose an option: ")

        if option == "1":
            register_user(usernames, passwords, scores)
        elif option == "2":
            login(usernames, passwords, scores)
        elif option == "3":
            show_leaderboard(usernames, scores)
        elif option == "4":
            print("Goodbye! Thanks for playing.")
        else:
            print(RED + "Invalid option." + RESET)


main()
