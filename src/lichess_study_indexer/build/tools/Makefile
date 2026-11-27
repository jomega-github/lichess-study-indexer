# Last Modified: 10/15/2026

# ------------------------------------------------------------
# Inputs
# ------------------------------------------------------------
INDENTATION              = indentation.json
DEAD_STUDIES             = dead_studies.json
JOMEGA_NDJSON            = jomega.ndjson
JOMEGA_PGN               = jomega-all-studies.pgn
CONCEPTS                 = concepts.json
COURSES                  = courses.json
ODDS_GAME_FENS           = odds_game_fens.json
LICHESS_OPENINGS_TSV     = lichess_openings.tsv
PLAYER_IDENTITY          = player_identity.json
NAME_DECISION_MADE       = name_decision_made_for_chapter.json

# ------------------------------------------------------------
# Outputs
# ------------------------------------------------------------
PUBLIC_STUDIES           = public_studies.ndjson
STUDY_INFO_BABY          = study_info_baby.json
PGN_BLOCKS               = pgn_blocks.json
STUDY_INFO               = study_info.json
STUDY_INFO_HITS          = study_info_with_concept_hits.json
STUDY_SUMMARY            = concept_index_output/study_summary.txt
GLOSSARY_MD              = concept_index_output/glossary.md
TOC_MD                   = concept_index_output/toc.md
CONCEPT_INDEX_MD         = concept_index_output/concept_index.md
CONCEPT_METRICS_MD       = concept_index_output/concept_metrics.md

STUDY_METRICS            = concept_index_output/study_metrics.md

LICHESS_OPENINGS_JSON    = lichess_openings.json
OPENING_EPD_MAP          = opening_epd_map.json
PLAYER_INDEX             = concept_index_output/player_index.md
OPENING_INDEX            = concept_index_output/opening_index.md

CONCEPT_INDEX_ALL         = concept_index_output/concept_index-All.md
CONCEPT_METRICS_ALL       = concept_index_output/concept_metrics-All.md
CONCEPT_INDEX_BEGINNER          = concept_index_output/concept_index-Beginner.md
CONCEPT_METRICS_BEGINNER        = concept_index_output/concept_metrics-Beginner.md
CONCEPT_INDEX_INTERMEDIATE      = concept_index_output/concept_index-Intermediate.md
CONCEPT_METRICS_INTERMEDIATE    = concept_index_output/concept_metrics-Intermediate.md
CONCEPT_INDEX_ADVANCED          = concept_index_output/concept_index-Advanced.md
CONCEPT_METRICS_ADVANCED        = concept_index_output/concept_metrics-Advanced.md
CONCEPT_INDEX_POINTCOUNTCHESS   = concept_index_output/concept_index-Point-Count-Chess.md
CONCEPT_METRICS_POINTCOUNTCHESS = concept_index_output/concept_metrics-Point-Count-Chess.md
CONCEPT_INDEX_CHESSMASTERVSCHESSAMATEUR   = concept_index_output/concept_index-Chess-Master-vs-Chess-Amateur.md
CONCEPT_METRICS_CHESSMASTERVSCHESSAMATEUR = concept_index_output/concept_metrics-Chess-Master-vs-Chess-Amateur.md
CONCEPT_INDEX_ROADTOCHESSMASTERY   = concept_index_output/concept_index-Road-to-Chess-Mastery.md
CONCEPT_METRICS_ROADTOCHESSMASTERY = concept_index_output/concept_metrics-Road-to-Chess-Mastery.md
CONCEPT_INDEX_CHESSSTRUCTURES   = concept_index_output/concept_index-Chess-Structures.md
CONCEPT_METRICS_CHESSSTRUCTURES = concept_index_output/concept_metrics-Chess-Structures.md
CONCEPT_INDEX_PAWNPOWER   = concept_index_output/concept_index-Pawn-Power-in-Chess.md
CONCEPT_METRICS_PAWNPOWER = concept_index_output/concept_metrics-Pawn-Power-in-Chess.md

.PHONY: all clean validate

