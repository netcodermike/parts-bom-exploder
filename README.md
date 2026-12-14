# Parts BOM Exploder

Expand nested assemblies into a consolidated list of parts and quantities for a production run.

![Sample run from Parts BOM Exploder](docs/demo.webp)

## Run

Install Python 3.11 or newer. Run these commands from the repository root.

```sh
python app.py sample.json
```

Replace `sample.json` with a JSON file following the same structure. The app prints a JSON report to standard output.

Each assembly maps child names to positive integer quantities. Standalone names are parts. Repeated references are summed and circular assemblies are rejected.

The report includes the consolidated material list and the component quantities contributed by each requested build item, scaled to that item's build quantity.

## Verify

Run `python check.py` with Python 3.11 or newer after the build step when applicable. The check verifies the bundled scenario and confirms that an invalid input returns an error.
