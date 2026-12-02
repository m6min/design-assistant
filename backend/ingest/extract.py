"""Step 4: extract principles from each section with the LLM."""

EXTRACT_PROMPT = """Extract the design principles in this text according to the schema.
Do not invent anything that is not in the text."""


def extract_principles(section_text: str):
    # TODO(phase-1): call LLM with EXTRACT_PROMPT, validate with ExtractionResult.
    raise NotImplementedError


if __name__ == "__main__":
    print("extract: not implemented yet")