# ------------------------------------------------------------
# Default target
# ------------------------------------------------------------
all: validate  $(GLOSSARY_MD) $(TOC_MD) $(PLAYER_INDEX) $(STUDY_METRICS) $(LICHESS_OPENINGS_JSON) $(OPENING_EPD_MAP) $(CONCEPT_INDEX_ALL) $(CONCEPT_METRICS_ALL) $(CONCEPT_INDEX_BEGINNER) $(CONCEPT_METRICS_BEGINNER) $(CONCEPT_INDEX_INTERMEDIATE) $(CONCEPT_METRICS_INTERMEDIATE) $(CONCEPT_INDEX_ADVANCED) $(CONCEPT_METRICS_ADVANCED) $(CONCEPT_INDEX_POINTCOUNTCHESS) $(CONCEPT_METRICS_POINTCOUNTCHESS) $(CONCEPT_INDEX_CHESSMASTERVSCHESSAMATEUR) $(CONCEPT_METRICS_CHESSMASTERVSCHESSAMATEUR) $(CONCEPT_INDEX_ROADTOCHESSMASTERY) $(CONCEPT_METRICS_ROADTOCHESSMASTERY) $(CONCEPT_INDEX_CHESSSTRUCTURES) $(CONCEPT_METRICS_CHESSSTRUCTURES) $(CONCEPT_INDEX_PAWNPOWER) $(CONCEPT_METRICS_PAWNPOWER)

# ------------------------------------------------------------
# Levy opponents in the slowrun
# ------------------------------------------------------------
check_howtowin_opponents: check_howtowin_opponents.py $(PLAYER_IDENTITY)
	python check_howtowin_opponents.py

player_identity.touch: update_howtowin_opponents.py
	python update_howtowin_opponents.py
	touch player_identity.touch

# ------------------------------------------------------------
# Validation targets
# ------------------------------------------------------------
validate: validate_indentation.touch validate_concepts.touch validate_courses.touch player_identity.touch

validate_indentation.touch: validate_indentation.py $(INDENTATION)
	python validate_indentation.py
	touch validate_indentation.touch

validate_concepts.touch: validate_concepts.py $(CONCEPTS)
	python validate_concepts.py
	touch validate_concepts.touch

validate_courses.touch: validate_courses.py $(COURSES)
	python validate_courses.py
	touch validate_courses.touch

validate_player_identity.touch: validate_player_identity.py player_identity.touch
	python validate_player_identity.py
	touch validate_player_identity.touch

# ------------------------------------------------------------
# Fetch public studies (creates file if missing)
# Because this is expensive to fetch, I'll only remove
# this file on "make clean-all".
# ------------------------------------------------------------
$(PUBLIC_STUDIES): fetch_public_studies.py
	python fetch_public_studies.py

# ------------------------------------------------------------
# Fetch [a-e].tsv files to create lichess_openings.tsv if they have changed.
# The way this works is that the "header" for the files are downloaded
# and only if the header has changed is the file downloaded.
#
# NOTE WELL:
# gnumake will remove these intermediate header files, which is
# exactly what we want, because if not removed then the tsv files will be
# downloaded without checking!
#
# Because these .tsv files might be expensive to fetch I will only remove
# them on "make clean-all".
# ------------------------------------------------------------

.SECONDARY: metadata/a.headers metadata/b.headers metadata/c.headers metadata/d.headers metadata/e.headers
metadata/%.headers: FORCE
	mkdir -p metadata
	@echo "Checking GitHub for any updated $*.tsv"
	curl -I https://raw.githubusercontent.com/lichess-org/chess-openings/master/$*.tsv \
	  | grep -i -E 'etag:' \
	  > metadata/$*.headers.new
	@if [ -f metadata/$*.headers ]; then \
	    if cmp -s metadata/$*.headers.new metadata/$*.headers; then \
	        echo "$*.tsv unchanged on GitHub."; \
	        rm metadata/$*.headers.new; \
	    else \
	        echo "$*.tsv changed on GitHub."; \
	        mv metadata/$*.headers.new metadata/$*.headers; \
	    fi; \
	else \
	  echo "Initializing $*.header ."; \
	  mv metadata/$*.headers.new metadata/$*.headers; \
	fi

# This is a special target to force the headers target to always be done.
FORCE:

downloads/%.tsv: metadata/%.headers
	mkdir -p downloads
	curl -O https://raw.githubusercontent.com/lichess-org/chess-openings/master/$*.tsv
	mv $*.tsv downloads/$*.tsv

