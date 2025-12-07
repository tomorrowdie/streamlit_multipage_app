# import streamlit as st
# import numpy as np
# import time
# import random
# from datetime import datetime
#
#
# def show_page():
#     st.title("Minesweeper")
#     st.write("Classic Minesweeper game - click to reveal cells, right-click to flag mines")
#
#     # Initialize game state in session state
#     if 'minesweeper_board' not in st.session_state:
#         initialize_game()
#
#     # Game controls
#     col1, col2, col3 = st.columns(3)
#
#     with col1:
#         difficulty = st.selectbox(
#             "Difficulty",
#             ["Beginner (9x9, 10 mines)",
#              "Intermediate (16x16, 40 mines)",
#              "Expert (16x30, 99 mines)"],
#             index=0
#         )
#
#     with col2:
#         if st.button("New Game"):
#             initialize_game(difficulty)
#
#     with col3:
#         # Display mines left
#         mines_left = st.session_state.total_mines - sum(st.session_state.flags.flatten())
#         st.metric("Mines Left", mines_left)
#
#     # Game timer
#     if st.session_state.game_started and not st.session_state.game_over:
#         current_time = time.time()
#         elapsed_time = int(current_time - st.session_state.start_time)
#         st.session_state.elapsed_time = elapsed_time
#
#     # Display timer
#     st.metric("Time", f"{st.session_state.elapsed_time} seconds")
#
#     # Display game board
#     display_board()
#
#     # Game over message
#     if st.session_state.game_over:
#         if st.session_state.win:
#             st.success(f"🎉 Congratulations! You won in {st.session_state.elapsed_time} seconds!")
#         else:
#             st.error("💥 Game Over! You hit a mine.")
#
#         if st.button("Play Again"):
#             initialize_game(difficulty)
#
#
# def initialize_game(difficulty="Beginner (9x9, 10 mines)"):
#     """Initialize new game based on difficulty"""
#     # Set board dimensions and mine count based on difficulty
#     if "Beginner" in difficulty:
#         rows, cols, mines = 9, 9, 10
#     elif "Intermediate" in difficulty:
#         rows, cols, mines = 16, 16, 40
#     else:  # Expert
#         rows, cols, mines = 16, 30, 99
#
#     # Create game board
#     board = np.zeros((rows, cols), dtype=int)
#     revealed = np.zeros((rows, cols), dtype=bool)
#     flags = np.zeros((rows, cols), dtype=bool)
#
#     # Place mines randomly
#     mine_positions = random.sample(range(rows * cols), mines)
#     for pos in mine_positions:
#         r, c = pos // cols, pos % cols
#         board[r, c] = -1  # -1 represents a mine
#
#     # Calculate numbers for non-mine cells
#     for r in range(rows):
#         for c in range(cols):
#             if board[r, c] == -1:
#                 continue  # Skip mines
#
#             # Count adjacent mines
#             count = 0
#             for dr in [-1, 0, 1]:
#                 for dc in [-1, 0, 1]:
#                     if dr == 0 and dc == 0:
#                         continue
#
#                     nr, nc = r + dr, c + dc
#                     if 0 <= nr < rows and 0 <= nc < cols and board[nr, nc] == -1:
#                         count += 1
#
#             board[r, c] = count
#
#     # Store game state
#     st.session_state.minesweeper_board = board
#     st.session_state.revealed = revealed
#     st.session_state.flags = flags
#     st.session_state.rows = rows
#     st.session_state.cols = cols
#     st.session_state.total_mines = mines
#     st.session_state.game_over = False
#     st.session_state.win = False
#     st.session_state.start_time = time.time()
#     st.session_state.elapsed_time = 0
#     st.session_state.game_started = False
#
#
# def display_board():
#     """Display the game board using Streamlit components"""
#     rows = st.session_state.rows
#     cols = st.session_state.cols
#     board = st.session_state.minesweeper_board
#     revealed = st.session_state.revealed
#     flags = st.session_state.flags
#
#     # Colors for numbers
#     number_colors = {
#         1: "blue",
#         2: "green",
#         3: "red",
#         4: "purple",
#         5: "maroon",
#         6: "turquoise",
#         7: "black",
#         8: "gray"
#     }
#
#     # Create a container for the game board
#     board_container = st.container()
#
#     # We'll use HTML/CSS for better formatting
#     html_table = '<table style="border-collapse: collapse; font-family: Arial; font-weight: bold;">'
#
#     # Create each row of the board
#     for r in range(rows):
#         html_table += '<tr>'
#
#         for c in range(cols):
#             cell_id = f"{r}-{c}"
#
#             # Different cell style based on state
#             if st.session_state.game_over and board[r, c] == -1:
#                 # Show all mines when game is over
#                 cell_style = 'background-color: red;'
#                 cell_content = '💣'
#             elif flags[r, c]:
#                 cell_style = 'background-color: lightblue;'
#                 cell_content = '🚩'
#             elif not revealed[r, c]:
#                 cell_style = 'background-color: #aaa; cursor: pointer;'
#                 cell_content = '&nbsp;'
#             else:
#                 cell_style = 'background-color: #eee;'
#                 if board[r, c] == 0:
#                     cell_content = '&nbsp;'
#                 elif board[r, c] == -1:
#                     cell_content = '💣'
#                 else:
#                     color = number_colors.get(board[r, c], "black")
#                     cell_content = f'<span style="color: {color};">{board[r, c]}</span>'
#
#             # Create cell with click handlers
#             html_table += f'''
#             <td
#                 id="{cell_id}"
#                 style="{cell_style} width: 30px; height: 30px; text-align: center; border: 1px solid gray;"
#                 onclick="handleCellClick('{cell_id}')"
#                 oncontextmenu="handleRightClick('{cell_id}'); return false;"
#             >{cell_content}</td>
#             '''
#
#         html_table += '</tr>'
#
#     html_table += '</table>'
#
#     # JavaScript for handling clicks
#     js_code = '''
#     <script>
#         function handleCellClick(cellId) {
#             // Send left click action to Streamlit
#             const message = {
#                 type: "cellClick",
#                 cellId: cellId,
#                 clickType: "left"
#             };
#
#             // Use Streamlit's setComponentValue
#             if (window.parent.postMessage) {
#                 window.parent.postMessage({
#                     type: "streamlit:setComponentValue",
#                     value: message
#                 }, "*");
#             }
#         }
#
#         function handleRightClick(cellId) {
#             // Send right click action to Streamlit
#             const message = {
#                 type: "cellClick",
#                 cellId: cellId,
#                 clickType: "right"
#             };
#
#             // Use Streamlit's setComponentValue
#             if (window.parent.postMessage) {
#                 window.parent.postMessage({
#                     type: "streamlit:setComponentValue",
#                     value: message
#                 }, "*");
#             }
#         }
#     </script>
#     '''
#
#     # Combine HTML and JavaScript
#     board_html = f"{html_table}{js_code}"
#
#     # Display the board using HTML
#     board_container.markdown(board_html, unsafe_allow_html=True)
#
#     # Handle clicks using Streamlit components
#     click_data = st.experimental_component(
#         "minesweeper_component",
#         {},
#         key=f"board_{datetime.now().timestamp()}"
#     )
#
#     # Process click data
#     if click_data and not st.session_state.game_over:
#         handle_cell_click(click_data)
#
#
# def handle_cell_click(click_data):
#     """Handle cell clicks from the component"""
#     if "cellId" in click_data and "clickType" in click_data:
#         cell_id = click_data["cellId"]
#         click_type = click_data["clickType"]
#
#         # Parse row and column from cell ID
#         try:
#             r, c = map(int, cell_id.split("-"))
#
#             # Set game as started on first click
#             if not st.session_state.game_started:
#                 st.session_state.game_started = True
#                 st.session_state.start_time = time.time()
#
#             # Handle left click (reveal cell)
#             if click_type == "left":
#                 if not st.session_state.flags[r, c]:  # Don't reveal flagged cells
#                     reveal_cell(r, c)
#
#             # Handle right click (toggle flag)
#             elif click_type == "right":
#                 if not st.session_state.revealed[r, c]:  # Can only flag unrevealed cells
#                     st.session_state.flags[r, c] = not st.session_state.flags[r, c]
#
#             # Check for win condition
#             check_win()
#
#             # Force a rerun to update the board
#             st.rerun()
#
#         except Exception as e:
#             st.error(f"Error processing click: {e}")
#
#
# def reveal_cell(r, c):
#     """Reveal a cell and handle game logic"""
#     # If already revealed, do nothing
#     if st.session_state.revealed[r, c]:
#         return
#
#     # Reveal the cell
#     st.session_state.revealed[r, c] = True
#
#     # If it's a mine, game over
#     if st.session_state.minesweeper_board[r, c] == -1:
#         st.session_state.game_over = True
#         return
#
#     # If it's a 0, reveal adjacent cells (flood fill)
#     if st.session_state.minesweeper_board[r, c] == 0:
#         rows, cols = st.session_state.rows, st.session_state.cols
#
#         for dr in [-1, 0, 1]:
#             for dc in [-1, 0, 1]:
#                 if dr == 0 and dc == 0:
#                     continue
#
#                 nr, nc = r + dr, c + dc
#                 if 0 <= nr < rows and 0 <= nc < cols and not st.session_state.revealed[nr, nc]:
#                     reveal_cell(nr, nc)
#
#
# def check_win():
#     """Check if the player has won"""
#     # Win condition: all non-mine cells are revealed
#     total_cells = st.session_state.rows * st.session_state.cols
#     revealed_count = np.sum(st.session_state.revealed)
#     mine_count = st.session_state.total_mines
#
#     if revealed_count == total_cells - mine_count:
#         st.session_state.game_over = True
#         st.session_state.win = True
#
#
# if __name__ == "__main__":
#     show_page()


