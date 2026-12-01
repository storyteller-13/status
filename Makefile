.PHONY: server status lint test

server:
	python3 -m http.server --bind 127.0.0.1 8022

status:
	python3 scripts/update_status.py

lint:
	ruff check scripts tests
	node --check scripts/script.js

test:
	python3 -m unittest discover -s tests -v
