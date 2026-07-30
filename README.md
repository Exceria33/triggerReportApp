# **TriggerReportApp** 

### A Python application that imports CCTV event records, stores it in SQLite, and generates a per day Excel files containing: daily, weekly, and monthly reports for trigger analysis.

This project helps to identify overactive CCTV cameras and overall site activity.

---
![alt text](ScreenshotTerminal.jpg)

---

## Info

> The original scope of this repository has been changed to keep methods, information and credentials of both Rest API's and Clients confidential.
>
>Originally the Client information and event documentation was downloaded from our servers using Rest API calls. For the purpose of a running demonstration five sample client files have been sanitized and included in the eventsData folder so the CLI can run.
>
>The `Reports` folder already contains the generated report files. Delete the `Reports` folder before running the application if you wish to generate a fresh set of reports, or just use the input prompt on the CLI to replace the files.

---

## Features 

- Imports client CCTV event data
- Parses and filters event records
- Stores events in a SQLite database
- Tracks processing and reporting status
- Generates Excel reports per date

---

## Reporting

An Excel report file is created for each day and includes 3 periods: 
- Daily
- Weekly
- Monthly.

Each reporting period includes:
- Per Client Events
- Per Camera Events
- Per Hour Events 

![alt text](ScreenshotReport.jpg)

> 
> User input / Feedback would be required for re-running a report date - files overwrites.

---

## Quickstart — Run locally 

### 1. Create and activate a virtual environment:

```bash 
python -m venv .venv
```

```bash 
source .venv/bin/activate # (Linux/macOS) 
```

```bash
.venv\Scripts\activate # (Windows)
``` 

---

### 2. Install dependencies:

```bash
pip install -r requirements.txt
```

---
### 3. Run the program:
```bash
python master_update.py
```

---

## Project Structure

- `master_update.py` — main() script for starting per day processes.
- `get_events.py` — Gets info and events records for all clients then starts per client processes.
- `parse_events.py` — Parses client events records, standardizes data and commits events to database.
- `reporting.py` — Creates Excel report documents with different report criteria.
- `db_utils.py` — Utility script for Creating the DB / starting DB connection and holds all the Query tasks
- `app_utils.py` — Utility script for Logging, User input verification, printing in color and returning saving paths
- `xl_utils.py` — Utility script assists with selecting / creating Workbooks & Worksheets, final column alignment of xlsx documents
- `eventsData/` — Stored Client files (sanitized)
- `Reports` — Destination Excel reports folder, folders are created by month of year and report files per day
- `Totals_log.json` — Log's all events processed (not committed)
- `Client_log.json` — Log's per Client events processed (not committed)
- `Error_log.json` — Log's Errors on each process run. (not committed)
- `ClientTriggerDB.db` — SQLite Database (not committed)

## What can still be added?
- More defined reporting methods. (e.g. No event clients & cameras per period, Potential internal theft based on deviation of site behavior and event qty per camera and hour)  

## Technologies

- Python 3
- SQLite
- Openpyxl
- REST APIs (production version)
- JSON

## License
This project is licensed under the MIT License. See the `LICENSE` file for details.

**Note:** This repository is a personal learning assignment created by the author. While the code is licensed under the MIT License and may be reused under that license, please **do not reuse or submit this work verbatim for coursework or assignments**.

## Contributing 
Thank you for your interest, but this project is not accepting contributions at this time. If you have questions about the code or want to discuss approaches, please open an issue or contact the author.

---