import streamlit as st
import numpy as np
import time
import random
from datetime import datetime
import itertools


class Sentence:
    """A logical sentence about a Minesweeper game."""

    def __init__(self, cells, count):
        self.cells = set(cells)
        self.count = count

    def known_mines(self):
        """Returns the set of all cells in self.cells known to be mines."""
        if len(self.cells) == self.count:
            return set(self.cells)
        return set()

    def known_safes(self):
        """Returns the set of all cells in self.cells known to be safe."""
        if self.count == 0:
            return set(self.cells)
        return set()

    def mark_mine(self, cell):
        """Updates internal knowledge representation given that cell is known to be a mine."""
        if cell in self.cells:
            self.cells.remove(cell)
            self.count -= 1

    def mark_safe(self, cell):
        """Updates internal knowledge representation given that cell is known to be safe."""
        if cell in self.cells:
            self.cells.remove(cell)


class MinesweeperAI:
    """Minesweeper game player"""

    def __init__(self, height=8, width=8):
        self.height = height
        self.width = width
        self.moves_made = set()
        self.mines = set()
        self.safes = set()
        self.knowledge = []

    def mark_mine(self, cell):
        """Marks a cell as a mine and updates all knowledge sentences."""
        self.mines.add(cell)
        for sentence in self.knowledge:
            sentence.mark_mine(cell)

    def mark_safe(self, cell):
        """Marks a cell as safe and updates all knowledge sentences."""
        self.safes.add(cell)
        for sentence in self.knowledge:
            sentence.mark_safe(cell)

    def add_knowledge(self, cell, count):
        """Adds knowledge about the game based on a safe cell and its neighboring mine count."""

        # Mark the cell as a move made and safe
        self.moves_made.add(cell)
        self.mark_safe(cell)

        # Find all unknown neighbors
        neighbors = set()
        for i in range(cell[0] - 1, cell[0] + 2):
            for j in range(cell[1] - 1, cell[1] + 2):
                if (i, j) != cell and 0 <= i < self.height and 0 <= j < self.width:
                    if (i, j) in self.mines:
                        count -= 1
                    elif (i, j) not in self.safes:
                        neighbors.add((i, j))

        # Only add non-empty sentences to knowledge
        if neighbors:
            self.knowledge.append(Sentence(neighbors, count))

        # Process all new knowledge
        self.infer_knowledge()

    def infer_knowledge(self):
        """Infers new knowledge from existing knowledge base."""
        updated = True

        while updated:
            updated = False
            new_knowledge = []
            known_mines = set()
            known_safes = set()

            # Identify known mines and safes
            for sentence in self.knowledge:
                known_mines.update(sentence.known_mines())
                known_safes.update(sentence.known_safes())

            # Mark all identified mines and safes
            for mine in known_mines:
                if mine not in self.mines:
                    self.mark_mine(mine)
                    updated = True
            for safe in known_safes:
                if safe not in self.safes:
                    self.mark_safe(safe)
                    updated = True

            # Remove empty sentences
            self.knowledge = [s for s in self.knowledge if s.cells]

            # Subset inference: If A ⊆ B, then B - A = count(B) - count(A)
            for sentence1 in self.knowledge:
                for sentence2 in self.knowledge:
                    if sentence1 != sentence2 and sentence1.cells.issubset(sentence2.cells):
                        new_cells = sentence2.cells - sentence1.cells
                        new_count = sentence2.count - sentence1.count
                        new_sentence = Sentence(new_cells, new_count)

                        if new_sentence not in self.knowledge and new_cells:
                            new_knowledge.append(new_sentence)
                            updated = True

            self.knowledge.extend(new_knowledge)
            self.knowledge = [s for s in self.knowledge if s.cells]

    def make_safe_move(self):
        """Returns a known safe move that has not been made yet."""
        for move in self.safes:
            if move not in self.moves_made:
                return move
        return None

    def make_random_move(self):
        """Returns a random move that is not known to be a mine and has not been made yet."""
        all_cells = set((i, j) for i in range(self.height) for j in range(self.width))
        possible_moves = list(all_cells - self.moves_made - self.mines)
        return random.choice(possible_moves) if possible_moves else None


