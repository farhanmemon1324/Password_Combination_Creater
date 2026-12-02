import itertools
import re
from pathlib import Path

MAX_PASSWORDS = 10_000_000
SEPARATORS = ["", "_", "-", ".", "@"]
COMMON_NUMBERS = [
    "", "1", "7", "12", "123", "1234", "12345", "123456",
    "01", "99", "100", "2020", "2021", "2022", "2023",
    "2024", "2025", "2026", "!"
]


def parse_comma_list(raw: str) -> list[str]:
    return [part.strip() for part in raw.split(",") if part.strip()]


def extract_dob_tokens(dob_raw: str) -> list[str]:
    """Extract day, month, 2-digit year, 4-digit year, and compact digits from DOB."""
    digits = re.findall(r"\d+", dob_raw)
    parts = re.findall(r"\d+", dob_raw)
    tokens: list[str] = []

    if digits:
        joined = "".join(digits)
        tokens.append(joined)
        if len(joined) >= 6:
            tokens.append(joined[-2:])
            tokens.append(joined[-4:])

    for p in parts:
        tokens.append(p)
        if len(p) == 4:
            tokens.append(p[2:])

    seen: set[str] = set()
    unique: list[str] = []
    for t in tokens:
        if t and t not in seen:
            seen.add(t)
            unique.append(t)
    return unique


def extract_vehicle_tokens(vehicle_raw: str) -> list[str]:
    """Extract alphanumeric chunks, words, and trailing numbers from vehicle details."""
    tokens: list[str] = []
    cleaned = re.sub(r"[^A-Za-z0-9\s-]", " ", vehicle_raw)
    compact = re.sub(r"[^A-Za-z0-9]", "", vehicle_raw)
    if compact:
        tokens.append(compact)

    for chunk in re.split(r"[\s-]+", cleaned):
        c = chunk.strip()
        if c:
            tokens.append(c)
            num_only = re.findall(r"\d+", c)
            tokens.extend(num_only)

    seen: set[str] = set()
    unique: list[str] = []
    for t in tokens:
        if t and t not in seen:
            seen.add(t)
            unique.append(t)
    return unique


def case_variants(word: str) -> list[str]:
    """Generate unique casing variants for non-numeric words."""
    if not any(ch.isalpha() for ch in word):
        return [word]
    raw_variants = [word, word.lower(), word.capitalize(), word.upper()]
    seen: set[str] = set()
    out: list[str] = []
    for v in raw_variants:
        if v and v not in seen:
            seen.add(v)
            out.append(v)
    return out


def collect_profile_inputs() -> tuple[list[str], list[str], Path]:
    print("=== Personal Profile Wordlist Input (press Enter to skip any field) ===\n")

    fields = {
        "name": input("First Name: ").strip(),
        "surname": input("Surname / Last Name: ").strip(),
        "dob": input("Date of Birth (e.g. 15/08/1998 or 1998-08-15): ").strip(),
        "nickname": input("Nickname: ").strip(),
        "family": input("Family member names (comma-separated): ").strip(),
        "pet": input("Pet name: ").strip(),
        "vehicle": input("Vehicle details (e.g. GJ01AB1234 or Honda): ").strip(),
        "places": input("Places / cities / hometowns (comma-separated): ").strip(),
        "color": input("Favorite color(s) (comma-separated): ").strip(),
        "food": input("Favorite food(s) (comma-separated): ").strip(),
        "extra": input("Any other words/details (comma-separated): ").strip(),
    }

    words: list[str] = []
    tokens: list[str] = []

    for key in ("name", "surname", "nickname", "pet"):
        if fields[key]:
            words.append(fields[key])

    for key in ("family", "places", "color", "food", "extra"):
        words.extend(parse_comma_list(fields[key]))

    if fields["dob"]:
        tokens.extend(extract_dob_tokens(fields["dob"]))

    if fields["vehicle"]:
        v_tokens = extract_vehicle_tokens(fields["vehicle"])
        for vt in v_tokens:
            if any(ch.isalpha() for ch in vt):
                words.append(vt)
            else:
                tokens.append(vt)

    # Deduplicate word pool and expand casing
    expanded_words: list[str] = []
    seen_words: set[str] = set()
    for w in words:
        for variant in case_variants(w):
            if variant not in seen_words:
                seen_words.add(variant)
                expanded_words.append(variant)

    # Deduplicate numeric/date/code tokens
    unique_tokens: list[str] = []
    seen_tokens: set[str] = set()
    for t in tokens + COMMON_NUMBERS:
        if t not in seen_tokens:
            seen_tokens.add(t)
            unique_tokens.append(t)

    if not expanded_words:
        expanded_words = ["User", "user", "Admin", "admin"]

    out_raw = input("\nOutput file name [default: profile_1cr.txt]: ").strip()
    output_path = Path(out_raw) if out_raw else Path("profile_1cr.txt")

    return expanded_words, unique_tokens, output_path


def generate_profile_wordlist(words: list[str], tokens: list[str], output_path: Path) -> int:
    count = 0
    seen: set[str] = set()

    def write_candidate(candidate: str) -> bool:
        nonlocal count
        if count >= MAX_PASSWORDS:
            return False
        if not candidate or candidate in seen:
            return True
        seen.add(candidate)
        out.write(candidate + "\n")
        count += 1
        return count < MAX_PASSWORDS

    with output_path.open("w", encoding="utf-8") as out:
        # 1. Single words with dates, vehicle digits, and common suffixes
        for w in words:
            for tok in tokens:
                if not write_candidate(f"{w}{tok}"):
                    return count

        # 2. Pairs of profile words with separators and tokens
        for a, b in itertools.permutations(words, 2):
            for sep in SEPARATORS:
                pair = f"{a}{sep}{b}"
                if not write_candidate(pair):
                    return count
                for tok in tokens[:15]:
                    if not write_candidate(f"{pair}{tok}"):
                        return count

        # 3. Triples of profile words for larger combination space
        for a, b, c in itertools.permutations(words, 3):
            for sep in ("", "_", "-"):
                triple = f"{a}{sep}{b}{sep}{c}"
                if not write_candidate(triple):
                    return count
                for tok in ("", "123", "2026", "!"):
                    if not write_candidate(f"{triple}{tok}"):
                        return count

        # 4. Sequential numbered fill up to 1 crore if needed
        idx = 1
        while count < MAX_PASSWORDS:
            base = words[idx % len(words)]
            if not write_candidate(f"{base}{idx}"):
                return count
            idx += 1

    return count


def main():
    words, tokens, output_path = collect_profile_inputs()
    total = generate_profile_wordlist(words, tokens, output_path)
    print(f"\nDone. Wrote {total:,} entries to '{output_path}'.")


if __name__ == "__main__":
    main()
