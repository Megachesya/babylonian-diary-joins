#!/bin/sh
# From an empty folder: photographs -> montages. Needs Python 3.12, requirements.txt and the DejaVu fonts.
# sh run_all.sh               all joins (about 230 MB of photographs, a few minutes)
# sh run_all.sh --refit       also repeats the measuring and fitting steps (rewrites the tables in figures/joins)
set -e
cd "$(dirname "$0")"
python download_photos.py
if [ "$1" = "--refit" ]; then
  python lines_source.py; python measure_photos.py; python fit_placements.py
  python check_line_spacing.py > ../../figures/joins/line_spacing_check.txt
fi
python build_joins.py
python make_contact_sheet.py
