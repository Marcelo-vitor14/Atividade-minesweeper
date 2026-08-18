import itertools
import random


class Sentence():
    """
    Logical statement about a Minesweeper game.
    """

    def __init__(self, cells, count):
        self.cells = set(cells)
        self.count = count

    def __eq__(self, other):
        return self.cells == other.cells and self.count == other.count

    def __str__(self):
        return f"{self.cells} = {self.count}"

    def known_mines(self):
        return self.cells.copy() if len(self.cells) == self.count and self.count > 0 else set()

    def known_safes(self):
        return self.cells.copy() if self.count == 0 else set()

    def mark_mine(self, cell):
        if cell in self.cells:
            self.cells.remove(cell)
            self.count -= 1

    def mark_safe(self, cell):
        self.cells.discard(cell)


class MinesweeperAI():
    """
    Minesweeper game player.
    """

    def __init__(self, height=8, width=8):
        self.height = height
        self.width = width
        self.moves_made = set()
        self.mines = set()
        self.safes = set()
        self.knowledge = []

    def mark_mine(self, cell):
        self.mines.add(cell)
        for sentence in self.knowledge:
            sentence.mark_mine(cell)

    def mark_safe(self, cell):
        self.safes.add(cell)
        for sentence in self.knowledge:
            sentence.mark_safe(cell)

    def add_knowledge(self, cell, count):
        self.moves_made.add(cell)
        self.mark_safe(cell)

        # encontra vizinhos validos e filtra minas e areas seguras descobertas
        r, c = cell
        neighbors = set()
        for i in range(r - 1, r + 2):
            for j in range(c - 1, c + 2):
                neighbor = (i, j)
                if (i, j) != cell and 0 <= i < self.height and 0 <= j < self.width:
                    if neighbor in self.mines:
                        count -= 1
                    elif neighbor not in self.safes:
                        neighbors.add(neighbor)

        # adiciona nova sentenca caso ela esteja vazia
        if neighbors:
            new_sentence = Sentence(neighbors, count)
            if new_sentence not in self.knowledge:
                self.knowledge.append(new_sentence)

        
        changed = True
        while changed:
            changed = False

            # Responsavel por identificar as minas e as areas seguras
            mines = set().union(*(s.known_mines() for s in self.knowledge))
            safes = set().union(*(s.known_safes() for s in self.knowledge))

            if mines:
                for mine in mines:
                    self.mark_mine(mine)
                changed = True

            if safes:
                for safe in safes:
                    self.mark_safe(safe)
                changed = True

            #Responsavel pela limpeza das senteças vazias
            self.knowledge = [s for s in self.knowledge if s.cells]

            
            new_sentences = []
            for s1, s2 in itertools.combinations(self.knowledge, 2):
                if s1.cells.issubset(s2.cells):
                    diff_cells = s2.cells - s1.cells
                    diff_count = s2.count - s1.count
                    infer = Sentence(diff_cells, diff_count)
                    if diff_cells and infer not in self.knowledge and infer not in new_sentences:
                        new_sentences.append(infer)
                elif s2.cells.issubset(s1.cells):
                    diff_cells = s1.cells - s2.cells
                    diff_count = s1.count - s2.count
                    infer = Sentence(diff_cells, diff_count)
                    if diff_cells and infer not in self.knowledge and infer not in new_sentences:
                        new_sentences.append(infer)

            if new_sentences:
                self.knowledge.extend(new_sentences)
                changed = True

    def make_safe_move(self):
        possible_moves = self.safes - self.moves_made
        return next(iter(possible_moves), None)

    def make_random_move(self):
        all_cells = set(itertools.product(range(self.height), range(self.width)))
        possible_moves = list(all_cells - self.moves_made - self.mines)
        return random.choice(possible_moves) if possible_moves else None