$(LICHESS_OPENINGS_TSV): downloads/a.tsv downloads/b.tsv downloads/c.tsv downloads/d.tsv downloads/e.tsv
	tail -n +2 downloads/a.tsv > a.noheader.tsv
	tail -n +2 downloads/b.tsv > b.noheader.tsv
	tail -n +2 downloads/c.tsv > c.noheader.tsv
	tail -n +2 downloads/d.tsv > d.noheader.tsv
	tail -n +2 downloads/e.tsv > e.noheader.tsv

	cat a.noheader.tsv \
	    b.noheader.tsv \
	    c.noheader.tsv \
	    d.noheader.tsv \
	    e.noheader.tsv \
	    > $(LICHESS_OPENINGS_TSV)

	dos2unix $(LICHESS_OPENINGS_TSV) # Precaution.

# ------------------------------------------------------------
# Create study_info_baby.json
# ------------------------------------------------------------
$(STUDY_INFO_BABY): create_study_info_baby.py $(JOMEGA_NDJSON) $(PUBLIC_STUDIES) $(DEAD_STUDIES)
	python create_study_info_baby.py

# ------------------------------------------------------------
# Check study_info_baby.json for duplicate study names.
# ------------------------------------------------------------
validate_study_info_baby.touch: validate_study_info_baby.py $(STUDY_INFO_BABY)
	python validate_study_info_baby.py
	touch validate_study_info_baby.touch

# ------------------------------------------------------------
# Validate the PGN player tags against player_identity.json
# ------------------------------------------------------------
validate_pgn_players.touch: validate_pgn_players.py $(JOMEGA_PGN) validate_player_identity.touch validate_study_info_baby.touch $(NAME_DECISION_MADE)
	touch validate_pgn_players.touch

# ------------------------------------------------------------
# Glossary
# ------------------------------------------------------------
$(GLOSSARY_MD): create_glossary.py validate_concepts.touch
	mkdir -p concept_index_output
	python create_glossary.py

# ------------------------------------------------------------
# TOC
# ------------------------------------------------------------
$(TOC_MD): create_toc.py validate_courses.touch validate_study_info_baby.touch
	mkdir -p concept_index_output
	python create_toc.py

# ------------------------------------------------------------
# Parse PGN blocks
# ------------------------------------------------------------
$(PGN_BLOCKS): parse_pgn_blocks.py $(JOMEGA_PGN) $(ODDS_GAME_FENS)
	python parse_pgn_blocks.py

# ------------------------------------------------------------
# Expand study_info.json
# ------------------------------------------------------------
$(STUDY_INFO): study_info_expander.py validate_study_info_baby.touch $(PGN_BLOCKS)
	python study_info_expander.py

# ------------------------------------------------------------
# Add concept hits
# ------------------------------------------------------------
$(STUDY_INFO_HITS): study_info_add_concept_hits.py $(PGN_BLOCKS) $(STUDY_INFO) validate_concepts.touch
	python study_info_add_concept_hits.py

# ------------------------------------------------------------
# Print study summary
# ------------------------------------------------------------
$(STUDY_SUMMARY): print_study_summary.py $(STUDY_INFO_HITS)
	python print_study_summary.py > $(STUDY_SUMMARY)

# ------------------------------------------------------------
# Study Metrics
# ------------------------------------------------------------
$(STUDY_METRICS): report_study_metrics.py $(STUDY_INFO_HITS) $(JOMEGA_NDJSON) $(DEAD_STUDIES)
	python report_study_metrics.py

# ------------------------------------------------------------
# Concept Index + Metrics
# ------------------------------------------------------------
$(CONCEPT_INDEX_ALL) $(CONCEPT_METRICS_ALL): write_concept_index.py validate_courses.touch validate_concepts.touch $(STUDY_INFO_HITS) validate_indentation.touch
	mkdir -p concept_index_output
	python write_concept_index.py
	mv $(CONCEPT_INDEX_MD) $(CONCEPT_INDEX_ALL)
	mv $(CONCEPT_METRICS_MD) $(CONCEPT_METRICS_ALL)

# ------------------------------------------------------------
# lichess_openings.json
# ------------------------------------------------------------
$(LICHESS_OPENINGS_JSON): convert_tsv_2_json.py $(LICHESS_OPENINGS_TSV)
	python convert_tsv_2_json.py

# ------------------------------------------------------------
# opening_epd_map.json
# ------------------------------------------------------------
$(OPENING_EPD_MAP): build_opening_epd_map.py $(LICHESS_OPENINGS_JSON)
	python build_opening_epd_map.py

