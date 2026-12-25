"""Content of the public course page: the 8 modules and their checkpoint quizzes.

The lesson text itself is in templates/_course_lessons.html.
"""
import math

MODULES = [
    {"n": 1, "act": "Start here", "era": "Foundations", "title": "What Is AI?",
     "line": "What AI really means, the four circles of AI, and where you already use it.",
     "quiz": [
         {"q": "Which sentence best describes AI today?",
          "options": ["Machines that feel and think exactly like humans",
                      "Computer systems that do tasks that normally need human intelligence",
                      "Any robot with arms and legs"],
          "answer": 1,  # position of the right option, counting from 0
          "why": "AI is about tasks like seeing, language and decisions. Most of it has no body at all, and it does not feel or think like a person."},
         {"q": "A spam filter that learns from thousands of example emails is an example of…",
          "options": ["Machine learning",
                      "General AI",
                      "Science fiction"],
          "answer": 0,  # position of the right option, counting from 0
          "why": "It learns its own rules from examples instead of being given them: that is machine learning."},
         {"q": "\"Narrow AI\" means AI that…",
          "options": ["Can do anything a human can do",
                      "Runs on very small computers",
                      "Is very good at one specific kind of task"],
          "answer": 2,  # position of the right option, counting from 0
          "why": "Narrow AI excels at specific jobs. Almost all AI in use today is narrow."},
     ]},
    {"n": 2, "act": "Act I · Past", "era": "Antiquity – 1950", "title": "The Dream of Thinking Machines",
     "line": "Myths, Ada Lovelace, the first artificial neuron and Alan Turing's big question.",
     "quiz": [
         {"q": "Who asked \"Can machines think?\" in a famous 1950 paper?",
          "options": ["Ada Lovelace",
                      "Alan Turing",
                      "John McCarthy"],
          "answer": 1,  # position of the right option, counting from 0
          "why": "Alan Turing's paper \"Computing Machinery and Intelligence\" proposed the imitation game, now the Turing Test."},
         {"q": "The Turing Test checks whether…",
          "options": ["A judge can tell a machine's chat apart from a human's",
                      "A computer can calculate faster than a human",
                      "A robot can walk across a room"],
          "answer": 0,  # position of the right option, counting from 0
          "why": "If a judge chatting by text cannot reliably tell machine from human, the machine passes."},
         {"q": "What did McCulloch and Pitts describe in 1943?",
          "options": ["The first chatbot",
                      "The first home computer",
                      "A mathematical model of a brain cell (artificial neuron)"],
          "answer": 2,  # position of the right option, counting from 0
          "why": "Their artificial neuron is the ancestor of every neural network used today."},
     ]},
    {"n": 3, "act": "Act I · Past", "era": "1950s – 1960s", "title": "The Birth of a Field",
     "line": "Dartmouth 1956, the Perceptron, the first chatbot and the first thinking robot.",
     "quiz": [
         {"q": "Where was AI launched as a field of research in 1956?",
          "options": ["Dartmouth College",
                      "Oxford University",
                      "Silicon Valley"],
          "answer": 0,  # position of the right option, counting from 0
          "why": "The Dartmouth workshop, organised by McCarthy, Minsky, Rochester and Shannon, gave AI its name."},
         {"q": "ELIZA, created in 1966, was…",
          "options": ["A chess computer",
                      "An early chatbot that imitated a therapist",
                      "A self-driving car"],
          "answer": 1,  # position of the right option, counting from 0
          "why": "ELIZA only matched patterns in text, yet many people confided in it."},
         {"q": "\"Symbolic AI\" tries to create intelligence mainly through…",
          "options": ["Learning from millions of photos",
                      "Copying the human body",
                      "Logic and hand-written rules"],
          "answer": 2,  # position of the right option, counting from 0
          "why": "Symbolic AI (\"Good Old-Fashioned AI\") is built on explicit rules: if this, then that."},
     ]},
    {"n": 4, "act": "Act I · Past", "era": "1970s – 1990s", "title": "Winters and Comebacks",
     "line": "Funding freezes, expert systems, backpropagation and Deep Blue's chess victory.",
     "quiz": [
         {"q": "An \"AI winter\" is…",
          "options": ["A period when funding and interest in AI collapsed",
                      "An AI that predicts the weather",
                      "A way of cooling computer chips"],
          "answer": 0,  # position of the right option, counting from 0
          "why": "When results did not match the hype, money dried up. This happened twice: mid-1970s and late 1980s."},
         {"q": "Expert systems worked by…",
          "options": ["Learning from millions of images",
                      "Following rules written down by human experts",
                      "Guessing randomly until correct"],
          "answer": 1,  # position of the right option, counting from 0
          "why": "They captured expert knowledge as rules, which made them brittle when reality got messy."},
         {"q": "What happened in 1997?",
          "options": ["Siri was launched",
                      "AlphaGo won at Go",
                      "IBM's Deep Blue beat chess champion Garry Kasparov"],
          "answer": 2,  # position of the right option, counting from 0
          "why": "Deep Blue's victory was a landmark moment for AI in public imagination."},
     ]},
    {"n": 5, "act": "Act II · Present", "era": "Core concepts", "title": "How Machines Learn",
     "line": "Data, training, models and neural networks, explained without any maths.",
     "quiz": [
         {"q": "In machine learning, a model improves by…",
          "options": ["Finding patterns in training data",
                      "A programmer typing every rule",
                      "Reading the internet live while you use it"],
          "answer": 0,  # position of the right option, counting from 0
          "why": "It adjusts itself using examples and their answers: data + answers produce the rules."},
         {"q": "If the training data is biased, the model will most likely…",
          "options": ["Automatically fix the bias",
                      "Learn and repeat that bias",
                      "Refuse to work"],
          "answer": 1,  # position of the right option, counting from 0
          "why": "Garbage in, garbage out: a model only knows what its data shows it."},
         {"q": "In a neural network, \"weights\" are…",
          "options": ["The heavy hardware it runs on",
                      "The size of the dataset",
                      "Numbers adjusted during training that control how signals pass"],
          "answer": 2,  # position of the right option, counting from 0
          "why": "Training nudges these weights a little each time the network is wrong."},
     ]},
    {"n": 6, "act": "Act II · Present", "era": "2006 – 2017", "title": "The Deep Learning Revolution",
     "line": "Big data, GPUs, AlexNet, AlphaGo and the invention of the Transformer.",
     "quiz": [
         {"q": "Which three ingredients powered the deep learning boom?",
          "options": ["Big data, powerful GPUs, better algorithms",
                      "Smartphones, social media, Wi-Fi",
                      "Robots, satellites, lasers"],
          "answer": 0,  # position of the right option, counting from 0
          "why": "Together they made decades-old neural network ideas finally work at scale."},
         {"q": "Why is AlexNet (2012) so famous?",
          "options": ["It was the first chatbot",
                      "It crushed an image-recognition challenge using deep learning on GPUs",
                      "It beat a chess champion"],
          "answer": 1,  # position of the right option, counting from 0
          "why": "AlexNet's big win on ImageNet kick-started the modern AI boom."},
         {"q": "What did the 2017 paper \"Attention Is All You Need\" introduce?",
          "options": ["The Turing Test",
                      "The first GPU",
                      "The Transformer"],
          "answer": 2,  # position of the right option, counting from 0
          "why": "The Transformer is the design inside today's large language models."},
     ]},
    {"n": 7, "act": "Act II · Present", "era": "2018 – today", "title": "The Generative Era",
     "line": "Large language models, AlphaFold, Nobel Prizes, AI agents, and AI's limits.",
     "quiz": [
         {"q": "A large language model writes text by…",
          "options": ["Predicting the next token again and again",
                      "Copying a finished answer from a database",
                      "Looking up every word in a dictionary"],
          "answer": 0,  # position of the right option, counting from 0
          "why": "It scores possible next tokens, picks one, and repeats, at enormous scale."},
         {"q": "What did AlphaFold help scientists do?",
          "options": ["Design websites",
                      "Predict the 3D shapes of proteins",
                      "Win at video games"],
          "answer": 1,  # position of the right option, counting from 0
          "why": "This breakthrough helped earn Demis Hassabis and John Jumper the 2024 Nobel Prize in Chemistry."},
         {"q": "An AI \"hallucination\" is when…",
          "options": ["The AI generates an image",
                      "The AI falls asleep",
                      "The AI states something false with confidence"],
          "answer": 2,  # position of the right option, counting from 0
          "why": "That's why you should always check important facts that an AI gives you."},
     ]},
    {"n": 8, "act": "Act III · Future", "era": "What comes next", "title": "What Happens Next",
     "line": "Three horizons, the promise and the risks, and the skills to thrive with AI.",
     "quiz": [
         {"q": "In AI safety, \"alignment\" means…",
          "options": ["Making AI systems pursue goals that match human values and intentions",
                      "Lining up computer servers neatly",
                      "Making AI faster"],
          "answer": 0,  # position of the right option, counting from 0
          "why": "Alignment is about AI doing what people actually intend, honestly and reliably."},
         {"q": "What do experts say about when general AI (AGI) will arrive?",
          "options": ["It definitely arrives next year",
                      "They disagree widely on whether and when",
                      "It already exists everywhere"],
          "answer": 1,  # position of the right option, counting from 0
          "why": "Predictions vary enormously. Be careful of anyone who sounds completely certain."},
         {"q": "Which habit helps you most in an AI-powered world?",
          "options": ["Trust every AI answer",
                      "Avoid AI completely",
                      "Use AI, but verify its answers and keep learning"],
          "answer": 2,  # position of the right option, counting from 0
          "why": "Curiosity plus critical thinking lets you get the benefits while avoiding the traps."},
     ]},
]
QUESTION_COUNT = sum(len(m["quiz"]) for m in MODULES)


