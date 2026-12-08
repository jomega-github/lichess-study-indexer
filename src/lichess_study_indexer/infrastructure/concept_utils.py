import re

def normalize_text(s: str) -> str:
    s = s.lower()
    s = s.replace("\u00a0", " ")   # non-breaking space
    s = s.replace("\u200b", "")    # zero-width space
    s = s.replace("\u200c", "")    # zero-width non-joiner
    s = s.replace("\u200d", "")    # zero-width joiner
    s = s.replace("vs.", "vs")
    s = s.replace("versus", "vs")
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def generate_alias_variants(alias: str) -> set[str]:
    variants: set[str] = set()
    base = normalize_text(alias)
    variants.add(base)

    if "vs" in base:
        variants.add(base.replace("vs", "vs."))
        variants.add(base.replace("vs", "versus"))

    if "versus" in base:
        variants.add(base.replace("versus", "vs"))
        variants.add(base.replace("versus", "vs."))

    variants.add(base.replace(".", ""))
    variants.add(base.replace(",", ""))
    variants.add(base.replace(":", ""))

    variants = {normalize_text(v) for v in variants}
    return variants
