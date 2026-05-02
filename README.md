# Chrome Bookmark Rescue

A Python utility for rescuing, deduplicating, categorizing, and exporting Google Chrome bookmarks across multiple local Chrome profiles.

This project is designed for people whose bookmarks are scattered across many Chrome profiles, Google accounts, school/work sessions, abandoned browser profiles, and messy historical folder structures. It safely reads Chrome's local bookmark data, preserves original metadata, and generates clean searchable exports without modifying Chrome's live files.

## Why this exists

Chrome bookmarks can become surprisingly difficult to manage when they are split across multiple profiles such as:

- Personal Gmail
- School Gmail
- Work Gmail
- Organization accounts
- Old Chrome profiles
- `Default`, `Profile 1`, `Profile 2`, `Person 1`, etc.

Over time, bookmarks may end up buried in inconsistent structures like:

```text
12/26/2024 > B > https://pygam.readthedocs.io/en/latest/
```

or scattered across categories such as:

- Programming tutorials
- Research papers
- Course websites
- Google Docs, Slides, Sheets, and Forms
- Job applications
- LinkedIn and Handshake pages
- YouTube/music links
- Chess videos
- Math and physics references
- Hardware, embedded systems, drones, and FPGA links
- Localhost/Jupyter/file URLs
- Student organization and school resources

Chrome Bookmark Rescue turns that chaos into a clean, deduplicated, categorized archive.

## What it does

Chrome Bookmark Rescue currently:

- Detects local Chrome user data directories on Windows
- Finds bookmark files across Chrome profiles
- Reads Chrome's native `Bookmarks` JSON files
- Best-effort maps profile folders to profile/account names using Chrome's `Local State`
- Flattens nested bookmark folders into searchable records
- Preserves original metadata:
  - source profile directory
  - profile name
  - account email when available
  - Chrome bookmark root
  - original folder path
  - title
  - URL
  - canonical URL
  - detected category
  - date added
- Canonicalizes URLs for practical deduplication
- Cleans noisy Google Search URLs
- Removes common tracking parameters
- Deduplicates by canonical URL
- Categorizes bookmarks using domain and keyword rules
- Exports raw and cleaned results
- Generates duplicate and summary reports
- Generates a Chrome-importable bookmarks HTML file
- Generates an uncategorized report for iterative rule improvement

## Safety first

This project is intentionally read-only with respect to Chrome.

It does **not**:

- Modify Chrome's live bookmark files
- Delete bookmarks
- Move bookmarks
- Write into Chrome profile folders
- Require Chrome login credentials
- Upload your bookmarks anywhere
- Use external APIs

It reads local Chrome bookmark JSON files and writes exports to your project directory.

## Current output files

Running the rescue command creates an `exports/` folder containing:

```text
exports/
├─ all_bookmarks_raw.json
├─ all_bookmarks_raw.csv
├─ bookmarks_unique.json
├─ bookmarks_unique.csv
├─ bookmarks_unique.md
├─ bookmarks_importable.html
├─ duplicate_report.md
├─ summary_report.md
└─ uncategorized_report.md
```

### `all_bookmarks_raw.json`

All bookmarks found across all detected profiles, before deduplication.

### `all_bookmarks_raw.csv`

Spreadsheet-friendly version of all raw bookmarks.

### `bookmarks_unique.json`

Deduplicated bookmarks using canonical URLs.

### `bookmarks_unique.csv`

Spreadsheet-friendly version of deduplicated bookmarks.

### `bookmarks_unique.md`

Human-readable Markdown archive grouped by category.

### `bookmarks_importable.html`

Chrome-importable bookmark file.

You can import it through:

```text
chrome://bookmarks > three-dot menu > Import bookmarks
```

### `duplicate_report.md`

Shows duplicate URL groups and where each copy came from.

### `summary_report.md`

Shows high-level counts by category, profile/account, and folder path.

### `uncategorized_report.md`

Shows bookmarks that the categorizer could not classify. This is useful for improving the category rules.

## Example categories

The categorizer is rule-based and designed around real-world messy bookmark collections. Current categories include:

