.PHONY: audit pages

# Consistency of the Rosetta study pages against data/rosetta.
audit:
	python3 tools/audit_rosetta.py

pages:
	python3 tools/build_pages.py
