# Hash generation utilities

import hashlib

def generate_md5(text):
    return hashlib.md5(text.encode()).hexdigest()

def generate_sha1(text):
    return hashlib.sha1(text.encode()).hexdigest()

def generate_sha256(text):
    return hashlib.sha256(text.encode()).hexdigest()

def generate_sha512(text):
    return hashlib.sha512(text.encode()).hexdigest()

def compare_hash(password, target, algorithm):
    algorithm = algorithm.lower()

    functions = {
        "md5": generate_md5,
        "sha1": generate_sha1,
        "sha256": generate_sha256,
        "sha512": generate_sha512
    }

    if algorithm not in functions:
        return False

    return functions[algorithm](password) == target
