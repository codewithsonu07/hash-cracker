from pathlib import Path

def read_file(path):
    try:
        with open(path, "r", encoding="latin-1", errors="ignore") as file:
            return file.readlines()

    except FileNotFoundError:
        print("File missing:", path)
        return []

    except Exception as e:
        print("Error reading file:", e)
        return []