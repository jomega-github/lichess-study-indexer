#!/usr/bin/env python3

"""
Support EPD-based opening classification.

Reads:
    - opening_epd_map.json

This module provides functions for replaying SAN move
sequences and matching resulting positions against the
opening EPD map. It is used by the indexing pipeline to
determine opening names from game move sequences.
The algorithm used is equivalent to what the Lichess
opening explorer uses.

A standalone test driver is included for development and
verification of opening classification behavior.
"""

from typing import Optional
import chess

from lichess_study_indexer.infrastructure.repositories import (
    load_opening_epd_map,
)

# Constants for local dictionary key access.
LICHESS_NAME = "lichess_name"
SAN = "san"
FEN = "fen"


def assert_legal_sequence(
    mainline_san: str,
    initial_fen: Optional[str] = None,
) -> chess.Board:
    san_moves = mainline_san.split()
    board = chess.Board(initial_fen) if initial_fen else chess.Board()

    for ply, san in enumerate(san_moves, start=1):
        try:
            board.push_san(san)
        except ValueError as e:
            print(f"Illegal SAN '{san}' at ply {ply}: {e}")
            break
    return board


def classify_opening_epd(
    mainline_san: str,
    epd_map: dict[str, str],
    chapter_url: Optional[str] = None,
    initial_fen: Optional[str] = None,
) -> tuple:
    """
    Classify a game using EPD-based opening detection.

    mainline_san: SAN moves, space-separated
    epd_map: dict mapping EPD -> opening_name
    chapter_url: optional chapter URL for debugging

    Returns:
        (opening_name or None, ply_of_match)
    """

    san_moves = mainline_san.split()
#    print(f"initial_fen: {initial_fen}")
    board = chess.Board(initial_fen) if initial_fen else chess.Board()

    best_opening = None
    best_ply = 0

    for ply, san in enumerate(san_moves, start=1):
        try:
            # print(f"PLY {ply}: applying SAN '{san}'")
            # print(f"Position before move: {board.fen()}")
            board.push_san(san)
        except ValueError as e:
            if chapter_url:
                print(f"Illegal SAN '{san}' at ply {ply} in chapter "
                      f"{chapter_url}: {e}")
            else:
                print(f"Illegal SAN '{san}' at ply {ply}: {e}")
            break

        epd = board.epd()

        if epd in epd_map:
            best_opening = epd_map[epd]
            best_ply = ply

    return best_opening, best_ply


