"""Check the repository: schemas, samples, documentation links and wording.

Usage: python tools/validate.py

Checks:
  1. The three JSON Schemas are valid JSON Schema draft 2020-12 documents.
  2. Every sample pair in samples/<class>/ (request.json and response.json, and
     request-<variant>.json and response-<variant>.json) validates against its
     schema, the response answers the request (same requestId, the requested
     output mode), and samples carry no `extensions`. The pair
     request-refused.json / response-refused.json is a request that is refused:
     its answer validates against the operation-error schema.
  3. Every relative link in a Markdown file points to an existing file, and every
     #anchor to an existing heading.
  4. Text files contain no personal paths, no e-mail addresses and no word from
     a list of names that must not appear in this repository. The list is stored
     as hashes so that this file does not repeat the names.
  5. The documentation contains no wording about earlier versions.

Exit status 0 when every check passes, 1 otherwise.
"""

import hashlib
import json
import pathlib
import re
import sys

from jsonschema import Draft202012Validator

ROOT = pathlib.Path(__file__).resolve().parent.parent
REQUEST_SCHEMA = ROOT / "schema" / "lashing-request-1.1.schema.json"
RESPONSE_SCHEMA = ROOT / "schema" / "lashing-response-1.1.schema.json"
OPERATION_ERROR_SCHEMA = ROOT / "schema" / "lashing-operation-error-1.1.schema.json"
TEXT_SUFFIXES = {".md", ".json", ".py", ".yml", ".yaml", ".txt", ""}
SKIP_DIRS = {".git", "__pycache__", ".venv", "venv"}

# Words that must not appear: first 16 hex digits of sha256 of the word.
# Matched against whole words, their camelCase parts, two adjacent words joined
# without a space, and two adjacent words joined by one space.
BANNED_ANY_CASE = {
    "e561b780a7cff38e", "7b629f8a15cbce05", "e628104279f30a51", "ee3ab575d3427b36",
    "8036ab4f5c4e08d4", "b9ae46969550ed65", "939d59d1285efa52", "24c1a34937396f36",
    "99842b101482c960", "c3948937181e488d", "a36b3b2bcb924ab6", "d7ab6f7beba12dbb",
    "a1a14ff4aab4f1d3", "4b63a9017b09f194", "b5d61dc89a35d2c9", "9202af6ce925b26a",
    "0343b13708cd52d3", "75dba5e303e8845c", "ad1691ada33bfe01", "6d205c46efd2cbcb",
    "ffaa2b31993a54b7", "af41e17b538a7e23", "567781541aa1d043", "7821509420d5ef3b",
    "81c967731c83ea1c", "4eed41d911d75723", "ef0d62200b5b8b09", "fc4c366ce2b28b54",
    "a34966253ddd9a4b", "a1d01545e97c960a", "11108fa8a883da89", "29b149a367603eb4",
    "18efa4482f411c70",
}
# The same, for words banned only as an exact upper-case word.
BANNED_EXACT = {
    "b84b1b88dab63ec7", "32da6721804f1dd3", "183499aaeec2b9ca", "de793ba19330c40e",
    "fa34f97bf4bcb580",
}

PERSONAL_PATH = re.compile(r"[A-Za-z]:[\\/]+users[\\/]|/(?:home)/[a-z]", re.IGNORECASE)
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
INTERNAL_REFERENCE = re.compile(r"(?i)\bdecision\s+0?\d{2,4}\b|(?<![\w/])#\d{2,}\b")
HISTORY_WORDING = re.compile(
    r"(?i)\b(deprecated|deprecation|legacy|formerly|alias|aliases|kept for compatibility"
    r"|backward compatib\w*|new in|changed in|since version|since \d|migration|migrate)\b")


def digest(word):
    return hashlib.sha256(word.encode("utf-8")).hexdigest()[:16]


def camel_parts(token):
    return re.findall(r"[A-Z]+(?![a-z])|[A-Z]?[a-z]+|\d+", token)


def banned_words(text):
    found = set()
    tokens = re.findall(r"[A-Za-z0-9]+", text)
    lower = [t.lower() for t in tokens]
    for i, token in enumerate(tokens):
        candidates = {lower[i]} | {p.lower() for p in camel_parts(token)}
        if i + 1 < len(tokens):
            candidates.add(lower[i] + lower[i + 1])
            candidates.add(lower[i] + " " + lower[i + 1])
        if any(digest(c) in BANNED_ANY_CASE for c in candidates):
            found.add(token if i + 1 >= len(tokens) else token + " " + tokens[i + 1])
        exact = {token} | set(camel_parts(token))
        if any(digest(c) in BANNED_EXACT for c in exact if c.isupper() or c[:1].isupper()):
            found.add(token)
    return found


def text_files():
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or any(part in SKIP_DIRS for part in path.relative_to(ROOT).parts):
            continue
        if path.suffix.lower() in TEXT_SUFFIXES:
            yield path


def rel(path):
    return path.relative_to(ROOT).as_posix()


