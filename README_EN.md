# Medical Record QC Helper

Electronic medical record quality control assistant, helping medical record rooms quickly check record defects, generate correction lists, and support Chinese hospital quality control workflows.

## Features

- **Defect Detection**: Supports multiple defect types including missing items, conflicting items, and time sequence issues
- **Rule Engine**: Rule-based detection logic with support for custom rule configuration
- **Correction List**: Generates correction lists in hospital-standard format
- **Multi-format Export**: Supports Excel and JSON format export

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python -m src.cli --input <medical record file> --output <output directory>
```

## Project Structure

```
medical-record-qc-helper/
├── data/              # Sample data
├── templates/         # Report templates
├── src/               # Source code
│   ├── models.py     # Data models
│   ├── rules.py      # Rule engine
│   ├── detectors/    # Detectors
│   ├── reports.py    # Report generation
│   └── exporters/    # Exporters
└── tests/             # Tests
```

## License

MIT License

---

## Support the Author

If you find this project helpful, feel free to buy me a coffee! ☕

![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| Chain | Address |
|-------|---------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |
