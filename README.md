# 🔤 Spelling Corrector — NLP Lab 4

> **Probabilistic spelling correction using edit distance and corpus frequency.**  
> Built with Python + Tkinter · Dockerized for cross-platform use · NLP Lab 4 | AI-23 | NUTECH

---

## ✨ Features

| Feature | Description |
|---|---|
| **Top-N Suggestions** | Shows top 1–5 corrections ranked by corpus probability |
| **Edit Distance** | Displays exact Levenshtein distance for each suggestion |
| **Live Preview** | As-you-type hints before you press Check |
| **History Log** | Tracks recent corrections in one line |
| **Dark UI** | Modern dark theme with colour-coded confidence indicators |
| **Docker Ready** | Full X11-forwarded GUI runs inside Docker on any OS |

---

## 🖥️ Screenshot

```
┌─────────────────────────────────────────────────────────┐
│  🔤  Spelling Corrector          ✅ big.txt | 32,198 words│
├─────────────────────────────────────────────────────────┤
│  Enter a word:  [ speling_________ ]  [Check] [Clear]   │
│  Suggestions:   ●●●○○  3                                │
│  💡 Did you mean: spelling?                             │
├──────────┬──────────────┬──────────┬──────────┬─────────┤
│  Rank    │  Suggestion  │ Edit Dist│   P(w)   │ Conf.   │
├──────────┼──────────────┼──────────┼──────────┼─────────┤
│  🥇 #1   │  spelling    │  1 edit  │ 0.000042 │  High   │
│  🥈 #2   │  speeling    │  1 edit  │ 0.000001 │  Low    │
│  🥉 #3   │  spewing     │  2 edits │ 0.000008 │  Medium │
└──────────┴──────────────┴──────────┴──────────┴─────────┘
│  History: speling→spelling  | langage→language  | ...   │
└─────────────────────────────────────────────────────────┘
```

---

## 🚀 Quick Start

### Option A — Run Locally (VS Code / PyCharm)

**Requirements:** Python 3.9+, Tkinter (usually pre-installed)

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/spelling-corrector-nlp.git
cd spelling-corrector-nlp

# 2. (Optional) Create a virtual environment
python -m venv venv
source venv/bin/activate        # Linux/macOS
venv\Scripts\activate           # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
python app.py
```

> The app **automatically downloads** `big.txt` (~6MB) from norvig.com on first run.

---

### Option B — Run with Docker 🐳

Docker runs the GUI via **X11 display forwarding** — the app window appears on your desktop even though it runs inside a container.

#### 🪟 Windows (WSL2 + VcXsrv)

1. Install [VcXsrv](https://sourceforge.net/projects/vcxsrv/) and launch it with **"Disable access control"** checked.
2. In your WSL2 terminal:

```bash
export DISPLAY=$(grep nameserver /etc/resolv.conf | awk '{print $2}'):0
docker-compose up
```

#### 🐧 Linux

```bash
# Allow Docker to access your X server
xhost +local:docker

# Build and run
docker-compose up

# When done, revoke access
xhost -local:docker
```

#### 🍎 macOS (XQuartz)

1. Install [XQuartz](https://www.xquartz.org/) and open it.
2. In XQuartz Preferences → Security → check **"Allow connections from network clients"**.
3. Restart XQuartz, then:

```bash
export DISPLAY=:0
xhost +localhost
docker-compose up
```

---

### Option C — Build Docker Image Manually

```bash
# Build image
docker build -t spelling-corrector .

# Run on Linux
docker run --rm \
  -e DISPLAY=$DISPLAY \
  -v /tmp/.X11-unix:/tmp/.X11-unix \
  --network host \
  spelling-corrector

# Run on Windows/macOS (replace HOST_IP)
docker run --rm \
  -e DISPLAY=HOST_IP:0 \
  spelling-corrector
```

---

## 📁 Project Structure

```
spelling-corrector-nlp/
│
├── app.py                  # Main Tkinter GUI application
├── requirements.txt        # Python dependencies
├── Dockerfile              # Docker image definition
├── docker-compose.yml      # One-command Docker launcher
├── .gitignore              # Files excluded from git
└── README.md               # This file
```

---

## 🧠 How It Works

This corrector is based on **Peter Norvig's probabilistic model** (2007).

### Algorithm

```
Given a misspelled word w:

1. Generate candidates = {words 0, 1, or 2 edits away from w}
2. Filter to known words (words that appear in the corpus)
3. Rank by P(word) = frequency(word) / total_words
4. Return top-N highest-probability candidates
```

### Edit Operations (1 edit = 1 of these)

| Operation | Example |
|---|---|
| Deletion | `speling` → `speling` (remove a letter) |
| Insertion | `speling` → `spelilng` (add a letter) |
| Replacement | `korrect` → `correct` (swap one letter) |
| Transposition | `teh` → `the` (swap adjacent letters) |

### Levenshtein Distance (Dynamic Programming)

```python
dp[i][j] = min(
    dp[i-1][j]   + 1,  # deletion
    dp[i][j-1]   + 1,  # insertion
    dp[i-1][j-1] + (0 if s1[i-1]==s2[j-1] else 1)  # replacement
)
```

---

## 📦 Publishing to GitHub

```bash
# Initialize repository
git init
git add .
git commit -m "Initial commit — NLP Lab 4 Spelling Corrector"

# Add remote (replace with your GitHub repo URL)
git remote add origin https://github.com/YOUR_USERNAME/spelling-corrector-nlp.git

# Push
git branch -M main
git push -u origin main
```

---

## 🔧 VS Code Setup (Recommended)

1. Open the project folder in VS Code.
2. Install the **Python** extension.
3. Select your Python interpreter (`Ctrl+Shift+P` → `Python: Select Interpreter`).
4. Install deps: open the terminal (`Ctrl+\``) and run `pip install -r requirements.txt`.
5. Press `F5` or run `python app.py` in the terminal.

**Recommended extensions:**
- `ms-python.python` — Python language support
- `ms-azuretools.vscode-docker` — Docker management GUI

---

## 📚 References

- Norvig, P. (2007). [How to Write a Spelling Corrector](http://norvig.com/spell-correct.html)
- Levenshtein, V. (1966). Binary codes capable of correcting deletions, insertions, and reversals.
- NLTK Project. [Gutenberg Corpus](https://www.nltk.org/book/ch02.html)

---

*NLP Lab 4 · AI-23 · NUTECH · Spring 2026*
