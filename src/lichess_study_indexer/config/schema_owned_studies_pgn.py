# ---------------------------------------------------------------------------
# Schema for owned_studies.pgn (structural description only)
#
# The file consists of a sequence of PGN "blocks". Each block corresponds to
# one study chapter. The parser determines block boundaries strictly by the
# rules below.
#
# BLOCK STRUCTURE
# ----------------
# A block has three parts:
#
#   1. Tag section
#   2. Movetext + comments section
#   3. A terminating result token
#
#
# 1. TAG SECTION
# --------------
# A block begins at the first line that looks like a PGN tag:
#
#       [Key "Value"]
#
# The tag section consists of one or more consecutive tag lines, each of which:
#   - starts with '['
#   - ends with ']'
#
# After the final tag line, there may be a single blank line, which is skipped.
#
#
# 2. MOVETEXT + COMMENTS SECTION
# ------------------------------
# After the tag section, the block contains arbitrary PGN movetext, comments,
# and variations. The parser processes this section character-by-character.
#
# Comments:
#   - Begin with '{' and end with '}'
#   - May span multiple lines
#   - Text inside comments is collected verbatim
#
# Variations:
#   - Begin with '(' and end with ')'
#   - May nest
#   - Characters inside variations are ignored for mainline extraction
#
# Movetext:
#   - Any non-comment, non-variation text
#   - May include SAN moves, whitespace, and malformed PGN
#
# The movetext section continues until a terminating condition occurs.
#
#
# 3. BLOCK TERMINATION
# --------------------
# A block ends when the parser encounters a result token *outside* a comment:
#
#       1-0
#       0-1
#       1/2-1/2
#       *
#
# The result token must appear as the entire stripped line.
#
# Secondary termination:
#   If a new tag line ('[... ]') appears before any result token, the current
#   block ends immediately and the new tag line begins the next block.
#
#
# ORDERING
# --------
# Blocks appear in chapter-number order within each study, and studies appear
# in the order provided by Lichess. The PGN file contains no explicit markers
# for study boundaries or chapter numbers; ordering is inferred solely from
# the file structure.
#
# ---------------------------------------------------------------------------