def _stars(count=110):
    """The same scattered stars on every visit."""
    stars, seed = [], 11

    def rnd():
        nonlocal seed
        seed = (seed * 9301 + 49297) % 233280
        return seed / 233280

    for _ in range(count):
        size = 0.8 + rnd() * 1.8
        stars.append({"size": f"{size:.1f}px", "x": f"{rnd() * 100:.2f}%",
                      "y": f"{rnd() * 100:.2f}%", "o": f"{0.2 + rnd() * 0.6:.2f}"})
    return stars


def _globe(count=64, radius=200):
    """Nodes and rings of the CSS 3D globe."""
    nodes = []
    for k in range(count):
        lat = math.degrees(math.asin(1 - 2 * (k + 0.5) / count))
        lon = (k * 137.508) % 360
        d = 12 if k % 6 == 0 else 7
        violet = k % 3 == 0
        nodes.append({"size": f"{d}px", "m": f"{-d / 2}px",
                      "c": "#A98BFF" if violet else "#5CE1F2",
                      "glow": "rgba(169,139,255,.75)" if violet else "rgba(92,225,242,.75)",
                      "t": f"rotateY({lon:.1f}deg) rotateX({lat:.1f}deg) translateZ({radius}px)"})

    def ring(r, transform):
        return {"size": f"{2 * r}px", "m": f"{-r}px", "t": transform}

    small = round(radius * math.cos(math.pi / 4))
    rings = [ring(radius, f"rotateY({a}deg)") for a in range(0, 180, 30)]
    rings += [ring(radius, "rotateX(90deg)"),
              ring(small, f"rotateX(90deg) translateZ({small}px)"),
              ring(small, f"rotateX(90deg) translateZ(-{small}px)")]
    return nodes, rings


STARS = _stars()
NODES, RINGS = _globe()