def show_page():
    st.title("Minesweeper with AI")
    st.write("Classic Minesweeper game - click to reveal cells, right-click to flag mines, or let the AI play!")

    # Initialize game state in session state
    if 'minesweeper_board' not in st.session_state:
        initialize_game()

    # Initialize AI if not yet done
    if 'ai' not in st.session_state:
        initialize_ai()

    # Game controls
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        difficulty = st.selectbox(
            "Difficulty",
            ["Beginner (9x9, 10 mines)",
             "Intermediate (16x16, 40 mines)",
             "Expert (16x30, 99 mines)"],
            index=0
        )

    with col2:
        if st.button("New Game"):
            initialize_game(difficulty)
            initialize_ai()

    with col3:
        # Display mines left
        mines_left = st.session_state.total_mines - sum(st.session_state.flags.flatten())
        st.metric("Mines Left", mines_left)

    with col4:
        # AI Move button
        if st.button("AI Move") and not st.session_state.game_over:
            make_ai_move()

    # Game timer
    if st.session_state.game_started and not st.session_state.game_over:
        current_time = time.time()
        elapsed_time = int(current_time - st.session_state.start_time)
        st.session_state.elapsed_time = elapsed_time

    # Display timer
    st.metric("Time", f"{st.session_state.elapsed_time} seconds")

    # AI controls section
    with st.expander("AI Controls and Status"):
        ai_stats_col1, ai_stats_col2, ai_stats_col3 = st.columns(3)

        with ai_stats_col1:
            st.metric("Known Safe Cells", len(st.session_state.ai.safes))

        with ai_stats_col2:
            st.metric("Known Mines", len(st.session_state.ai.mines))

        with ai_stats_col3:
            st.metric("Knowledge Base Size", len(st.session_state.ai.knowledge))

        ai_col1, ai_col2 = st.columns(2)
        with ai_col1:
            if st.button("Auto Play (One Move)"):
                make_ai_move()

        with ai_col2:
            if st.button("Auto Play (Until Win/Lose)"):
                auto_play_game()

    # Display game board using Streamlit grid
    display_board_grid()

    # Game over message
    if st.session_state.game_over:
        if st.session_state.win:
            st.success(f"🎉 Congratulations! You won in {st.session_state.elapsed_time} seconds!")
        else:
            st.error("💥 Game Over! You hit a mine.")

        if st.button("Play Again"):
            initialize_game(difficulty)
            initialize_ai()


