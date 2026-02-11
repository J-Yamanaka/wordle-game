import random
import uuid

import requests
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

# ゲーム状態を保持する辞書
games: dict[str, dict] = {}

# --- 単語リスト ---

FALLBACK_WORDS = [
    "about", "above", "abuse", "actor", "acute", "admit", "adopt", "adult",
    "after", "again", "agent", "agree", "ahead", "alarm", "album", "alert",
    "alien", "align", "alive", "alley", "allow", "alone", "along", "alter",
    "among", "angel", "anger", "angle", "angry", "apart", "apple", "apply",
    "arena", "argue", "arise", "armor", "array", "aside", "asset", "avoid",
    "award", "aware", "badly", "baker", "bases", "basic", "basis", "beach",
    "began", "begin", "being", "below", "bench", "bible", "birth", "black",
    "blade", "blame", "bland", "blank", "blast", "blaze", "bleed", "blend",
    "blind", "block", "blood", "bloom", "blown", "board", "bonus", "boost",
    "bound", "brain", "brand", "brave", "bread", "break", "breed", "brick",
    "brief", "bring", "broad", "broke", "brook", "brown", "brush", "buddy",
    "build", "built", "bunch", "burst", "buyer", "cabin", "cable", "camel",
    "candy", "carry", "catch", "cause", "chain", "chair", "chaos", "charm",
    "chart", "chase", "cheap", "check", "cheek", "cheer", "chess", "chest",
    "chief", "child", "china", "chunk", "claim", "clash", "class", "clean",
    "clear", "climb", "cling", "clock", "clone", "close", "cloth", "cloud",
    "coach", "coast", "coral", "could", "count", "court", "cover", "crack",
    "craft", "crane", "crash", "crazy", "cream", "creek", "crime", "crisp",
    "cross", "crowd", "crown", "cruel", "crush", "curve", "cycle", "daily",
    "dance", "death", "debug", "decay", "delay", "delta", "dense", "depth",
    "derby", "digit", "dirty", "doubt", "dozen", "draft", "drain",
    "drama", "drank", "drawn", "dream", "dress", "dried", "drift", "drill",
    "drink", "drive", "drone", "drops", "drove", "dying", "eager", "early",
    "earth", "eight", "elect", "elite", "email", "empty", "enemy", "enjoy",
    "enter", "entry", "equal", "error", "essay", "event", "every", "exact",
    "exist", "extra", "faint", "faith", "false", "fault", "feast", "fence",
    "fever", "fiber", "field", "fifth", "fifty", "fight", "final", "first",
    "fixed", "flame", "flash", "flesh", "float", "flood", "floor", "flour",
    "fluid", "flush", "focus", "force", "forge", "forth", "found", "frame",
    "frank", "fraud", "fresh", "front", "frost", "fruit", "fully", "funny",
    "ghost", "giant", "given", "glass", "globe", "gloom", "glory", "glove",
    "going", "grace", "grade", "grain", "grand", "grant", "grape", "graph",
    "grasp", "grass", "grave", "great", "green", "greet", "grief", "grind",
    "gross", "group", "grove", "grown", "guard", "guess", "guest",
    "guide", "guilt", "habit", "happy", "harsh", "heart", "heavy", "hedge",
    "hello", "hence", "honor", "horse", "hotel", "house", "human",
    "humor", "hurry", "ideal", "image", "imply", "index", "inner", "input",
    "irony", "issue", "ivory", "jewel", "joint", "judge", "juice", "knife",
    "knock", "known", "label", "lance", "large", "laser", "later", "laugh",
    "layer", "learn", "lease", "least", "leave", "legal", "lemon", "level",
    "light", "limit", "linen", "liver", "local", "logic", "loose", "lover",
    "lower", "lucky", "lunch", "lying", "magic", "major", "maker", "manor",
    "maple", "march", "match", "mayor", "media", "mercy", "merit",
    "metal", "meter", "might", "minor", "minus", "model", "money", "month",
    "moral", "motor", "mount", "mouse", "mouth", "moved", "movie", "music",
    "naive", "nerve", "never", "night", "noble", "noise", "north", "noted",
    "novel", "nurse", "nylon", "occur", "ocean", "offer", "often", "olive",
    "opera", "orbit", "order", "organ", "other", "ought", "outer", "owner",
    "oxide", "ozone", "paint", "panel", "panic", "paper", "patch", "pause",
    "peace", "peach", "pearl", "penny", "phase", "phone", "photo", "piano",
    "piece", "pilot", "pinch", "pitch", "pixel", "place", "plain", "plane",
    "plant", "plate", "plaza", "plead", "pluck", "point", "polar", "pound",
    "power", "press", "price", "pride", "prime", "print", "prior", "prize",
    "probe", "prone", "proof", "proud", "prove", "proxy", "psalm", "pulse",
    "punch", "pupil", "queen", "quest", "queue", "quick", "quiet", "quota",
    "quote", "radar", "radio", "raise", "rally", "range", "rapid", "ratio",
    "reach", "ready", "realm", "rebel", "refer", "reign", "relax", "reply",
    "rider", "ridge", "rifle", "right", "rigid", "risky", "rival", "river",
    "robin", "robot", "rocky", "rouge", "rough", "round", "route",
    "royal", "rugby", "ruler", "rural", "saint", "salad", "sauce", "scale",
    "scene", "scope", "score", "sense", "serve", "seven", "shade", "shake",
    "shall", "shame", "shape", "share", "shark", "sharp", "sheep", "sheer",
    "sheet", "shelf", "shell", "shift", "shine", "shirt", "shock", "shoot",
    "shore", "short", "shout", "sight", "silly", "since", "sixth", "sixty",
    "skill", "skull", "slate", "slave", "sleep", "slice", "slide", "slope",
    "small", "smart", "smell", "smile", "smoke", "snake", "solar", "solid",
    "solve", "sorry", "sound", "south", "space", "spare", "speak", "speed",
    "spend", "spill", "spine", "spite", "split", "spoke", "spoon", "sport",
    "spray", "squad", "stack", "staff", "stage", "stake", "stale", "stall",
    "stamp", "stand", "stare", "start", "state", "stays", "steam", "steel",
    "steep", "steer", "stern", "stick", "stiff", "still", "stock", "stone",
    "stood", "store", "storm", "story", "stove", "straw", "strip", "stuck",
    "stuff", "style", "sugar", "suite", "super", "surge", "swamp", "swear",
    "sweep", "sweet", "swift", "swing", "sword", "swore", "sworn", "syrup",
    "table", "taste", "teach", "teeth", "thank", "theme", "there", "thick",
    "thing", "think", "third", "those", "three", "threw", "throw", "thumb",
    "tiger", "tight", "tired", "title", "today", "token", "topic", "total",
    "touch", "tough", "towel", "tower", "toxic", "trace", "track", "trade",
    "trail", "train", "trait", "trash", "treat", "trend", "trial", "tribe",
    "trick", "tried", "troop", "truck", "truly", "trunk", "trust",
    "truth", "tumor", "twice", "twist", "ultra", "uncle", "under", "unfit",
    "union", "unite", "unity", "until", "upper", "upset", "urban", "usage",
    "usual", "utter", "valid", "value", "valve", "verse", "video", "vigor",
    "viral", "virus", "visit", "vital", "vivid", "vocal", "vodka", "voice",
    "voter", "wages", "waste", "watch", "water", "weave", "weigh", "weird",
    "whale", "wheat", "wheel", "where", "which", "while", "white", "whole",
    "whose", "width", "witch", "woman", "women", "world", "worry", "worse",
    "worst", "worth", "would", "wound", "wrist", "write", "wrong", "wrote",
    "yacht", "yield", "young", "youth",
]

