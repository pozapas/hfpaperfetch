# HFPaperFetch

> Automated daily downloader for Hugging Face trending papers. Fetches PDFs, organizes by date, and tracks duplicates.

[![Python Version](https://img.shields.io/badge/python-3.7%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green?style=for-the-badge&logo=opensourceinitiative&logoColor=white)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-windows%20%7C%20linux%20%7C%20macos-lightgrey?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/pozapas/hfpaperfetch)

**HFPaperFetch** is a Python-based automation tool that simplifies keeping up with the latest research papers from Hugging Face. It automatically downloads trending papers daily, organizes them by date, and ensures you never miss important research.

## Features

- Automatically fetches papers from Hugging Face Daily Papers
- Organizes papers by date in structured directories
- Tracks downloaded papers to avoid redundant downloads
- Generates JSON summaries for each download session
- Detailed logs for debugging and monitoring
- Handles direct PDFs, arXiv links, and various paper sources
- Multiple options for automated daily runs

## Quick Start

### Prerequisites

- Python 3.7 or higher
- pip (Python package installer)

### Installation

1. Clone the repository:
```bash
git clone https://github.com/pozapas/hfpaperfetch.git
cd hfpaperfetch
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

### Basic Usage

Run the downloader manually:

```bash
python download_papers.py
```

This will:
- Fetch papers from the Hugging Face papers page
- Download available PDFs
- Store them in `papers/YYYY-MM-DD/` directory
- Create a summary JSON file with download statistics

## Automated Scheduling

### Option 1: Windows Task Scheduler

1. Open **Task Scheduler** (search in Windows)
2. Create a new task
3. Set trigger to **Daily** at your preferred time
4. Set action to run: `python.exe` with arguments: `"path\to\download_papers.py"`
5. Set **Start in** directory to your project directory

### Option 2: Python Scheduler

Run the built-in scheduler script:

```bash
python schedule_daily.py
```

This will automatically run downloads daily at 9:00 AM. Press `Ctrl+C` to stop.

### Option 3: Batch Script (Windows)

Use the provided batch script with Windows Task Scheduler:

1. Schedule `run_daily.bat` to run daily
2. The script handles execution and error reporting

## 📂 Project Structure

```
hfpaperfetch/
├── download_papers.py      # Main downloader script
├── schedule_daily.py        # Scheduler for automated runs
├── run_daily.bat            # Windows batch script
├── requirements.txt         # Python dependencies
├── README.md                # This file
└── papers/                  # Downloaded papers (created automatically)
    ├── 2026-01-22/
    │   ├── Paper Title 1.pdf
    │   ├── Paper Title 2.pdf
    │   └── summary.json
    ├── 2026-01-23/
    │   ├── Paper Title 3.pdf
    │   └── summary.json
    └── downloaded_papers.json
```

## Configuration

Customize the downloader by modifying `download_papers.py`:

```python
downloader = HFPapersDownloader(
    base_url="https://huggingface.co/papers",  # Papers page URL
    storage_dir="papers"                        # Storage directory
)
```

### Available Options

- `base_url`: URL of the Hugging Face papers page (default: `"https://huggingface.co/papers"`)
- `storage_dir`: Directory where papers are stored (default: `"papers"`)

## Logging

All activities are logged for monitoring and debugging:

- **Console Output**: Real-time status updates
- **Log File**: `paper_downloader.log` with detailed information

Example log output:
```
2026-01-22 09:00:00 - INFO - Starting daily paper download for 2026-01-22
2026-01-22 09:00:01 - INFO - Found 24 unique papers
2026-01-22 09:00:02 - INFO - Processing: Agentic Reasoning for Large Language Models
2026-01-22 09:00:05 - INFO - Successfully downloaded: Agentic Reasoning for Large Language Models.pdf (2456789 bytes)
```

## Advanced Usage

### Custom Scheduling

Modify `schedule_daily.py` to change the schedule:

```python
# Run at different time
schedule.every().day.at("18:00").do(run_download)

# Run multiple times per day
schedule.every().day.at("09:00").do(run_download)
schedule.every().day.at("21:00").do(run_download)
```

### JavaScript-Heavy Pages

If the Hugging Face page uses dynamic JavaScript loading, you may need to use Selenium:

1. Install Selenium:
```bash
pip install selenium
```

2. Download a browser driver (e.g., [ChromeDriver](https://chromedriver.chromium.org/))

3. Modify `_get_paper_links()` method to use Selenium WebDriver

## Notes

- **Rate Limiting**: The script includes a 1-second delay between downloads to be respectful to servers
- **Duplicate Tracking**: Papers are tracked by their unique paper ID (arXiv ID format)
- **Format Support**: Handles various paper link formats including direct PDFs and arXiv links
- **Error Handling**: Failed downloads are logged but don't stop the entire process

## 🤝 Contributing

Contributions are welcome! If you'd like to contribute:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Support

For issues, questions, or suggestions, please open an issue on [GitHub](https://github.com/pozapas/hfpaperfetch/issues).
