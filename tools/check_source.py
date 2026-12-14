"""Source checks that guard against defects found in this repository.

Each check names the defect it prevents. Run: python tools/check_source.py
Exit code 0 = pass, 1 = fail.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
MODEL = ROOT / "src/model/uk_cross_government_metadata_exchange_model.yaml"
TEXT_FILES = [ROOT / "README.md", ROOT / "mkdocs.yml", MODEL,
              *(ROOT / "src/docs").rglob("*.md"),
              *(ROOT / "src/docs").rglob("*.html"),
              *(ROOT / "src/docs").rglob("*.jinja2")]

# Check 1 - issue #100: a flow scalar continued at column 0 is not valid YAML 1.2.
# Every line of the model that is not a top-level key, comment, blank or document
# marker must be indented.
TOP_LEVEL = re.compile(r"^([A-Za-z_][\w-]*:|#|---|\.\.\.|$)")

# Check 2 - repository moved from co-cddo to gds-dtx: the old GitHub Pages host
# returns 404, so no source file may link to it (canonical URLs, feedback links,
# see_also). The schema id and w3id prefix are deliberately excluded: they are
# identifiers, decided under issue #13.
OLD_HOST = "co-cddo.github.io/ukgov-metadata-exchange-model"


def check(model_text: str, texts: dict) -> list:
    errors = []
    for n, line in enumerate(model_text.splitlines(), 1):
        if not TOP_LEVEL.match(line) and not line.startswith((" ", "\t")):
            errors.append(f"#100 {MODEL.name}:{n}: unindented continuation line")
    for path, text in texts.items():
        for n, line in enumerate(text.splitlines(), 1):
            if OLD_HOST in line:
                errors.append(f"co-cddo link {path}:{n}: points at retired host {OLD_HOST}")
    return errors


def self_test() -> None:
    """Negative tests: each check must fail on the defect it guards against."""
    bad_yaml = 'slots:\n  a:\n    description: "one\nNote two"\n'
    assert check(bad_yaml, {}), "check 1 did not catch an unindented continuation"
    assert check("id: x\n", {"f": f"see https://{OLD_HOST}/"}), "check 2 did not catch old host"
    assert not check("id: x\nslots:\n  a: b\n", {"f": "https://gds-dtx.github.io/"}), "false positive"


if __name__ == "__main__":
    self_test()
    texts = {str(p.relative_to(ROOT)): p.read_text(encoding="utf-8") for p in TEXT_FILES if p.is_file()}
    errs = check(MODEL.read_text(encoding="utf-8"), texts)
    print("\n".join(errs) or "All source checks passed")
    sys.exit(1 if errs else 0)
