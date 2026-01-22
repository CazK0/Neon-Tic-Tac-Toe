from flask import Flask, render_template, session, jsonify, request
import random

app = Flask(__name__)
app.secret_key = 'chaos_tic_tac_toe_key'

def check_winner(board):
    wins = [
        (0, 1, 2), (3, 4, 5), (6, 7, 8),
        (0, 3, 6), (1, 4, 7), (2, 5, 8),
        (0, 4, 8), (2, 4, 6)
    ]
    for a, b, c in wins:
        if board[a] == board[b] == board[c] and board[a] != "":
            return board[a]
    return None

@app.route('/')
def index():
    session.clear()
    session['board'] = [""] * 9
    session['moves_queue'] = {'X': [], 'O': []}
    session['game_over'] = False
    return render_template('index.html')

@app.route('/move', methods=['POST'])
def move():
    if session.get('game_over'):
        return jsonify({'status': 'Game Over'})

    data = request.json
    idx = int(data.get('index'))
    board = session['board']
    moves = session['moves_queue']

    if board[idx] == "":
        removed_index = None
        if len(moves['X']) >= 3:
            oldest = moves['X'].pop(0)
            board[oldest] = ""
            removed_index = oldest
        board[idx] = "X"
        moves['X'].append(idx)
        session['board'] = board
        session['moves_queue'] = moves

        winner = check_winner(board)
        if winner:
            session['game_over'] = True
            return jsonify({'board': board, 'winner': winner, 'moves': moves})


        empty_spots = [i for i, x in enumerate(board) if x == ""]
        if empty_spots:
            comp_move = random.choice(empty_spots)
            if len(moves['O']) >= 3:
                oldest_o = moves['O'].pop(0)
                board[oldest_o] = ""
            board[comp_move] = "O"
            moves['O'].append(comp_move)
            session['board'] = board
            session['moves_queue'] = moves
            winner = check_winner(board)
            if winner:
                session['game_over'] = True
                return jsonify({'board': board, 'winner': winner, 'moves': moves})

    return jsonify({'board': board, 'winner': None, 'moves': moves})

@app.route('/reset', methods=['POST'])
def reset():
    session['board'] = [""] * 9
    session['moves_queue'] = {'X': [], 'O': []}
    session['game_over'] = False
    return jsonify({'board': session['board']})

if __name__ == '__main__':
    app.run(debug=True, port=5001)