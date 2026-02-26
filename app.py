from flask import Flask, render_template, request, jsonify, session
import random
from flask_session import Session

app = Flask(__name__)

app.config["SECRET_KEY"] = "una_chiave_molto_sicura_per_la_sessione"
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

def controlla_vincitore(board):
    for i in range(3):
        if board[i][0] == board[i][1] == board[i][2] and board[i][0] != ' ':
            return board[i][0]
    for j in range(3):
        if board[0][j] == board[1][j] == board[2][j] and board[0][j] != ' ':
            return board[0][j]
    if board[0][0] == board[1][1] == board[2][2] and board[0][0] != ' ':
        return board[0][0]
    if board[0][2] == board[1][1] == board[2][0] and board[0][2] != ' ':
        return board[0][2]
    return None

def controlla_pareggio(board):
    for i in range(3):
        for j in range(3):
            if board[i][j] == ' ':
                return False
    return True

def trova_mossa_vincente(simbolo):
    board = session['board']
    for i in range(3):
        for j in range(3):
            if board[i][j] == ' ':
                board[i][j] = simbolo
                if controlla_vincitore(board):
                    board[i][j] = ' '
                    return (i, j)
                board[i][j] = ' '
    return None

def mossa_computer():
    board = session['board']
    mossa = trova_mossa_vincente('O')
    if mossa:
        board[mossa[0]][mossa[1]] = 'O'
        session['board'] = board
        return
    mossa = trova_mossa_vincente('X')
    if mossa:
        board[mossa[0]][mossa[1]] = 'O'
        session['board'] = board
        return
    if board[1][1] == ' ':
        board[1][1] = 'O'
        session['board'] = board
        return
    angoli = [(0,0), (0,2), (2,0), (2,2)]
    random.shuffle(angoli)
    for angolo in angoli:
        if board[angolo[0]][angolo[1]] == ' ':
            board[angolo[0]][angolo[1]] = 'O'
            session['board'] = board
            return
    celle_libere = [(i,j) for i in range(3) for j in range(3) if board[i][j] == ' ']
    if celle_libere:
        i,j = random.choice(celle_libere)
        board[i][j] = 'O'
        session['board'] = board

@app.route('/')
def home():
    board = [[' ']*3 for _ in range(3)]
    turno = random.choice(['giocatore', 'computer'])
    turno_iniziale = turno
    session['board'] = board
    session['turno'] = turno
    session['turno_iniziale'] = turno_iniziale
    if turno == 'computer':
        mossa_computer()
        session['turno'] = 'giocatore'
    return render_template('index.html')

@app.route('/mossa', methods=['POST'])
def mossa():
    board = session['board']
    turno = session['turno']
    dati = request.get_json()
    riga = dati['riga']
    colonna = dati['colonna']
    risultato = None
    if turno == 'giocatore' and board[riga][colonna] == ' ':
        board[riga][colonna] = 'X'
        session['board'] = board
        turno = 'computer'
        session['turno'] = turno
        vincitore = controlla_vincitore(board)
        if vincitore:
            risultato = f'Ha vinto {vincitore}!'
            return jsonify({'board': board, 'risultato': risultato})
        if controlla_pareggio(board):
            risultato = 'Pareggio!'
            return jsonify({'board': board, 'risultato': risultato})
        mossa_computer()
        turno = 'giocatore'
        session['turno'] = turno
        vincitore = controlla_vincitore(board)
        if vincitore:
            risultato = f'Ha vinto {vincitore}!'
            return jsonify({'board': board, 'risultato': risultato})
        if controlla_pareggio(board):
            risultato = 'Pareggio!'
            return jsonify({'board': board, 'risultato': risultato})
    return jsonify({'board': board, 'risultato': None})

@app.route('/reset', methods=['POST'])
def reset():
    board = [[' ']*3 for _ in range(3)]
    turno = random.choice(['giocatore', 'computer'])
    turno_iniziale = turno
    session['board'] = board
    session['turno'] = turno
    session['turno_iniziale'] = turno_iniziale
    if turno == 'computer':
        mossa_computer()
        session['turno'] = 'giocatore'
    return jsonify({'board': session['board'], 'turno_iniziale': session['turno_iniziale']})

@app.route('/stato', methods=['GET'])
def stato():
    return jsonify({
        'board': session.get('board', [[' ']*3 for _ in range(3)]),
        'turno_iniziale': session.get('turno_iniziale', 'giocatore')
    })

if __name__ == '__main__':
    app.run(debug=True)