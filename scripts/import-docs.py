import argparse
import json
import re
from pathlib import Path
import subprocess


DOCUMENTS = (
    ("docs/user-guide/README.md", "user-guide.md", "Runyte user guide",
     "Complete Runyte reference: modal editing, selections, search, Git, integrated terminals, persistent sessions, keybindings, and configuration."),
)


def import_docs(repository, destination, assets):
    def git(*arguments):
        return subprocess.check_output(
            ["git", "-C", str(repository), *arguments], text=True
        ).strip()

    revision = git("rev-parse", "HEAD")
    documents = []
    for source, filename, title, description in DOCUMENTS:
        # Allow the website change to deploy before the editor source split.
        if not (repository / source).exists():
            source = "docs/user-guide.md"
        content = (repository / source).read_text(encoding="utf-8")
        # An indented entry of the contents belongs to the chapter above it.
        entries = re.findall(r"^(  )?- \[.*?\]\(([^)]+)\)$", content, re.MULTILINE) if source != "docs/user-guide.md" else []
        chapters = [chapter for _, chapter in entries]
        nested = {chapter for indent, chapter in entries if indent}
        parents = {}
        parent_title = None
        source_paths = {}
        moved = []
        bodies = []
        for chapter in chapters:
            chapter_path = "docs/user-guide/" + chapter
            chapter_body, _, footer = (repository / chapter_path).read_text(encoding="utf-8").partition("<!-- navigation -->")
            chapter_body = chapter_body.rstrip()
            chapter_title = chapter_body.splitlines()[0][3:]
            # A chapter lists the sections it no longer has after its navigation:
            # `- <a id="old"></a>[Title](chapter.md#new)`. They had pages here,
            # so their addresses lead to where each section is now. Indented
            # entries were headings inside a page and never had an address.
            for anchors, target in re.findall(r'^- ((?:<a id="[^"]+"></a>)+)\[.*\]\([^)#]*#([^)]+)\)$', footer, re.MULTILINE):
                moved += [{"chapter": chapter_title, "id": anchor, "target": target}
                          for anchor in re.findall(r'id="([^"]+)"', anchors)]
            source_paths[chapter_title] = chapter_path
            if chapter in nested:
                parents[chapter_title] = parent_title
            else:
                parent_title = chapter_title
            # `<!-- file: PATH -->` shows a whole file of the editor repository,
            # so the guide never carries a second copy of it.
            chapter_body = re.sub(
                r"^<!-- file: (\S+) -->$",
                lambda match: "```yaml\n" + (repository / match[1]).read_text(encoding="utf-8").rstrip() + "\n```",
                chapter_body, flags=re.MULTILINE,
            )
            # Chapter links become guide anchors, preserving the existing routes.
            for target in chapters:
                chapter_body = chapter_body.replace("](" + target + "#", "](#")
            bodies.append(chapter_body)
        heading, separator, body = content.partition("\n")
        if chapters:
            introduction = body.split("## Maintaining the guide")[0].replace("## Contents", "**Contents**").strip()
            body = introduction + "\n\n" + "\n\n".join(bodies)
        if not heading.startswith("# ") or not separator:
            raise ValueError(f"Expected a title in {source}")
        metadata = {
            "title": title,
            "description": description,
            "sourcePath": source,
            "sourceRef": revision,
            "lastmod": git("log", "-1", "--format=%cI", "--", "docs/user-guide", "docs/user-guide.md"),
            "sourcePaths": source_paths,
            "parents": parents,
            "moved": moved,
        }
        if filename == "user-guide.md":
            # Hugo splits this single source into pages on every rebuild.
            assets.mkdir(parents=True, exist_ok=True)
            (assets / "user-guide.json").write_text(
                json.dumps({**metadata, "body": body.lstrip("\n")}, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
        else:
            documents.append((filename, json.dumps(metadata, indent=2) + "\n\n" + body.lstrip("\n")))
    destination.mkdir(parents=True, exist_ok=True)
    for filename, content in documents:
        (destination / filename).write_text(content, encoding="utf-8")
    # Remove obsolete generated pages, never hand-written files.
    for filename in ("user-guide.md", "faq.md"):
        old_page = destination / filename
        if old_page.exists() and f'"sourcePath": "docs/{filename}"' in old_page.read_text(encoding="utf-8"):
            old_page.unlink()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("repository", type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    import_docs(args.repository.resolve(), root / "content/docs", root / "assets/imported")
