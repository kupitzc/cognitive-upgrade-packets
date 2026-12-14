"""Create, check and render a Cognitive Upgrade Packet using Python's standard library."""

import argparse
import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VERSION = "cognitive-upgrade/1"
ASSESSMENT = ("episode", "their_move", "my_move", "comparison", "edge_hypothesis",
              "their_edge", "rival_and_check")
PATH = ("id", "choice", "explanation", "try", "look_for", "if_helpful",
        "if_unhelpful", "next_if_unhelpful")
TRANSFER = ("case", "usual_move", "success", "miss")
BOOK_TEXT = ("title", "scene", "offer", "question", "rewrite_prompt")


def blank_packet():
    paths = []
    for name in ("first", "second"):
        branch = dict.fromkeys(PATH, "")
        branch.update(id=name, next_if_unhelpful="rewrite")
        paths.append(branch)
    return {"version": VERSION, "assessment": dict.fromkeys(ASSESSMENT, ""),
            "book": {**dict.fromkeys(BOOK_TEXT, ""), "paths": paths,
                     "transfer": dict.fromkeys(TRANSFER, "")}}


def new_case(folder):
    folder = folder.resolve()
    if folder == ROOT or ROOT in folder.parents or any(
        (parent / ".git").exists() for parent in (folder, *folder.parents)
    ):
        raise ValueError("Choose a local case folder outside version control.")
    files = {name: (ROOT / "templates" / name).read_bytes()
             for name in ("intake.md", "follow-up.md")}
    files["packet.personal.json"] = (json.dumps(blank_packet(), indent=2) + "\n").encode()
    folder.mkdir(parents=True, exist_ok=False)
    created = []
    try:
        for name, content in files.items():
            target = folder / name
            with target.open("xb") as handle:
                created.append(target)
                handle.write(content)
    except OSError:
        for target in created:
            target.unlink(missing_ok=True)
        if not any(folder.iterdir()):
            folder.rmdir()
        raise


def unique_keys(pairs):
    values = {}
    for name, value in pairs:
        if name in values:
            raise ValueError(f"Duplicate JSON key: {name}")
        values[name] = value
    return values


def fields(obj, keys, location):
    if not isinstance(obj, dict):
        raise TypeError(f"{location} must be an object")
    missing = set(keys) - obj.keys()
    extra = obj.keys() - set(keys)
    if missing or extra:
        raise ValueError(f"{location}: missing {sorted(missing)}, unexpected {sorted(extra)}")


def text_fields(obj, keys, location):
    for key in keys:
        if not isinstance(obj[key], str) or not obj[key].strip():
            raise ValueError(f"{location}.{key} needs text")


def load(path):
    data = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_keys)
    fields(data, ("version", "assessment", "book"), "packet")
    if data["version"] != VERSION:
        raise ValueError(f"Expected version {VERSION}")
    fields(data["assessment"], ASSESSMENT, "assessment")
    text_fields(data["assessment"], ASSESSMENT, "assessment")
    book = data["book"]
    fields(book, (*BOOK_TEXT, "paths", "transfer"), "book")
    text_fields(book, BOOK_TEXT, "book")
    fields(book["transfer"], TRANSFER, "book.transfer")
    text_fields(book["transfer"], TRANSFER, "book.transfer")
    paths = book["paths"]
    if not isinstance(paths, list) or not 2 <= len(paths) <= 4:
        raise ValueError("book.paths needs two to four branches")
    ids, choices = set(), set()
    for index, branch in enumerate(paths):
        location = f"book.paths[{index}]"
        fields(branch, PATH, location)
        text_fields(branch, PATH, location)
        key = branch["id"]
        if not re.fullmatch(r"[a-z][a-z0-9-]{0,39}", key) or key == "rewrite" or key in ids:
            raise ValueError(f"{location}.id is invalid, reserved or repeated: {key}")
        ids.add(key)
        label = " ".join(branch["choice"].casefold().split())
        if label in choices:
            raise ValueError(f"{location}.choice repeats an earlier choice")
        choices.add(label)
    for branch in paths:
        dest = branch["next_if_unhelpful"]
        if dest == branch["id"] or dest not in ids | {"rewrite"}:
            raise ValueError(f"Invalid destination {dest} from {branch['id']}")
    return data


