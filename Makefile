.PHONY: build test demo grafico serve assets check clean
build:
	python3 -m compileall -q src
test:
	python3 -m unittest discover -s tests -v
demo:
	./bin/ara1066 demo
grafico:
	./bin/ara1066 grafico assets/grafico.svg
serve:
	./bin/ara1066 serve
assets:
	python3 tools/make_assets.py
check: test
	./bin/ara1066 grafico /tmp/ara1066-grafico-check.svg
	diff assets/grafico.svg /tmp/ara1066-grafico-check.svg
	./bin/ara1066 demo > /dev/null
	./bin/ara1066 plan exemplo/rede.json > /dev/null
clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
