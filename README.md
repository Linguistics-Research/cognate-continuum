# Cognate Continuum Python Package
# How to use


## Development setup
### Create Python virtual env
```bash 
python -m venv venv
```

**Mac/Linux:**
```bash 
. venv/bin/activate
```
**Windows:**
```bash 
venv/scripts/activate
```

### Install dev dependencies 
```bash
pip install -e ".[dev]"
```


### Run tests
- Run all tests with `pytest` in terminal
- Run specific tests by `pytest -q tests/<test_file>`