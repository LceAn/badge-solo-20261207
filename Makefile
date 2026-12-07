.PHONY: test build clean

test:
	python -m unittest discover -s tests -v

build:
	python -m build

clean:
	rm -rf build dist *.egg-info
