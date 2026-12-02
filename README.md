A standalone Python CLI tool that collects personal profile details—name, surname, date of birth, nickname, family members, pet name, vehicle details, places, favorite color, favorite food, and extra words—and generates password/passphrase combinations into a text file capped at 10,000,000 (1 crore) entries without requiring rockyou.txt.

Features
Interactive Profile Prompts: Asks for key personal attributes and lets you press Enter to skip any field.

Smart Token Extraction: Parses date-of-birth components (day, month, 2-digit year, 4-digit year, compact digits) and splits vehicle details into words, codes, and numbers.

Casing & Permutation Expansion: Builds casing variants (lower, Capitalize, UPPER) and combines single terms, pairs, and triples with separators ("", "_", "-", ".", "@") and numeric/year suffixes.

Streaming & 1 Crore Cap: Streams lines directly to disk and stops cleanly at 10,000,000 entries to avoid loading huge lists into memory.

Requirements
Python: 3.10+ (uses standard library modules only: itertools, re, pathlib)

Disk Space: Up to ~80–120 MB depending on candidate length if generating a full 10,000,000-line file

Memory: Keep an eye on RAM usage if you enable the in-memory seen set on a full 10,000,000-entry run (typically ~600 MB–1 GB depending on string length)

Setup & Usage
Save the generator script as wordlist_gen.py.

Run it from your terminal:

Bash
python3 wordlist_gen.py
Answer the prompts when asked (or press Enter to skip optional fields):

First Name

Surname / Last Name

Date of Birth

Nickname

Family member names (comma-separated)

Pet name

Vehicle details

Places / cities / hometowns (comma-separated)

Favorite color(s) (comma-separated)

Favorite food(s) (comma-separated)

Any other words/details (comma-separated)

Output file name (defaults to profile_1cr.txt)

Customization
You can adjust behavior at the top of the script:

MAX_PASSWORDS: Change 10_000_000 if you want a smaller or larger output limit.

SEPARATORS: Add or remove joiners such as "_", "-", ".", or "@".

COMMON_NUMBERS: Customize default suffixes, years, or symbols appended to candidates.

Intended Use
Use this tool only for authorized security testing, password-strength auditing, or recovery on accounts and systems you own or have explicit permission to test.