def initialize_ai():
    """Initialize new AI for the current game"""
    rows, cols = st.session_state.rows, st.session_state.cols
    st.session_state.ai = MinesweeperAI(height=rows, width=cols)


def make_ai_move():
    """Make a single AI move"""
    if st.session_state.game_over:
        return

    # If game hasn't started, start it
    if not st.session_state.game_started:
        st.session_state.game_started = True
        st.session_state.start_time = time.time()

    # Try to make a safe move first
    move = st.session_state.ai.make_safe_move()

    # If no safe moves, make a random move
    if move is None:
        move = st.session_state.ai.make_random_move()

    # If we have a move, reveal it
    if move:
        r, c = move
        reveal_cell(r, c)

        # Update AI knowledge based on the revealed cell
        if not st.session_state.game_over:
            cell_value = st.session_state.minesweeper_board[r, c]
            st.session_state.ai.add_knowledge((r, c), cell_value)

        # Check for win condition
        check_win()

        # Force a rerun to update the board
        st.rerun()
    else:
        st.warning("AI has no more moves to make.")


def auto_play_game():
    """Let the AI play the game automatically until win or lose"""
    if st.session_state.game_over:
        return

    # Start a new game if needed
    if not st.session_state.game_started:
        st.session_state.game_started = True
        st.session_state.start_time = time.time()

    # Keep making moves until game over
    max_moves = st.session_state.rows * st.session_state.cols
    move_count = 0

    while not st.session_state.game_over and move_count < max_moves:
        # Try to make a safe move first
        move = st.session_state.ai.make_safe_move()

        # If no safe moves, make a random move
        if move is None:
            move = st.session_state.ai.make_random_move()

        # If we have a move, reveal it
        if move:
            r, c = move
            reveal_cell(r, c)

            # Update AI knowledge based on the revealed cell
            if not st.session_state.game_over:
                cell_value = st.session_state.minesweeper_board[r, c]
                st.session_state.ai.add_knowledge((r, c), cell_value)

            # Check for win condition
            check_win()

            move_count += 1
        else:
            break

    # Force a rerun to update the board
    st.rerun()