def link(anchor, label):
    return f'<a href="#{escape(anchor, quote=True)}">{escape(label)}</a>'


def note(heading, content):
    return f"<h2>{escape(heading)}</h2><p>{escape(content)}</p>"


def render(book):
    paths = book["paths"]
    branches = {p["id"]: p["choice"] for p in paths}
    choices = "".join(f"<li>{link('path-' + key, label)}</li>" for key, label in branches.items())
    correction = link("rewrite", "My reason is different")
    stop = link("end", "Leave it here")
    home = link("start", "Back to the choices")
    fresh = link("transfer", "Try a fresh case")
    navigation = f'<nav>{home} · {correction} · {stop}</nav>'
    pages = [f'<section id="start" class="opening"><p class="scene">{escape(book["scene"])}</p>'
             + note("What helped me", book["offer"])
             + f'<h2>{escape(book["question"])}</h2><ul class="choices">{choices}</ul>'
               f'<nav>{correction} · {stop}</nav></section>']
    for branch in paths:
        dest = branch["next_if_unhelpful"]
        onward = correction if dest == "rewrite" else link("path-" + dest, branches[dest])
        pages.append(
            f'<section id="path-{branch["id"]}" class="page"><h1>{escape(branch["choice"])}</h1>'
            f'<p>{escape(branch["explanation"])}</p>'
            + note("Try it", branch["try"]) + note("What to look for", branch["look_for"])
            + note("If that helped", branch["if_helpful"]) + f'<p>{fresh}</p>'
            + note("If it missed", branch["if_unhelpful"]) + f'<p>{onward}</p>{navigation}</section>')
    transfer = book["transfer"]
    pages.append('<section id="transfer" class="page"><h1>Try a fresh case</h1>'
                 f'<p>{escape(transfer["case"])}</p>' + note("Your usual approach", transfer["usual_move"])
                 + note("What would count as a gain", transfer["success"])
                 + note("What would change the verdict", transfer["miss"]) + navigation + '</section>')
    pages.append('<section id="rewrite" class="page"><h1>My reason is different</h1>'
                 f'<p>{escape(book["rewrite_prompt"])}</p><nav>{home} · {stop}</nav></section>')
    pages.append(f'<section id="end" class="page"><h1>Leave it here</h1>'
                 f'<p>You can come back to any branch later.</p><nav>{home}</nav></section>')
    template = (ROOT / "templates" / "book.html").read_text(encoding="utf-8")
    # Substitute into the template in one pass so reader text is always literal.
    values = {"TITLE": escape(book["title"]), "PAGES": "\n".join(pages)}
    return re.sub(r"\{\{(TITLE|PAGES)\}\}", lambda match: values[match[1]], template)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("new").add_argument("folder", type=Path)
    commands.add_parser("check").add_argument("packet", type=Path)
    output = commands.add_parser("render")
    output.add_argument("packet", type=Path)
    output.add_argument("html", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "new":
            new_case(args.folder)
            print(f"Created local case in {args.folder}")
            return
        data = load(args.packet)
        if args.command == "check":
            print(f"Valid {VERSION} packet with {len(data['book']['paths'])} paths")
            return
        if args.html.suffix.lower() != ".html":
            raise ValueError("Choose an .html output filename.")
        page = render(data["book"])
        with args.html.open("x", encoding="utf-8", newline="\n") as handle:
            handle.write(page)
        print(f"Reader book written to {args.html}")
    except (ValueError, TypeError, OSError) as error:
        parser.exit(2, f"{error}\n")


if __name__ == "__main__":
    main()
