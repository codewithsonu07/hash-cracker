import itertools
import string
from hash_utils import compare_hash

def brute_force_attack(target, algo, minimum, maximum, progress=None, task=None):
    chars = string.ascii_letters + string.digits

    for length in range(minimum, maximum + 1):
        total = len(chars) ** length

        for idx, item in enumerate(itertools.product(chars, repeat=length)):
            password = "".join(item)

            if progress and task:
                progress.update(task, description=f"[yellow]Brute force (len {length}): {password}")

            if compare_hash(password, target, algo):
                return password

    return None