def initialize_game(difficulty="Beginner (9x9, 10 mines)"):
    """Initialize new game based on difficulty"""
    # Set board dimensions and mine count based on difficulty
    if "Beginner" in difficulty:
        rows, cols, mines = 9, 9, 10
    elif "Intermediate" in difficulty:
        rows, cols, mines = 16, 16, 40
    else:  # Expert
        rows, cols, mines = 16, 30, 99

    # Create game board
    board = np.zeros((rows, cols), dtype=int)
    revealed = np.zeros((rows, cols), dtype=bool)
    flags = np.zeros((rows, cols), dtype=bool)

    # Place mines randomly
    mine_positions = random.sample(range(rows * cols), mines)
    for pos in mine_positions:
        r, c = pos // cols, pos % cols
        board[r, c] = -1  # -1 represents a mine

    # Calculate numbers for non-mine cells
    for r in range(rows):
        for c in range(cols):
            if board[r, c] == -1:
                continue  # Skip mines

            # Count adjacent mines
            count = 0
            for dr in [-1, 0, 1]:
                for dc in [-1, 0, 1]:
                    if dr == 0 and dc == 0:
                        continue

                    nr, nc = r + dr, c + dc
                    if 0 <= nr < rows and 0 <= nc < cols and board[nr, nc] == -1:
                        count += 1

            board[r, c] = count

    # Store game state
    st.session_state.minesweeper_board = board
    st.session_state.revealed = revealed
    st.session_state.flags = flags
    st.session_state.rows = rows
    st.session_state.cols = cols
    st.session_state.total_mines = mines
    st.session_state.game_over = False
    st.session_state.win = False
    st.session_state.start_time = time.time()
    st.session_state.elapsed_time = 0
    st.session_state.game_started = False