def check_schemas(errors):
    schemas = {}
    for path in (REQUEST_SCHEMA, RESPONSE_SCHEMA, OPERATION_ERROR_SCHEMA):
        try:
            schema = json.loads(path.read_text(encoding="utf-8"))
            Draft202012Validator.check_schema(schema)
            schemas[path] = Draft202012Validator(schema)
        except Exception as e:  # any failure is a finding
            errors.append(f"{rel(path)}: not a valid schema: {e}")
    return schemas


def check_samples(schemas, errors):
    if len(schemas) != 3:
        errors.append(f"schema/: expected 3 schemas, found {len(schemas)}")
        return 0
    request_v, response_v = schemas[REQUEST_SCHEMA], schemas[RESPONSE_SCHEMA]
    operation_error_v = schemas[OPERATION_ERROR_SCHEMA]
    count = 0
    for folder in sorted(p for p in (ROOT / "samples").iterdir() if p.is_dir()):
        if not (folder / "request.json").exists():
            errors.append(f"{rel(folder)}: request.json is missing")
        if not (folder / "README.md").exists():
            errors.append(f"{rel(folder)}: README.md is missing")
        # request.json / response.json, and request-<variant>.json / response-<variant>.json
        for request_path in sorted(folder.glob("request*.json")):
            response_path = folder / ("response" + request_path.name[len("request"):])
            if not response_path.exists():
                errors.append(f"{rel(request_path)}: {response_path.name} is missing")
                continue
            refused = request_path.name == "request-refused.json"
            pair = []
            for path, validator in ((request_path, request_v),
                                    (response_path, operation_error_v if refused else response_v)):
                document = json.loads(path.read_text(encoding="utf-8"))
                pair.append(document)
                count += 1
                for e in sorted(validator.iter_errors(document), key=lambda e: list(e.absolute_path)):
                    where = "/".join(str(p) for p in e.absolute_path)
                    errors.append(f"{rel(path)}: /{where}: {e.message[:200]}")
                if "extensions" in document:
                    errors.append(f"{rel(path)}: samples carry no extensions")
            if refused:
                continue
            if pair[0].get("requestId") != pair[1].get("requestId"):
                errors.append(f"{rel(response_path)}: requestId differs from {request_path.name}")
            requested = (pair[0].get("outputOptions") or {}).get("mode")
            if requested and pair[1].get("outputMode") != requested:
                errors.append(f"{rel(response_path)}: outputMode differs from the mode {request_path.name} asks for")
        for response_path in sorted(folder.glob("response*.json")):
            if not (folder / ("request" + response_path.name[len("response"):])).exists():
                errors.append(f"{rel(response_path)}: has no request")
    return count


def slug(heading):
    heading = heading.strip().lower()
    heading = re.sub(r"[^\w\- ]", "", heading)
    return heading.replace(" ", "-")


def anchors_of(path, cache):
    if path not in cache:
        text = re.sub(r"```.*?```", "", path.read_text(encoding="utf-8"), flags=re.S)
        seen, result = {}, set()
        for heading in re.findall(r"^#{1,6} +(.+?) *#*$", text, flags=re.M):
            base = slug(heading)
            n = seen.get(base, 0)
            seen[base] = n + 1
            result.add(base if n == 0 else f"{base}-{n}")
        cache[path] = result
    return cache[path]


def check_links(errors):
    cache, count = {}, 0
    for path in text_files():
        if path.suffix.lower() != ".md":
            continue
        text = re.sub(r"```.*?```", "", path.read_text(encoding="utf-8"), flags=re.S)
        text = re.sub(r"`[^`\n]*`", "", text)
        for target in re.findall(r"\]\(([^)\s]+)\)", text):
            if re.match(r"[a-z][a-z0-9+.-]*:", target, flags=re.I):
                continue
            count += 1
            file_part, _, anchor = target.partition("#")
            resolved = (path.parent / file_part).resolve() if file_part else path
            if not resolved.exists():
                errors.append(f"{rel(path)}: link to a missing file: {target}")
            elif anchor and resolved.suffix.lower() == ".md" and anchor not in anchors_of(resolved, cache):
                errors.append(f"{rel(path)}: link to a missing heading: {target}")
    return count


def check_text(errors):
    count = 0
    for path in text_files():
        text = path.read_text(encoding="utf-8")
        count += 1
        name = rel(path)
        for word in sorted(banned_words(text) | banned_words(name)):
            errors.append(f"{name}: a name that must not appear in this repository: {word!r}")
        for pattern, what in ((PERSONAL_PATH, "a personal path"), (EMAIL, "an e-mail address"),
                              (INTERNAL_REFERENCE, "an internal reference")):
            for m in pattern.finditer(text):
                errors.append(f"{name}: {what}: {m.group(0)!r}")
        if path.suffix.lower() == ".md":
            prose = re.sub(r"```.*?```", "", text, flags=re.S)
            for m in HISTORY_WORDING.finditer(prose):
                errors.append(f"{name}: wording about earlier versions: {m.group(0)!r}")
    return count


def main():
    errors = []
    schemas = check_schemas(errors)
    samples = check_samples(schemas, errors)
    links = check_links(errors)
    files = check_text(errors)
    for e in errors:
        print("ERROR", e)
    print(f"schemas {len(schemas)}, sample files {samples}, links {links}, text files {files}: "
          f"{len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
