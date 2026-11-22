.PHONY: server status lint test

server:
	xdg-open index.html

status:
	python3 scripts/update_status.py

lint:
	ruff check scripts tests
	node --check scripts/script.js

test:
	python3 -m unittest discover -s tests -v