def display_board_grid():
    """Display the game board using Streamlit grid of buttons"""
    rows = st.session_state.rows
    cols = st.session_state.cols
    board = st.session_state.minesweeper_board
    revealed = st.session_state.revealed
    flags = st.session_state.flags

    # Get AI's knowledge about safe cells and mines
    ai_safes = st.session_state.ai.safes if 'ai' in st.session_state else set()
    ai_mines = st.session_state.ai.mines if 'ai' in st.session_state else set()

    # Create CSS for cell styling
    st.markdown("""
    <style>
    .mine-cell {
        width: 40px;
        height: 40px;
        font-size: 20px;
        display: flex;
        align-items: center;
        justify-content: center;
        background-color: #aaa;
        border: 1px solid gray;
    }
    .mine-cell-safe {
        border: 2px solid green !important;
    }
    .mine-cell-mine {
        border: 2px solid red !important;
    }
    .mine-cell-revealed {
        background-color: #eee;
    }
    .mine-cell-flag {
        background-color: lightblue;
    }
    .mine-cell-1 { color: blue; }
    .mine-cell-2 { color: green; }
    .mine-cell-3 { color: red; }
    .mine-cell-4 { color: purple; }
    .mine-cell-5 { color: maroon; }
    .mine-cell-6 { color: turquoise; }
    .mine-cell-7 { color: black; }
    .mine-cell-8 { color: gray; }
    </style>
    """, unsafe_allow_html=True)

    # Create the grid of cells using Streamlit columns
    for r in range(rows):
        # Create a row of columns
        cols_list = st.columns(cols)

        for c in range(cols):
            with cols_list[c]:
                cell_id = f"{r}-{c}"
                cell_value = board[r, c]
                is_revealed = revealed[r, c]
                is_flagged = flags[r, c]
                is_mine = cell_value == -1

                # Check if AI has knowledge about this cell
                is_ai_safe = (r, c) in ai_safes and not is_revealed
                is_ai_mine = (r, c) in ai_mines

                # Determine cell content and style
                if st.session_state.game_over and is_mine:
                    cell_content = "💣"
                    cell_class = "mine-cell mine-cell-revealed"
                elif is_flagged:
                    cell_content = "🚩"
                    cell_class = "mine-cell mine-cell-flag"
                elif is_revealed:
                    if cell_value == 0:
                        cell_content = " "
                    else:
                        cell_content = str(cell_value)
                    cell_class = f"mine-cell mine-cell-revealed mine-cell-{cell_value}"
                else:
                    cell_content = " "
                    cell_class = "mine-cell"
                    if is_ai_safe:
                        cell_class += " mine-cell-safe"
                    elif is_ai_mine:
                        cell_class += " mine-cell-mine"

                # Create cell HTML
                cell_html = f'<div class="{cell_class}" id="{cell_id}">{cell_content}</div>'
                st.markdown(cell_html, unsafe_allow_html=True)

                # Add click handlers using buttons that look like the cells
                if not is_revealed and not st.session_state.game_over:
                    col1, col2 = st.columns([1, 1])
                    with col1:
                        if st.button("🔍", key=f"reveal_{r}_{c}", help="Reveal cell"):
                            reveal_cell(r, c)
                            # Update AI knowledge
                            if not st.session_state.game_over:
                                cell_value = st.session_state.minesweeper_board[r, c]
                                st.session_state.ai.add_knowledge((r, c), cell_value)
                            # Check for win
                            check_win()
                            st.rerun()
                    with col2:
                        if st.button("🚩", key=f"flag_{r}_{c}", help="Flag/unflag as mine"):
                            toggle_flag(r, c)
                            st.rerun()


def reveal_cell(r, c):
    """Reveal a cell and handle game logic"""
    # If already revealed, do nothing
    if st.session_state.revealed[r, c]:
        return

    # If game hasn't started, start it
    if not st.session_state.game_started:
        st.session_state.game_started = True
        st.session_state.start_time = time.time()

    # Reveal the cell
    st.session_state.revealed[r, c] = True

    # If it's a mine, game over
    if st.session_state.minesweeper_board[r, c] == -1:
        st.session_state.game_over = True
        return

    # If it's a 0, reveal adjacent cells (flood fill)
    if st.session_state.minesweeper_board[r, c] == 0:
        rows, cols = st.session_state.rows, st.session_state.cols

        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                if dr == 0 and dc == 0:
                    continue

                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and not st.session_state.revealed[nr, nc]:
                    reveal_cell(nr, nc)


def toggle_flag(r, c):
    """Toggle a flag on a cell"""
    # Can only flag unrevealed cells
    if not st.session_state.revealed[r, c]:
        # Toggle the flag
        st.session_state.flags[r, c] = not st.session_state.flags[r, c]

        # If flagging a cell, mark it as a mine in AI's knowledge
        if st.session_state.flags[r, c]:
            st.session_state.ai.mark_mine((r, c))


def check_win():
    """Check if the player has won"""
    # Win condition: all non-mine cells are revealed
    total_cells = st.session_state.rows * st.session_state.cols
    revealed_count = np.sum(st.session_state.revealed)
    mine_count = st.session_state.total_mines

    if revealed_count == total_cells - mine_count:
        st.session_state.game_over = True
        st.session_state.win = True


if __name__ == "__main__":
    show_page()