PYTHON ?= ~/venv/bin/python

start:
	@$(PYTHON) ./manage.py runserver

test:
	@$(PYTHON) ./manage.py test

coverage:
	@$(PYTHON) -m coverage run ./manage.py test
	@$(PYTHON) -m coverage report -m

coverage-check:
	@$(PYTHON) -m coverage run ./manage.py test
	@$(PYTHON) -m coverage report --fail-under=80

coverage-html:
	@$(PYTHON) -m coverage run ./manage.py test
	@$(PYTHON) -m coverage html

docker-up:
	@docker compose up --build

docker-down:
	@docker compose down