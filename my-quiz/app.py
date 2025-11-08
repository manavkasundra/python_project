from flask import Flask, render_template, request, jsonify, session
import secrets

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)

quiz = [
    {"q": "What is the correct file extension for Python files?", 
     "options": [".pyth", ".pt", ".py", ".pyt"], 
     "answer": 2},
    {"q": "Which of the following is used for comments in Python?", 
     "options": ["//", "#", "/*", "@"], 
     "answer": 0},
    {"q": "Is Python case-sensitive with identifiers?", 
     "options": ["yes", "no"], 
     "answer": 0},
    {"q": "What will be the output of print(4 + 3 % 5)?", 
     "options": ["5", "7", "3", "1.5"], 
     "answer": 1},
    {"q": "How do you exit a loop in Python prematurely?", 
     "options": ["skip", "next", "break", "end"], 
     "answer": 2}
]

@app.route('/')
def home():
    session.clear()
    return render_template('quiz.html')

@app.route('/question/<int:num>')
def get_question(num):
    if num < len(quiz):
        q = quiz[num].copy()
        q.pop('answer', None)
        return jsonify(q)
    return jsonify({'error': 'No more questions'}), 404

@app.route('/check', methods=['POST'])
def check_answer():
    data = request.json
    num = data['num']
    answer = data['answer']
    correct = (answer == quiz[num]['answer'])
    if 'answers' not in session:
        session['answers'] = []
    session['answers'].append({'num': num, 'user': answer, 'correct': correct})
    session.modified = True
    return jsonify({'correct': correct, 'answer': quiz[num]['answer']})

@app.route('/results')
def results():
    answers = session.get('answers', [])
    score = sum(1 for a in answers if a['correct'])
    review = []
    for ans in answers:
        q = quiz[ans['num']]
        review.append({
            'q': q['q'],
            'options': q['options'],
            'user': ans['user'],
            'correct': q['answer'],
            'isCorrect': ans['correct']
        })
    return jsonify({
        'total': len(quiz),
        'score': score,
        'wrong': len(quiz) - score,
        'percent': round((score / len(quiz)) * 100),
        'review': review
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)