- AI / Machine Learning
- Programming / Software Engineering
- Computer Vision / Robotics
- Math
- Physics / HEP / CERN
- Courses / UCSD / School
- Google Workspace / Docs
- Jobs / Career / Applications
- Hardware / Embedded / FPGA / Drones
- Research Papers / PDFs
- Organizations / UCSD Student Orgs
- Scheduling / Meetings
- Cloud / NRP / Infrastructure
- LaTeX / Writing / Documents
- Books / Textbooks
- YouTube / Music / Media
- Games / Hobbies
- Safety / Wellness / Legal Resources
- Shopping / Products
- Travel / Maps / Places
- Local Files / Localhost
- Politics / News / Society
- Social / Communication
- Quick Google Searches / Calculations
- Uncategorized

## Installation

### 1. Clone the repository

```powershell
git clone https://github.com/YOUR_USERNAME/chrome-bookmark-rescue.git
cd chrome-bookmark-rescue
```

### 2. Create a virtual environment

Recommended Python version: **Python 3.11**.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install the project

```powershell
pip install -e ".[dev]"
```

## Usage

### Show detected Chrome user data directories

```powershell
python -m chrome_bookmark_rescue profiles
```

Example output:

```text
C:\Users\YourName\AppData\Local\Google\Chrome\User Data
```

This is expected. Chrome usually stores many profiles inside one user data directory:

```text
Default
Profile 1
Profile 2
Profile 3
Person 1
Guest Profile
System Profile
```

### Scan bookmark count

```powershell
python -m chrome_bookmark_rescue scan
```

Example output:

```text
Found 2348 bookmarks.
```

### Run the full rescue

```powershell
python -m chrome_bookmark_rescue rescue
```

### Export to a custom folder

```powershell
python -m chrome_bookmark_rescue rescue --export-dir C:\Users\YourName\Desktop\bookmark-exports
```

## Recommended workflow

### Phase 1: Rescue only

Run:

```powershell
python -m chrome_bookmark_rescue rescue
```

Then inspect:

```text
exports\summary_report.md
exports\duplicate_report.md
exports\bookmarks_unique.md
exports\uncategorized_report.md
```

Do not delete old bookmarks yet.

### Phase 2: Improve categorization

Open:

```text
exports\uncategorized_report.md
```

If important bookmarks are still uncategorized, add rules to:

```text
src/chrome_bookmark_rescue/categorize.py
```

Then rerun:

```powershell
python -m chrome_bookmark_rescue rescue
```

Repeat until the category quality is acceptable.

### Phase 3: Import clean bookmarks into one Chrome profile

Open Chrome in the profile you want to use as your main profile.

Go to:

```text
chrome://bookmarks
```

Then use:

```text
Three-dot menu > Import bookmarks
```

Import:

```text
exports\bookmarks_importable.html
```

Chrome will create an imported folder. Inspect it before deleting or changing anything else.

### Phase 4: Keep old profiles for a while

Do not immediately delete old bookmarks or profiles. Keep the original data until you trust the rescued archive.

## Project structure

```text
chrome-bookmark-rescue/
├─ pyproject.toml
├─ README.md
├─ .gitignore
├─ src/
│  └─ chrome_bookmark_rescue/
│     ├─ __init__.py
│     ├─ __main__.py
│     ├─ models.py
│     ├─ paths.py
│     ├─ chrome_reader.py
│     ├─ normalize.py
│     ├─ categorize.py
│     ├─ dedupe.py
│     ├─ exporters.py
│     └─ app.py
├─ tests/
│  └─ test_normalize.py
└─ exports/
```

## How it works

### 1. Profile discovery

The app searches likely Chrome user data directories, especially on Windows:

```text
C:\Users\<user>\AppData\Local\Google\Chrome\User Data
```

It then looks for profile folders containing a `Bookmarks` file.

### 2. Profile metadata

The app reads Chrome's `Local State` file when available to map profile folders like:

```text
Default
Profile 1
Profile 2
```

to friendlier profile names or account emails.

This mapping is best-effort because Chrome does not always expose complete account metadata locally.

### 3. Bookmark parsing

Each Chrome `Bookmarks` file is JSON. The app recursively walks bookmark folders and extracts every URL bookmark.

Nested folders are flattened into a `folder_path` field.

### 4. URL canonicalization

URLs are canonicalized for deduplication.

The app currently:

- Lowercases schemes and hosts
- Removes `www.`
- Removes trailing slashes from non-root paths
- Drops fragments
- Removes common tracking parameters
- Normalizes Google Search URLs to keep only the actual search query

For example:

```text
https://www.google.com/search?q=ring+theory+filetype:pdf+site:clemson.edu&ei=...&ved=...
```

