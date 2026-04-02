const QUESTION_BANK = [
  { id: 'math_1', topic: 'Matematika', difficulty: 1, prompt: 'Kolik je 7 + 5?', options: ['10', '11', '12', '13'], correct: 2 },
  { id: 'math_2', topic: 'Matematika', difficulty: 2, prompt: 'Kolik je 9 × 6?', options: ['54', '56', '48', '63'], correct: 0 },
  { id: 'cz_1', topic: 'Čeština', difficulty: 1, prompt: 'Které slovo je podstatné jméno?', options: ['běžet', 'krásný', 'stůl', 'rychle'], correct: 2 },
  { id: 'cz_2', topic: 'Čeština', difficulty: 2, prompt: 'Najdi správně napsané slovo:', options: ['vyjímka', 'vyjímka', 'výjimka', 'vijímka'], correct: 2 },
  { id: 'eng_1', topic: 'Angličtina', difficulty: 1, prompt: "What is the opposite of 'big'?", options: ['small', 'high', 'long', 'young'], correct: 0 },
  { id: 'eng_2', topic: 'Angličtina', difficulty: 2, prompt: 'Choose the correct sentence:', options: ["She don't like apples.", "She doesn't likes apples.", "She doesn't like apples.", 'She not like apples.'], correct: 2 }
];

const state = {
  topics: [...new Set(QUESTION_BANK.map((q) => q.topic))].sort(),
  levels: {},
  answers: {},
  scores: {},
  currentQuestion: null
};

const intro = document.getElementById('intro');
const quiz = document.getElementById('quiz');
const result = document.getElementById('result');
const startBtn = document.getElementById('startBtn');
const restartBtn = document.getElementById('restartBtn');
const topicBadge = document.getElementById('topicBadge');
const progress = document.getElementById('progress');
const questionEl = document.getElementById('question');
const optionsEl = document.getElementById('options');
const feedbackEl = document.getElementById('feedback');
const diagnosticsEl = document.getElementById('diagnostics');

function init() {
  state.levels = Object.fromEntries(state.topics.map((t) => [t, 2.0]));
  state.answers = {};
  state.scores = Object.fromEntries(state.topics.map((t) => [t, []]));
  state.currentQuestion = null;
}

function chooseNextQuestion() {
  const unanswered = QUESTION_BANK.filter((q) => !(q.id in state.answers));
  if (!unanswered.length) return null;

  unanswered.sort((a, b) => {
    const da = Math.abs(a.difficulty - state.levels[a.topic]);
    const db = Math.abs(b.difficulty - state.levels[b.topic]);
    return da - db;
  });

  return unanswered[0];
}

function updateLevel(topic, isCorrect) {
  const step = isCorrect ? 0.6 : -0.7;
  const next = Math.max(1, Math.min(5, state.levels[topic] + step));
  state.levels[topic] = next;
}

function renderQuestion() {
  const q = chooseNextQuestion();
  if (!q) return finishQuiz();

  state.currentQuestion = q;
  topicBadge.textContent = `${q.topic} | obtížnost ${q.difficulty}`;
  progress.textContent = `${Object.keys(state.answers).length + 1}/${QUESTION_BANK.length}`;
  questionEl.textContent = q.prompt;
  feedbackEl.textContent = '';
  feedbackEl.className = 'feedback';
  optionsEl.innerHTML = '';

  q.options.forEach((option, idx) => {
    const btn = document.createElement('button');
    btn.className = 'option';
    btn.textContent = `${idx + 1}. ${option}`;
    btn.onclick = () => answer(idx);
    optionsEl.appendChild(btn);
  });
}

function answer(index) {
  const q = state.currentQuestion;
  const isCorrect = index === q.correct;

  state.answers[q.id] = isCorrect;
  state.scores[q.topic].push(isCorrect);
  updateLevel(q.topic, isCorrect);

  feedbackEl.textContent = isCorrect ? 'Správně!' : 'Špatně.';
  feedbackEl.className = `feedback ${isCorrect ? 'ok' : 'bad'}`;

  setTimeout(renderQuestion, 450);
}

function diagnose() {
  return state.topics.map((topic) => {
    const scoreList = state.scores[topic] || [];
    const successRate = scoreList.length ? scoreList.filter(Boolean).length / scoreList.length : 0;
    const level = state.levels[topic];

    if (successRate < 0.5) {
      return `${topic}: doporučení vrátit se k základům (úspěšnost ${Math.round(successRate * 100)} %).`;
    }

    if (successRate >= 0.75 && level >= 3) {
      return `${topic}: připraveno na pokročilejší úlohy (odhad úrovně ${level.toFixed(1)}).`;
    }

    return `${topic}: pokračovat v procvičování na střední obtížnosti (úroveň ${level.toFixed(1)}).`;
  });
}

function finishQuiz() {
  quiz.classList.add('hidden');
  result.classList.remove('hidden');
  diagnosticsEl.innerHTML = '';

  diagnose().forEach((line) => {
    const li = document.createElement('li');
    li.textContent = line;
    diagnosticsEl.appendChild(li);
  });
}

function startQuiz() {
  init();
  intro.classList.add('hidden');
  result.classList.add('hidden');
  quiz.classList.remove('hidden');
  renderQuestion();
}

startBtn.addEventListener('click', startQuiz);
restartBtn.addEventListener('click', startQuiz);
