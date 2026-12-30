"""check.py FILE OLD : filming changes nothing: X and soap of every followed body are the same numbers as in the old record of the same white"""
import json, sys
a, b = json.load(open(sys.argv[1]))["bodies"], json.load(open(sys.argv[2]))["tracks"]
print("bodies", len(a), len(b), "X same", all(x["X"] == y["X"][:len(x["X"])] for x, y in zip(a, b)), "soap same", all(x["cells"] == y["soap"][:len(x["cells"])] for x, y in zip(a, b)), "records", len(a[0]["X"]))