becomes:

```text
https://google.com/search?q=ring+theory+filetype%3Apdf+site%3Aclemson.edu
```

### 5. Categorization

Categorization is currently rule-based.

It uses:

- URL domains
- URL paths
- bookmark titles
- original folder paths
- extracted Google Search queries

This is intentionally simple, transparent, and easy to customize.

### 6. Deduplication

Deduplication currently keeps the first bookmark found for each canonical URL.

Future versions may support smarter dedupe strategies.

## Testing

Run tests with:

```powershell
pytest
```

Current tests focus on URL canonicalization behavior.

## Privacy notes

Your bookmarks can contain sensitive information, including:

- Private Google Docs
- Job applications
- School records
- Local file paths
- Internal localhost URLs
- Personal searches
- Health, legal, or safety resources
- Private organization links

For that reason:

- Do not commit files from `exports/`
- Do not commit copied Chrome `Bookmarks` files
- Do not paste private bookmark exports publicly
- Review generated Markdown/CSV files before sharing

The included `.gitignore` should exclude generated exports and private browser data.

## GitHub publishing checklist

Before pushing to GitHub:

```powershell
git status
```

Make sure these are **not** being committed:

```text
exports/
Bookmarks
Bookmarks.bak
Local State
*.csv
*.json exports containing private bookmarks
```

Good files to commit:

```text
README.md
pyproject.toml
.gitignore
src/
tests/
```

## Roadmap

The project already solves the core rescue problem. These are the most useful future improvements.

### 1. SQLite database backend

Add a local SQLite database for bookmark history and richer querying.

Possible benefits:

- Faster repeated scans
- Search across previous rescue runs
- Track when a bookmark first appeared
- Track when a bookmark disappeared
- Store category decisions persistently
- Support a future local UI

Potential tables:

```text
bookmarks
profiles
scan_runs
categories
duplicate_groups
url_observations
```

### 2. Persistent deduplication state

Current dedupe is stateless. A future version could remember previous canonical URLs and decisions.

Useful for:

- Avoiding repeated review of the same duplicate
- Remembering preferred title/folder/category
- Keeping a stable canonical record across runs
- Detecting newly added bookmarks

### 3. Smarter duplicate resolution

Current dedupe keeps the first occurrence. Future strategies could prefer:

- Newest bookmark
- Oldest bookmark
- Shortest folder path
- Most descriptive title
- Specific preferred profile/account
- Non-localhost over localhost
- Non-tracking URL over noisy URL
- User-selected preferred source

### 4. Fuzzy title and near-duplicate matching

Some bookmarks are duplicates even when URLs differ.

Examples:

- Same article with and without query parameters
- Same PDF mirrored on different domains
- Same Google Doc with different tab/slide anchors
- Same YouTube video with different playlist parameters
- Same paper from arXiv, OpenReview, and a PDF mirror

A future fuzzy matcher could use:

- normalized titles
- domain similarity
- URL path similarity
- document IDs
- YouTube video IDs
- Google Doc/Slide/Sheet IDs
- arXiv IDs
- PDF filenames

### 5. Dead-link checker

Add an optional checker that tests whether bookmarks still resolve.

Important design choice: this should be opt-in because it touches external websites and can be slow.

Possible output categories:

```text
alive
redirected
not_found
forbidden
timeout
ssl_error
local_only
chrome_internal
manual_review
```

### 6. Domain-based reports

Generate reports showing the most common domains.

Useful reports:

- Top domains overall
- Top domains by category
- Top domains by profile
- Suspicious/noisy domains
- Domains with many duplicates
- Localhost/file URLs
- Google Search URLs
- Google Workspace links
- Job/career links
- PDF-heavy domains

### 7. Category tuning report

Generate a report showing why each bookmark was categorized.

Example:

```text
Category: Physics / HEP / CERN
Matched keyword: cern
Source field: URL host
URL: https://indico.cern.ch/...
```

This would make category debugging much easier.

### 8. Auto-generated README/project notes

Add a command that updates project documentation based on the actual codebase.

Possible command:

```powershell
python -m chrome_bookmark_rescue docs
```

Possible outputs:

```text
README.generated.md
docs/architecture.md
docs/category_rules.md
docs/export_formats.md
```

### 9. Scheduled daily or weekly bookmark rescue

Add a supported workflow for scheduled rescue runs.

On Windows, this could use Task Scheduler.

