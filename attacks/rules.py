from utils.file_reader import read_file
from hash_utils import compare_hash

def variations(word):
    yield word.lower()
    yield word.upper()
    yield word.capitalize()

    for n in ["123", "1", "2026"]:
        yield word + n

    for s in ["@", "#", "$"]:
        yield word + s

    yield word.replace("a", "@").replace("s", "$").replace("o", "0").replace("i", "1")

def rule_attack(target, algo, progress=None, task=None):
    words = read_file("data/wordlist.txt")

    for word in words:
        word = word.strip()
        for item in variations(word):
            if progress and task:
                progress.update(task, description=f"[magenta]Rules: {item[:40]}")

            if compare_hash(item, target, algo):
                return item

    return None