def main():
    epd_map = load_opening_epd_map()

    # Multiple test sequences
    tests = [
        # Standard opening, clean SAN
        {
            LICHESS_NAME: "C41 Philidor Defense",
            SAN: "e4 e5 Nf3 d6 d4 Bg4 dxe5 Bxf3 Qxf3 dxe5 Bc4 Nf6 Qb3 Qe7 "
                   "Nc3 c6 Bg5 b5 Nxb5 cxb5 Bxb5 Nbd7 O-O-O Rd8 Rxd7 Rxd7 "
                   "Rd1 Qe6 Bxd7+ Nxd7 Qb8+ Nxb8 Rd8",
            FEN: None
        },

        # Odds game
        {
            LICHESS_NAME: None,
            SAN: "e4 d5 e5 d4 f4 c5 Bc4 Nc6 Nf3 Bg4 Bxf7 Kxf7 Ng5 Ke8 Qxg4 "
                   "Nh6 Qh3 Qd7 Qb3 Na5 e6 Qc6 Qh3 Rd8 O-O g6 f5 Bg7 fxg6 Rd5 "
                   "Nf7 Nxf7 gxf7 Kf8 d3 h6 Bd2 b6 Qg3 Nb7 Rae1",
            FEN: "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/R1BQKBNR w KQkq - 0 1"
        },

        # A00 Barnes Opening: Gedult Gambit
        {
            LICHESS_NAME: "A00 Barnes Opening: Gedult Gambit",
            SAN: "f3 d5 e4 g6 d4 dxe4 c3",
            FEN: None
        },

        # A00 Amar Opening: Paris Gambit
        {
            LICHESS_NAME: "A00 Amar Opening: Paris Gambit",
            SAN: "Nh3 d5 g3 e5 f4",
            FEN: None
        },

        # C70 Ruy Lopez: Morphy Defense
        # standard line
        {
            LICHESS_NAME: "C70 Ruy Lopez: Morphy Defense",
            SAN: "e4 e5 Nf3 Nc6 Bb5 a6",
            FEN: None
        },

        # C70 Ruy Lopez: Morphy Defense
        # transposition
        {
            LICHESS_NAME: "C70 Ruy Lopez: Morphy Defense",
            SAN: "e4 e5 Bb5 Nc6 Nf3 a6",
            FEN: None
        },

        # D50 Queen's Gambit Declined: Modern Variation
        {
            LICHESS_NAME: "D50 Queen's Gambit Declined: Modern Variation",
            SAN: "d4 d5 c4 e6 Nc3 Nf6 Bg5",
            FEN: None
        },


        # A29 English Opening: King's English Variation,
        # Four Knights Variation, Fianchetto Line, Delayed .. Nc6
        # long name
        {
            LICHESS_NAME: "A29 English Opening: King's English Variation, "
                            "Four Knights Variation, Fianchetto Line, "
                            "Delayed .. Nc6",
            SAN: "c4 e5 Nc3 Nf6 g3 Bb4 Bg2 O-O Nf3 Re8 O-O e4 Nd4 Nc6",
            FEN: None
        },


        # C41 Philidor Defense
        {
            LICHESS_NAME: "C41 Philidor Defense",
            SAN: "e4 e5 Nf3 d6 d4 Bg4 dxe5 Bxf3 Qxf3 dxe5 Bc4 Nf6 Qb3 Qe7 "
                   "Nc3 c6 Bg5 b5 Nxb5 cxb5 Bxb5 Nbd7 O-O-O Rd8 Rxd7 Rxd7 Rd1 "
                   "Qe6 Bxd7+ Nxd7 Qb8+ Nxb8 Rd8",
            FEN: None
        },

        # D04 Queen's Pawn Game: Colle System
        # This prints as matched at ply 5. This is correct!
        # If you play these moves in a browser with the Opening explorer on,
        # then the display will change to say this opening after 3.e3 which is
        # ply 5. It will continue to display that while continuing to play the
        # sequence, but none of those EPDs match anything in the DB.
        {
            LICHESS_NAME: "D04 Queen's Pawn Game: Colle System",
            SAN: "d4 d5 Nf3 Nf6 e3 Nbd7 Bd3 e6 c3",
            FEN: None
        },

        # D02 Queen's Pawn Game: Symmetrical Variation
        # This is the same EPD as above, after all ply are played.
        # This prints as matched at ply 4. This is correct!
        # If you play these moves in a browser with the Opening explorer on,
        # then the display will change to say this opening after 2...d5 which
        # is ply 4. It will continue to display that while continuing to play
        # the sequence, but none of those EPDs match anything in the DB.
        #
        # The confusion comes from pressing 5.c3 in the above sequence
        # and seeing D04 Queen's Pawn Game: Colle System, while pressing
        # 5.Bd3 in the following sequence and seeing
        # D02 Queen's Pawn Game: Symmetrical Variation.
        #
        # Same position, but different opening names!
        # So in the following sequence you cannot get "Colle" to appear.
        # Yet you might think that at move 5.Bd3, you have the Colle.
        # It is only considered the Colle "by transposition", but since
        # that EPD is not in the DB, you cannot get the name that way.
        {
            LICHESS_NAME: "D02 Queen's Pawn Game: Symmetrical Variation",
            SAN: "d4 Nf6 Nf3 d5 c3 e6 e3 Nbd7 Bd3",
            FEN: None
        },


        # A Queen Knight odds game
        {
            LICHESS_NAME: None,
            SAN: "e4 d5 e5 d4 f4 c5 Bc4 Nc6 Nf3 Bg4 Bxf7 Kxf7 Ng5 Ke8 Qxg4 "
                   "Nh6 Qh3 Qd7 Qb3 Na5 e6 Qc6 Qh3 Rd8 O-O g6 f5 Bg7 fxg6 Rd5 "
                   "Nf7 Nxf7 gxf7 Kf8 d3 h6 Bd2 b6 Qg3 Nb7 Rae1",
            FEN: "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/R1BQKBNR w KQkq - 0 1"
        },

        # A Queen Knight odds game
        {
            LICHESS_NAME: None,
            SAN: "e4 d5 e5 d4 f4 c5 Bc4 Nc6 Nf3 Bg4 Bxf7 Kxf7 Ng5 Ke8 Qxg4 "
                   "Nh6 Qh3 Qd7 Qb3 Na5 e6 Qc6 Qh3 Rd8 O-O g6 f5 Bg7 fxg6 Rd5 "
                   "Nf7 Nxf7 gxf7 Kf8 d3 h6 Bd2 b6 Qg3 Nb7 Rae1 Nd8 Re4 Rd6 "
                   "Rg4 Nxe6 Rxg7 Nxg7 Bxh6 Rhxh6 Qxg7 Kxg7 f8=Q Kg6 Qf7 Kg5 "
                   "Qf5 Kh4 g3",
            FEN: "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/R1BQKBNR w KQkq - 0 1"
        },

        # A Queen Knight odds game
        # With +,=,#. These are san notations; not a glyph.
        {
            LICHESS_NAME: None,
            SAN: "e4 d5 e5 d4 f4 c5 Bc4 Nc6 Nf3 Bg4 Bxf7+ Kxf7 Ng5+ Ke8 "
                   "Qxg4 Nh6 Qh3 Qd7 Qb3 Na5 e6 Qc6 Qh3 Rd8 O-O g6 f5 Bg7 "
                   "fxg6 Rd5 Nf7 Nxf7 gxf7+ Kf8 d3 h6 Bd2 b6 Qg3 Nb7 Rae1 "
                   "Nd8 Re4 Rd6 Rg4 Nxe6 Rxg7 Nxg7 Bxh6 Rhxh6 Qxg7+ Kxg7 "
                   "f8=Q+ Kg6 Qf7+ Kg5 Qf5+ Kh4 g3#",
            FEN: "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/R1BQKBNR w KQkq - 0 1"
        },

        # Testing utf-8.
        # In the .json file we have
        # Queen's Pawn Game: Colle System, Gr\u00fcnfeld Formation
        {
            LICHESS_NAME: "D04 Queen's Pawn Game: Colle System, "
                            "Gr\u00fcnfeld Formation",
            SAN: "d4 d5 Nf3 Nf6 e3 g6 Bd3 Bg7",
            FEN: None
        },
    ]

    print("Running EPD-based opening classification on multiple tests:\n")

    number_passed = 0
    for idx, test in enumerate(tests, start=1):
        san_line = test[SAN]
        initial_fen = test[FEN]
        expected = test[LICHESS_NAME]
        assert_legal_sequence(san_line, initial_fen)

        opening, ply = classify_opening_epd(
            san_line,
            epd_map,
            chapter_url=None,
            initial_fen=initial_fen
        )
        print(f"Test {idx}:")
        print(f"  SAN: {san_line}")
        print(f"  FEN: {initial_fen}")
        print(f"  Expected (lichess_name): {expected}")
        print(f"  Classifier Opening: {opening}")
        print(f"  Matched at ply: {ply}\n")

        if expected != opening:
            print("  WARNING: mismatch between expected and "
                  "classifier result!")
        else:
            number_passed += 1

    failed = idx - number_passed
    print(f"Number of tests: {idx}")
    print(f"Number of passed tests: {number_passed}")
    print(f"Number of failed tests: {failed}")


if __name__ == "__main__":
    main()
