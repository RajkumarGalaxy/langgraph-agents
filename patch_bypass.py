"""
Add the Jupyter extensions to Cursor's signature-verification bypass list.

Root cause: Cursor enforces extension signature verification and keeps an
exemption list in its state DB under
    cursor.extensions.signatureVerificationBypassList
ms-python.python/debugpy are already on it (that is why they always load),
but ms-toolsai.jupyter is not -> its signature check fails ("extension files
have been modified") -> the core Jupyter extension is blocked -> the notebook
kernel picker is empty.

This script appends the Jupyter extension IDs to that list.
Cursor MUST be fully closed when this runs (the .bat handles that).
"""
import sqlite3
import json
import os
import shutil
import datetime

db = os.path.join(os.environ["APPDATA"], "Cursor", "User", "globalStorage", "state.vscdb")
if not os.path.exists(db):
    raise SystemExit(f"state.vscdb not found: {db}")

# Back up first.
backup = db + ".bak-" + datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
shutil.copy2(db, backup)
print("Backup written to:", backup)

KEY = "cursor.extensions.signatureVerificationBypassList"
ADD = [
    "ms-toolsai.jupyter",
    "ms-toolsai.jupyter-renderers",
    "ms-toolsai.vscode-jupyter-cell-tags",
    "ms-toolsai.vscode-jupyter-slideshow",
]

con = sqlite3.connect(db)
cur = con.cursor()
cur.execute("SELECT value FROM ItemTable WHERE key=?", (KEY,))
row = cur.fetchone()

try:
    current = json.loads(row[0]) if row and row[0] else []
    if not isinstance(current, list):
        current = []
except Exception:
    current = []

for ext in ADD:
    if ext not in current:
        current.append(ext)

cur.execute(
    "INSERT OR REPLACE INTO ItemTable(key, value) VALUES(?, ?)",
    (KEY, json.dumps(current)),
)
con.commit()
con.close()

print("\nBypass list now contains:")
for ext in current:
    marker = "  <- added" if ext in ADD else ""
    print(f"  {ext}{marker}")
print("\nDone. You can reopen Cursor now.")
