from flask import Flask, render_template, request, jsonify
import time

app = Flask(__name__)

# The board has 9 spots, numbered 0 to 8
# Each spot can be 'X', 'O', or empty ''

def check_winner(board):
    
    # Check if someone has won or if the game is a draw.

    # Args:
    #     board (list): The current board with 9 spots.

    # Returns:
    #     str or None: Returns 'X' or 'O' if someone won,
    #                  'Draw' if all spots are filled with no winner,
    #                  or None if the game is still going on.

    win_conditions = [
        [0,1,2], [3,4,5], [6,7,8],  # rows
        [0,3,6], [1,4,7], [2,5,8],  # columns
        [0,4,8], [2,4,6]            # diagonals
    ]
    for cond in win_conditions:
        a,b,c = cond
        if board[a] == board[b] == board[c] and board[a] != '':
            return board[a]
    if '' not in board:
        return 'Draw'
    return None

def minimax(board, is_maximizing):
    
    # Decide the best move for the AI player.

    # Args:
    #     board (list): The current board.
    #     is_maximizing (bool): True if it's AI's turn, False if it's player's turn.

    # Returns:
    #     dict: The best score and the best move position.
    
    winner = check_winner(board)
    if winner == 'O':
        return {'score': 1}
    elif winner == 'X':
        return {'score': -1}
    elif winner == 'Draw':
        return {'score': 0}

    if is_maximizing:
        best_score = -float('inf')
        best_move = None
        for i in range(9):
            if board[i] == '':
                board[i] = 'O'
                score = minimax(board, False)['score']
                board[i] = ''
                if score > best_score:
                    best_score = score
                    best_move = i
        return {'score': best_score, 'move': best_move}
    else:
        best_score = float('inf')
        best_move = None
        for i in range(9):
            if board[i] == '':
                board[i] = 'X'
                score = minimax(board, True)['score']
                board[i] = ''
                if score < best_score:
                    best_score = score
                    best_move = i
        return {'score': best_score, 'move': best_move}

@app.route('/')
def home():

    # Show the main game page.
    
    return render_template('index.html')

@app.route('/move', methods=['POST'])
def move():
    
    # Handle the player's move and the AI's move.

    # Expects:
    #     - board: current board state
    #     - player_move: where the player wants to move

    # Returns:
    #     Updated board and if someone won or not.

    data = request.get_json()
    board = data.get('board')
    player_move = data.get('player_move')

    # Check if the player's move is valid
    if board[player_move] != '':
        return jsonify({'error': 'Invalid move'}), 400

    board[player_move] = 'X'  # Player is 'X'

    winner = check_winner(board)
    if winner is not None:
        return jsonify({'board': board, 'winner': winner})

    # AI makes its move
    
    ai_move = minimax(board, True)['move']
    if ai_move is not None:
        board[ai_move] = 'O'

    winner = check_winner(board)
    return jsonify({'board': board, 'winner': winner})

if __name__ == '__main__':
    app.run(debug=True)
