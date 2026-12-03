Add Logging!!
Move all output text to Semantic data rather than pure text

Rework Player Party & Save system to use SQLite instead of Pickle, to prevent command injection by malicious actors (If I wanted to I can hack a save file and os.remove_tree(/) and nuke the server or another users computer)