# オンラインから取得した単語リスト（起動時に取得）
word_list: list[str] = []


def fetch_online_words() -> list[str]:
    """GitHub上の本家Wordle単語リストから5文字の英単語を取得する"""
    try:
        resp = requests.get(
            "https://raw.githubusercontent.com/tabatkins/wordle-list/main/words",
            timeout=10,
        )
        resp.raise_for_status()
        words = [w.strip().lower() for w in resp.text.strip().split("\n")
                 if len(w.strip()) == 5 and w.strip().isalpha()]
        print(f"[INFO] オンラインから {len(words)} 個の5文字単語を取得しました")
        return words
    except Exception as e:
        print(f"[WARN] オンライン単語取得に失敗: {e}")
        print("[INFO] フォールバック単語リストを使用します")
        return []


def get_word_list() -> list[str]:
    """使用する単語リストを返す"""
    if word_list:
        return word_list
    return FALLBACK_WORDS


def is_valid_guess(word: str) -> bool:
    """単語リストに含まれるか、またはDictionary APIで存在確認"""
    # まずWordleリストに含まれていればOK
    if word in valid_words_set:
        return True
    # リストにない場合はDictionary APIで補助チェック
    try:
        resp = requests.get(
            f"https://api.dictionaryapi.dev/api/v2/entries/en/{word}", timeout=3
        )
        return resp.status_code == 200
    except Exception:
        # API接続エラー時は許可する（ユーザー体験優先）
        return True


