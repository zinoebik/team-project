import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import copy
import random
from moves import pawn_moves, straight_moves, diagonal_moves, knight_moves, king_moves
from cards import CARDS

CELL_SIZE = 100
BOARD_SIZE = 8
START_BOARD = [
    ['r','n','b','q','k','b','n','r'],
    ['p']*8,
    [' ']*8,
    [' ']*8,
    [' ']*8,
    [' ']*8,
    ['P']*8,
    ['R','N','B','Q','K','B','N','R']
]

class Chess2Game:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Шахматы 2: Эпическая версия")
        self.root.resizable(False, False)

        self.board = [row.copy() for row in START_BOARD]
        self.selected = None
        self.turn = 'white'
        self.turn_counter = 0
        self.current_card = None

        self.canvas = tk.Canvas(self.root, width=CELL_SIZE*BOARD_SIZE, height=CELL_SIZE*BOARD_SIZE, bg="#f0d9b5")
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self.on_click)

        # Загружаем фигуры
        base_path="assets/figure/"
        def load_piece(path):
            img = Image.open(path).resize((CELL_SIZE,CELL_SIZE), Image.Resampling.LANCZOS)
            return ImageTk.PhotoImage(img)
        self.textures = {
            'R': load_piece(base_path+"chess-rook-white.png"),
            'N': load_piece(base_path+"chess-knight-white.png"),
            'B': load_piece(base_path+"chess-bishop-white.png"),
            'Q': load_piece(base_path+"chess-queen-white.png"),
            'K': load_piece(base_path+"chess-king-white.png"),
            'P': load_piece(base_path+"chess-pawn-white.png"),
            'r': load_piece(base_path+"chess-rook-black.png"),
            'n': load_piece(base_path+"chess-knight-black.png"),
            'b': load_piece(base_path+"chess-bishop-black.png"),
            'q': load_piece(base_path+"chess-queen-black.png"),
            'k': load_piece(base_path+"chess-king-black.png"),
            'p': load_piece(base_path+"chess-pawn-black.png")
        }

        self.canvas_items=[[None for _ in range(8)] for _ in range(8)]
        self.highlight_items=[]

        self.draw_board()
        self.root.mainloop()

    # ---------------- Рендер ----------------
    def draw_board(self):
        self.canvas.delete("all")
        self.highlight_items = []

        # Сетка клеток
        for i in range(BOARD_SIZE):
            for j in range(BOARD_SIZE):
                color = "#f0d9b5" if (i + j) % 2 == 0 else "#b58863"
                self.canvas.create_rectangle(j*CELL_SIZE,i*CELL_SIZE,(j+1)*CELL_SIZE,(i+1)*CELL_SIZE,
                                             fill=color, outline="black")

        # Фигуры
        for i in range(BOARD_SIZE):
            for j in range(BOARD_SIZE):
                piece = self.board[i][j]
                if piece != ' ':
                    self.canvas_items[i][j] = self.canvas.create_image(j*CELL_SIZE, i*CELL_SIZE, anchor='nw',
                                                                       image=self.textures[piece])

    # ---------------- Подсказки ----------------
    def show_highlights(self,pos):
        moves = self.get_moves(pos)
        for (r,c) in moves:
            item=self.canvas.create_rectangle(c*CELL_SIZE,r*CELL_SIZE,(c+1)*CELL_SIZE,(r+1)*CELL_SIZE,outline='yellow',width=3)
            self.highlight_items.append(item)

    def clear_highlights(self):
        for item in self.highlight_items:
            self.canvas.delete(item)
        self.highlight_items=[]

    # ---------------- Логика клика ----------------
    def on_click(self,event):
        row,col=event.y//CELL_SIZE,event.x//CELL_SIZE
        if self.selected:
            if (row,col) in self.get_moves(self.selected):
                self.make_move(self.selected,(row,col))
                self.turn_counter+=1
                if self.turn_counter%6==0:
                    self.draw_card()
            self.selected=None
            self.clear_highlights()
        else:
            piece=self.board[row][col]
            if piece!=' ' and ((piece.isupper() and self.turn=='white') or (piece.islower() and self.turn=='black')):
                self.selected=(row,col)
                self.show_highlights(self.selected)

    # ---------------- Карты ----------------
    def draw_card(self):
        self.current_card = random.choice(CARDS)

        # Создаем окно карты
        card_win = tk.Toplevel(self.root)
        card_win.title(f"Вытянута карта: {self.current_card}")
        card_win.resizable(False, False)
        card_win.config(bg="#fefbd8")

        # Размеры окна
        width, height = 300, 200

        # Получаем размеры экрана
        screen_width = card_win.winfo_screenwidth()
        screen_height = card_win.winfo_screenheight()

        # Центрирование
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        card_win.geometry(f"{width}x{height}+{x}+{y}")

        # Заголовок карты
        title_label = tk.Label(card_win, text=self.current_card, font=("Arial", 16, "bold"), bg="#fefbd8")
        title_label.pack(pady=10)

        # Описание эффекта
        desc_text = self.get_card_description(self.current_card)
        desc_label = tk.Label(card_win, text=desc_text, font=("Arial", 12), wraplength=280, justify="center",
                              bg="#fefbd8")
        desc_label.pack(pady=10)

        # Кнопка закрытия
        close_btn = tk.Button(card_win, text="Закрыть", command=card_win.destroy, bg="#c2f0c2",
                              font=("Arial", 12, "bold"))
        close_btn.pack(pady=10)

        # Применяем эффект карты сразу
        if self.current_card == "Меняемся!":
            self.swap_kings_queens()

    def swap_kings_queens(self):
        positions=[]
        for i in range(8):
            for j in range(8):
                if self.board[i][j] in ['K','Q','k','q']:
                    positions.append((i,j))
        if len(positions)==4:
            i1,j1=positions[0]; i2,j2=positions[1]; i3,j3=positions[2]; i4,j4=positions[3]
            self.board[i1][j1],self.board[i2][j2]=self.board[i2][j2],self.board[i1][j1]
            self.board[i3][j3],self.board[i4][j4]=self.board[i4][j4],self.board[i3][j3]
            self.draw_board()

    def get_card_description(self, card_name):
        descriptions = {
            "Грязь": "Лошади не могут ходить этот ход.",
            "Болезнь": "Король и ферзь теряют дальность ходов до 2 клеток.",
            "Плохой цемент": "Ладья ломает фигуру на конечной клетке хода, если она занята.",
            "Повышенная репутация": "Пешки могут двигаться на 1 клетку дальше в этом ходе.",
            "Меняемся!": "Короли и ферзи обеих сторон меняются местами."
        }
        return descriptions.get(card_name, "Эта карта ничего не делает.")

    # ---------------- Ходы ----------------
    def get_moves(self, pos):
        r, c = pos
        piece = self.board[r][c]
        moves = []

        if self.current_card == "Грязь" and piece.lower() == 'n':
            return []

        if piece.lower() == 'p':
            moves = pawn_moves(r, c, piece, self.board, self.current_card)
        elif piece.lower() == 'r':
            moves = straight_moves(r, c, piece, self.board)
        elif piece.lower() == 'b':
            moves = diagonal_moves(r, c, piece, self.board)
        elif piece.lower() == 'q':
            moves = straight_moves(r, c, piece, self.board) + diagonal_moves(r, c, piece, self.board)
            if self.current_card == "Болезнь":
                moves = [(nr, nc) for (nr, nc) in moves if abs(nr - r) <= 2 and abs(nc - c) <= 2]
        elif piece.lower() == 'n':
            moves = knight_moves(r, c, piece, self.board)
        elif piece.lower() == 'k':
            moves = king_moves(r, c, piece, self.board)

        # Фильтр шаха
        legal_moves=[]
        for move in moves:
            temp_board=copy.deepcopy(self.board)
            temp_board[move[0]][move[1]] = piece
            temp_board[r][c]=' '
            if not self.is_king_in_check(self.turn,temp_board):
                legal_moves.append(move)
        return legal_moves

    def is_king_in_check(self,color,board_state):
        king = 'K' if color == 'white' else 'k'
        for i in range(8):
            for j in range(8):
                if board_state[i][j]==king:
                    kr,kc=i,j
                    break
        for i in range(8):
            for j in range(8):
                piece = board_state[i][j]
                if piece!=' ' and (piece.isupper() != (color=='white')):
                    from moves import get_piece_moves
                    if (kr,kc) in get_piece_moves(i,j,board_state,ignore_check=True):
                        return True
        return False

    def make_move(self, start, end):
        r0, c0 = start
        r1, c1 = end
        piece = self.board[r0][c0]

        # Анимация движения
        self.animate_move(r0, c0, r1, c1, piece)

        # Логика карты Плохой цемент
        if self.current_card == "Плохой цемент" and piece.lower() == 'r' and self.board[r1][c1] != ' ':
            self.board[r1][c1] = ' '

        # Обновляем доску
        self.board[r1][c1] = piece
        self.board[r0][c0] = ' '
        self.canvas_items[r1][c1] = self.canvas_items[r0][c0]
        self.canvas_items[r0][c0] = None
        self.turn = 'black' if self.turn == 'white' else 'white'
        self.draw_board()

    def animate_move(self, r0, c0, r1, c1, piece):
        steps = 10
        dx = (c1 - c0) * CELL_SIZE / steps
        dy = (r1 - r0) * CELL_SIZE / steps
        img_id = self.canvas_items[r0][c0]

        for step in range(1, steps + 1):
            self.canvas.move(img_id, dx, dy)
            self.canvas.update()
            self.canvas.after(30)  # пауза 30 мс между кадрами