# ------------------------------------------------------------
# Create PLAYER_INDEX
# ------------------------------------------------------------
$(PLAYER_INDEX) $(OPENING_INDEX): make_player_index.py $(PUBLIC_STUDIES) $(STUDY_INFO) $(OPENING_EPD_MAP) validate_player_identity.touch
	python make_player_index.py

# ------------------------------------------------------------
# Create index files.
# ------------------------------------------------------------
$(CONCEPT_INDEX_BEGINNER) $(CONCEPT_METRICS_BEGINNER): write_concept_index.py validate_courses.touch validate_concepts.touch $(STUDY_INFO_HITS) validate_indentation.touch
	mkdir -p concept_index_output
	python write_concept_index.py --only Beginner
	mv $(CONCEPT_INDEX_MD) $(CONCEPT_INDEX_BEGINNER)
	mv $(CONCEPT_METRICS_MD) $(CONCEPT_METRICS_BEGINNER)
	sed -i "1s/.*/# Jomega's Studies Index for the Beginner Course/" $(CONCEPT_INDEX_BEGINNER)

$(CONCEPT_INDEX_INTERMEDIATE) $(CONCEPT_METRICS_INTERMEDIATE): write_concept_index.py validate_courses.touch validate_concepts.touch $(STUDY_INFO_HITS) validate_indentation.touch
	mkdir -p concept_index_output
	python write_concept_index.py --only Intermediate
	mv $(CONCEPT_INDEX_MD) $(CONCEPT_INDEX_INTERMEDIATE)
	mv $(CONCEPT_METRICS_MD) $(CONCEPT_METRICS_INTERMEDIATE)
	sed -i "1s/.*/# Jomega's Studies Index for the Intermediate Course/" $(CONCEPT_INDEX_INTERMEDIATE)

$(CONCEPT_INDEX_ADVANCED) $(CONCEPT_METRICS_ADVANCED): write_concept_index.py validate_courses.touch validate_concepts.touch $(STUDY_INFO_HITS) validate_indentation.touch
	mkdir -p concept_index_output
	python write_concept_index.py --only Advanced
	mv $(CONCEPT_INDEX_MD) $(CONCEPT_INDEX_ADVANCED)
	mv $(CONCEPT_METRICS_MD) $(CONCEPT_METRICS_ADVANCED)
	sed -i "1s/.*/# Jomega's Studies Index for the Advanced Course/" $(CONCEPT_INDEX_ADVANCED)

$(CONCEPT_INDEX_POINTCOUNTCHESS) $(CONCEPT_METRICS_POINTCOUNTCHESS): write_concept_index.py validate_courses.touch validate_concepts.touch $(STUDY_INFO_HITS) validate_indentation.touch
	mkdir -p concept_index_output
	python write_concept_index.py --only "Point Count Chess: Horowitz and Mott-Smith"
	mv $(CONCEPT_INDEX_MD) $(CONCEPT_INDEX_POINTCOUNTCHESS)
	mv $(CONCEPT_METRICS_MD) $(CONCEPT_METRICS_POINTCOUNTCHESS)
	sed -i "1s/.*/# Jomega's Studies Index for Point Count Chess: Horowitz and Mott-Smith/" $(CONCEPT_INDEX_POINTCOUNTCHESS)

$(CONCEPT_INDEX_CHESSMASTERVSCHESSAMATEUR) $(CONCEPT_METRICS_CHESSMASTERVSCHESSAMATEUR): write_concept_index.py validate_courses.touch validate_concepts.touch $(STUDY_INFO_HITS) validate_indentation.touch
	mkdir -p concept_index_output
	python write_concept_index.py --only "Chess Master vs. Chess Amateur: Euwe and Meiden"
	mv $(CONCEPT_INDEX_MD) $(CONCEPT_INDEX_CHESSMASTERVSCHESSAMATEUR)
	mv $(CONCEPT_METRICS_MD) $(CONCEPT_METRICS_CHESSMASTERVSCHESSAMATEUR)
	sed -i "1s/.*/# Jomega's Studies Index for Chess Master vs. Chess Amateur: Euwe and Meiden/" $(CONCEPT_INDEX_CHESSMASTERVSCHESSAMATEUR)

