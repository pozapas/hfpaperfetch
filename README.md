# Hugging Face Daily Papers Downloader

A Python tool that automatically downloads PDFs of papers from the [Hugging Face Daily Papers](https://huggingface.co/papers) website and stores them in an organized directory structure.

## Features

- Automatically scrapes the Hugging Face papers page
- Downloads PDFs of available papers
- Organizes papers by date in separate folders
- Tracks downloaded papers to avoid duplicates
- Creates summary JSON files for each download session
- Logs all activities for debugging

## Installation

1. Install Python 3.7 or higher
2. Install required dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### Manual Run

Run the script manually:

```bash
python download_papers.py
```

This will:

- Fetch papers from the Hugging Face papers page
- Download available PDFs
- Store them in `papers/YYYY-MM-DD/` directory
- Create a summary JSON file with download statistics

### Automated Daily Runs

#### Option 1: Windows Task Scheduler

1. Open Task Scheduler (search for "Task Scheduler" in Windows)
2. Create a new task
3. Set the trigger to "Daily" at your preferred time
4. Set the action to run: `python.exe` with arguments: `"path\to\download_papers.py"`
5. Set the "Start in" directory to your project directory

#### Option 2: Python Scheduler Script

Use the provided `schedule_daily.py` script which uses the `schedule` library to run daily.

#### Option 3: Batch Script (Windows)

Use the provided `run_daily.bat` file and schedule it with Windows Task Scheduler.

## Directory Structure

```
papers/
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

You can modify the following in `download_papers.py`:

- `storage_dir`: Directory where papers are stored (default: "papers")
- `base_url`: URL of the papers page (default: "https://huggingface.co/papers")

## Logging

All activities are logged to:

- Console output
- `paper_downloader.log` file

## Notes

- The script respects rate limiting with a 1-second delay between downloads
- Already downloaded papers are tracked to avoid duplicates
- The script handles various paper link formats (direct PDFs, arXiv links, etc.)
- Some papers may not have direct PDF links available on the Hugging Face page
- If the page uses JavaScript to load content dynamically, you may need to use Selenium instead (see Advanced Usage)

## Advanced Usage

If the Hugging Face papers page loads content dynamically with JavaScript, you may need to use a browser automation tool. You can modify the script to use Selenium:

1. Install Selenium: `pip install selenium`
2. Download a browser driver (e.g., ChromeDriver)
3. Modify `_get_paper_links()` method to use Selenium WebDriver instead of requests

## Troubleshooting

1. **No papers found**: The Hugging Face page structure may have changed. Check the HTML structure and update the scraping logic if needed.
2. **PDF download fails**: Some papers may require authentication or may not have direct PDF links. Check the logs for specific error messages.
3. **Permission errors**: Ensure you have write permissions in the storage directory.

## License

This tool is provided as-is for personal use.
