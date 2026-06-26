from utils.file_reader import read_file
from hash_utils import compare_hash

def dictionary_attack(target, algo, progress=None, task=None):
    words = read_file("data/rockyou.txt")

    for word in words:
        word = word.strip()

        if progress and task:
            progress.update(task, advance=1, description=f"[cyan]Dictionary: {word[:40]}")

        if compare_hash(word, target, algo):
            return word

    return None