$(CONCEPT_INDEX_ROADTOCHESSMASTERY) $(CONCEPT_METRICS_ROADTOCHESSMASTERY): write_concept_index.py validate_courses.touch validate_concepts.touch $(STUDY_INFO_HITS) validate_indentation.touch
	mkdir -p concept_index_output
	python write_concept_index.py --only "Road to Chess Mastery: Max Euwe and Walter Meiden"
	mv $(CONCEPT_INDEX_MD) $(CONCEPT_INDEX_ROADTOCHESSMASTERY)
	mv $(CONCEPT_METRICS_MD) $(CONCEPT_METRICS_ROADTOCHESSMASTERY)
	sed -i "1s/.*/# Jomega's Studies Index for Road to Chess Mastery: Euwe and Meiden/" $(CONCEPT_INDEX_ROADTOCHESSMASTERY)

$(CONCEPT_INDEX_CHESSSTRUCTURES) $(CONCEPT_METRICS_CHESSSTRUCTURES): write_concept_index.py validate_courses.touch validate_concepts.touch $(STUDY_INFO_HITS) validate_indentation.touch
	mkdir -p concept_index_output
	python write_concept_index.py --only "Chess Structures: Mauricio Flores Rios"
	mv $(CONCEPT_INDEX_MD) $(CONCEPT_INDEX_CHESSSTRUCTURES)
	mv $(CONCEPT_METRICS_MD) $(CONCEPT_METRICS_CHESSSTRUCTURES)
	sed -i "1s/.*/# Jomega's Studies Index for Chess Structures: Mauricio Flores Rios/" $(CONCEPT_INDEX_CHESSSTRUCTURES)

$(CONCEPT_INDEX_PAWNPOWER) $(CONCEPT_METRICS_PAWNPOWER): write_concept_index.py validate_courses.touch validate_concepts.touch $(STUDY_INFO_HITS) validate_indentation.touch
	mkdir -p concept_index_output
	python write_concept_index.py --only "Pawn Power in Chess"
	mv $(CONCEPT_INDEX_MD) $(CONCEPT_INDEX_PAWNPOWER)
	mv $(CONCEPT_METRICS_MD) $(CONCEPT_METRICS_PAWNPOWER)
	sed -i "1s/.*/# Jomega's Studies Index for Pawn Power in Chess: Hans Kmoch/" $(CONCEPT_INDEX_PAWNPOWER)


# ------------------------------------------------------------
# Cleanup
# ------------------------------------------------------------
clean:
	rm -f $(STUDY_INFO_BABY) $(PGN_BLOCKS) $(STUDY_INFO) $(STUDY_INFO_HITS)
	rm -f $(STUDY_SUMMARY)
	rm -f validate_indentation.touch validate_concepts.touch validate_courses.touch validate_study_info_baby.touch player_identity.touch validate_player_identity.touch validate_pgn_players.touch
	rm -f $(CONCEPT_INDEX_ALL) $(CONCEPT_METRICS_ALL)
	rm -f $(CONCEPT_INDEX_BEGINNER) $(CONCEPT_METRICS_BEGINNER)
	rm -f $(CONCEPT_INDEX_INTERMEDIATE) $(CONCEPT_METRICS_INTERMEDIATE)
	rm -f $(CONCEPT_INDEX_ADVANCED) $(CONCEPT_METRICS_ADVANCED)
	rm -f $(CONCEPT_INDEX_POINTCOUNTCHESS) $(CONCEPT_METRICS_POINTCOUNTCHESS)
	rm -f $(CONCEPT_INDEX_CHESSMASTERVSCHESSAMATEUR) $(CONCEPT_METRICS_CHESSMASTERVSCHESSAMATEUR)
	rm -f $(CONCEPT_INDEX_ROADTOCHESSMASTERY) $(CONCEPT_METRICS_ROADTOCHESSMASTERY)
	rm -f $(CONCEPT_INDEX_CHESSSTRUCTURES) $(CONCEPT_METRICS_CHESSSTRUCTURES)
	rm -f $(CONCEPT_INDEX_PAWNPOWER) $(CONCEPT_METRICS_PAWNPOWER)
	rm -f $(STUDY_METRICS)
	rm -f $(LICHESS_OPENINGS_JSON) $(OPENING_EPD_MAP)
	rm -f $(PLAYER_INDEX) $(OPENING_INDEX)
	rm -f $(GLOSSARY_MD)
	rm -f $(TOC_MD)
	rm -f $(LICHESS_OPENINGS_TSV)
	rm -f a.noheader.tsv b.noheader.tsv c.noheader.tsv d.noheader.tsv e.noheader.tsv
	rm -f metadata/*.headers

clean-all: clean
	rm -f downloads/*.tsv
	rm -f $(PUBLIC_STUDIES)
