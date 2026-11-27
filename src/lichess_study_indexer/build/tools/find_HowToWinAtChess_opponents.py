TARGET = "HowToWinAtChess"
pgn_file = "jomega-all-studies.pgn"   # your actual PGN file

def extract_name(line):
    # Extracts the quoted name from a PGN tag line
    # Example: [White "HowToWinAtChess"]
    try:
        first = line.index('"')
        last = line.rindex('"')
        return line[first+1:last].strip()
    except ValueError:
        return ""

def main():
    opponents = set()

    current_white = None
    current_black = None

    with open(pgn_file, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()

            # New game starts with [Event ...]
            if line.startswith("[Event "):
                # finalize previous game
                if current_white and current_black:
                    if current_white == TARGET:
                        opponents.add(current_black)
                    elif current_black == TARGET:
                        opponents.add(current_white)

                # reset for next game
                current_white = None
                current_black = None

            # Header lines
            if line.startswith("[White "):
                current_white = extract_name(line)
            elif line.startswith("[Black "):
                current_black = extract_name(line)

            # Blank line = end of header section
            if line == "":
                if current_white and current_black:
                    if current_white == TARGET:
                        opponents.add(current_black)
                    elif current_black == TARGET:
                        opponents.add(current_white)

                current_white = None
                current_black = None

    # Final flush in case last game doesn't end with blank line
    if current_white and current_black:
        if current_white == TARGET:
            opponents.add(current_black)
        elif current_black == TARGET:
            opponents.add(current_white)

    # Output sorted list
    for opp in sorted(opponents):
        print(opp)

if __name__ == "__main__":
    main()