Possible command:

```powershell
python -m chrome_bookmark_rescue rescue --export-dir C:\Users\YourName\Documents\bookmark-backups
```

Potential schedule:

```text
Daily at 9 PM
Weekly every Sunday
Before shutdown
After login
```

Future versions could include a helper script to create the scheduled task.

### 10. Simple local search UI

Build a local-only search interface over exported bookmarks or a SQLite database.

Possible options:

- Streamlit app
- Flask app
- FastAPI app
- Static HTML search page
- Tiny local desktop app

Useful features:

- Search title, URL, category, folder path, and profile
- Filter by category
- Filter by profile/account
- Show duplicates
- Show recently added bookmarks
- Show localhost/file links
- Open links directly

### 11. Markdown vault export

Export bookmarks into a clean Markdown knowledge vault.

Possible structure:

```text
vault/
├─ AI Machine Learning.md
├─ Programming Software Engineering.md
├─ Math.md
├─ Physics HEP CERN.md
├─ Jobs Career Applications.md
└─ index.md
```

This would work well with:

- Obsidian
- VS Code
- GitHub
- local Markdown search
- personal knowledge bases

### 12. Optional Notion export

Add a Notion-compatible CSV or API-based export.

Fields could include:

```text
Title
URL
Category
Profile
Folder Path
Date Added
Duplicate Group
Notes
Status
```

API export should remain optional because it requires credentials.

### 13. Chrome extension companion

A future Chrome extension could help prevent the mess from coming back.

Possible extension features:

- Suggest a category when bookmarking a page
- Warn when a URL is already bookmarked in another profile
- Add tags
- Send bookmark events to a local rescue database
- Provide quick search across rescued bookmarks

This is a later-stage feature. The Python app should remain useful without it.

### 14. Cross-browser support

Future support could include:

- Microsoft Edge
- Brave
- Chromium
- Firefox
- Vivaldi

Many Chromium-based browsers use similar bookmark formats, so Edge/Brave support may be relatively straightforward.

Firefox support would require reading a different bookmarks/history database.

### 15. Import planning mode

Before creating an importable HTML file, the app could generate a proposed cleaned folder hierarchy.

Example:

```text
Chrome Bookmark Rescue
├─ AI / Machine Learning
├─ Programming / Software Engineering
├─ Math
├─ Physics / HEP / CERN
├─ Jobs / Career / Applications
├─ Google Workspace / Docs
└─ Local Files / Localhost
```

Future versions could let users choose:

- flat category structure
- category/domain structure
- category/profile structure
- preserve original folder path under category
- exclude local/private links from import

### 16. Secret/private link detection

Some bookmarks should probably not be imported or shared.

Future private-link detection could flag:

- URLs with tokens
- private Google Docs
- localhost links
- file paths
- Zoom links
- calendar event links
- form response links
- job application portals
- internal GitLab links
- private cloud dashboards

Output:

```text
private_review_report.md
```

### 17. Browser-independent archive format

Create a stable archive format that is independent of Chrome.

Potential format:

```text
bookmark_archive.json
```

with a schema version:

```json
{
  "schema_version": "1.0",
  "created_at": "...",
  "bookmarks": []
}
```

This would make future migrations easier.

## Development principles

This project should stay:

- Safe by default
- Local-first
- Transparent
- Easy to customize
- Useful even without a GUI
- Conservative about deletion
- Conservative about deduplication
- Friendly to messy real-world data

## Limitations

Current limitations:

- Windows-first path discovery
- Rule-based categorization
- No live Chrome modification
- No browser extension yet
- No SQLite database yet
- No dead-link checking yet
- No fuzzy duplicate detection yet
- Profile email detection is best-effort
- Importable HTML does not preserve every original folder path

## Contributing

Contributions are welcome.

Good first improvements:

- Add more category rules
- Improve URL canonicalization
- Add tests for Google Search URL cleaning
- Add Edge/Brave profile discovery
- Add domain reports
- Add SQLite storage
- Add dead-link checking as an optional command
- Add a local search UI

## License

Choose a license before publishing publicly.

Recommended simple options:

- MIT License
- Apache-2.0 License

If unsure, MIT is a common choice for small open-source utility projects.

## Disclaimer

This tool reads local browser bookmark files and produces exports. It is your responsibility to review outputs before sharing or importing them. Keep backups of important browser data before making manual changes in Chrome.