def check_guess(answer: str, guess: str) -> list[dict]:
    """推測を判定し、各文字の状態を返す"""
    result = [{"letter": "", "state": "absent"}] * 5
    answer_chars = list(answer)

    # 1パス目: 完全一致 (correct)
    for i in range(5):
        if guess[i] == answer[i]:
            result[i] = {"letter": guess[i], "state": "correct"}
            answer_chars[i] = None

    # 2パス目: 含まれるが位置違い (present)
    for i in range(5):
        if result[i]["state"] == "correct":
            continue
        if guess[i] in answer_chars:
            result[i] = {"letter": guess[i], "state": "present"}
            answer_chars[answer_chars.index(guess[i])] = None
        else:
            result[i] = {"letter": guess[i], "state": "absent"}

    return result


# --- ルート ---

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/new_game", methods=["POST"])
def new_game():
    words = get_word_list()
    answer = random.choice(words)
    game_id = str(uuid.uuid4())
    games[game_id] = {
        "answer": answer,
        "attempts": [],
        "max_attempts": 6,
        "finished": False,
    }
    return jsonify({"game_id": game_id, "max_attempts": 6})


@app.route("/api/guess", methods=["POST"])
def guess():
    data = request.get_json()
    game_id = data.get("game_id", "")
    word = data.get("word", "").lower().strip()

    if game_id not in games:
        return jsonify({"error": "ゲームが見つかりません"}), 404

    game = games[game_id]

    if game["finished"]:
        return jsonify({"error": "このゲームは終了しています"}), 400

    if len(word) != 5 or not word.isalpha():
        return jsonify({"error": "5文字の英単語を入力してください"}), 400

    # 単語の存在チェック
    if not is_valid_guess(word):
        return jsonify({"error": "辞書にない単語です"}), 400

    result = check_guess(game["answer"], word)
    game["attempts"].append({"word": word, "result": result})

    won = word == game["answer"]
    lost = len(game["attempts"]) >= game["max_attempts"] and not won

    if won or lost:
        game["finished"] = True

    response = {
        "result": result,
        "attempt": len(game["attempts"]),
        "won": won,
        "lost": lost,
    }
    if won or lost:
        response["answer"] = game["answer"]

    return jsonify(response)


# 起動時に単語リストを取得（gunicorn でもローカルでも動くように）
print("単語リストを取得中...")
word_list = fetch_online_words()
if not word_list:
    word_list = FALLBACK_WORDS
valid_words_set: set[str] = set(word_list) | set(FALLBACK_WORDS)
print(f"単語数: {len(word_list)}, 有効入力語数: {len(valid_words_set)}")

if __name__ == "__main__":
    print("サーバーを起動します: http://localhost:5000")
    app.run(debug=True, host="0.0.0.0", port=5000)
