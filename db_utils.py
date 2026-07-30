"""
-------------------------------------------------------------------------
db_utils.py assists with database workloads requiring:

    connecting,
    status checks,
    fetching,
    inserting.

Some functions are in place to assist with optimization by skipping
on completed work loads:

    is_date_processed + mark_date_success,
    is_client_data_downloaded + mark_client_download_success,
    is_date_reported + mark_report_success.

=========================================================================
"""

import app_utils
import sqlite3
import traceback


# Connect to SQLite DB and check if required database sheets exist
def get_connection(db_f):

    try:
        conn = sqlite3.connect(db_f)
        cur = conn.cursor()

    except Exception:
        app_utils.print_red(f"Database Connection Failed:")
        traceback.print_exc()

    try:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS client_trigger_events (
                sa_date DATE,
                sa_time TIME,
                client_name TEXT,
                event_id INTEGER PRIMARY KEY,
                details TEXT,
                ai_tag TEXT,
                ai_sub_tag TEXT,
                input1 INTEGER,
                server_date DATE,
                server_time TIME
            )
            """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS date_processing_log (
                process_date DATE PRIMARY KEY,
                status TEXT,
                processed_at DATE
            )
            """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS client_update_log (
                process_date DATE,
                client_name TEXT,
                status TEXT,
                processed_at DATE,
                PRIMARY KEY(process_date, client_name)
            )
            """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS client_reporting_log (
                process_date DATE PRIMARY KEY,
                status TEXT,
                processed_at DATE
            )
            """)

    except Exception:
        app_utils.print_red("Creating Tables Failed:")
        traceback.print_exc()

    return conn, cur


# Checks if specified date has a successful status for running through the app
def is_date_processed(cur, process_date):

    try:
        return cur.execute(
            """
            SELECT 1
            FROM date_processing_log
            WHERE process_date = ?
            AND status = 'success'
        """,
            (process_date,),
        ).fetchone()

    except Exception:
        app_utils.print_red("Failed to check if date has already completed a run:")
        traceback.print_exc()


# Creates an entry marking the specified date as successful on complete app run
def mark_date_success(cur, process_date):

    try:
        cur.execute(
            """
            INSERT INTO date_processing_log (process_date, status)
            VALUES (?, 'success')
            ON CONFLICT (process_date)
            DO UPDATE SET
                status = 'success',
                processed_at = CURRENT_TIMESTAMP
        """,
            (process_date,),
        )

    except Exception:
        app_utils.print_red("Failed to Mark date success:")
        traceback.print_exc()


# Checks if the specified date and client has a successful status for downloading event-data and saving in the DB
def is_client_data_updated(cur, process_date, client_name):

    try:
        return cur.execute(
            """
            SELECT 1
            FROM client_update_log
            WHERE process_date = ?
            AND client_name = ?
            AND status = 'success'
        """,
            (process_date, client_name),
        ).fetchone()

    except Exception:
        app_utils.print_red("Check for client download status Failed:")
        traceback.print_exc()


# Creates an entry marking the specified date and client as successful on download and saved events to DB
# Uses pair (date + client) as there could be multiple entries for each client and date but
# still requiring unique entries to prevent duplicates
def mark_client_update_success(cur, process_date, client_name):

    try:
        cur.execute(
            """
            INSERT INTO client_update_log (process_date, client_name, status)
            VALUES (?, ?, 'success')
            ON CONFLICT (process_date, client_name)
            DO UPDATE SET
                status = 'success',
                processed_at = CURRENT_TIMESTAMP
        """,
            (process_date, client_name),
        )

    except Exception:
        app_utils.print_red("Failed to mark client-date download success:")
        traceback.print_exc()


# Checks if the specified date has a successful status for creating a report file
def is_date_reported(cur, process_date):

    try:
        return cur.execute(
            """
            SELECT 1
            FROM client_reporting_log
            WHERE process_date = ?
            AND status = 'success'
        """,
            (process_date,),
        ).fetchone()

    except Exception:
        app_utils.print_red("Failed to check if date was reported on:")
        traceback.print_exc()


# Creates an entry marking the specified date as successful on creating a report file
def mark_report_success(cur, process_date):

    try:
        cur.execute(
            """
            INSERT INTO client_reporting_log (process_date, status)
            VALUES (?, 'success')
            ON CONFLICT (process_date)
            DO UPDATE SET
                status = 'success',
                processed_at = CURRENT_TIMESTAMP
        """,
            (process_date,),
        )

    except Exception:
        app_utils.print_red("Failed to mark date for reporting as successful:")
        traceback.print_exc()


# Fetches Total triggers per Client for specified date period (Grouped per Client)
def fetch_total_client_triggers(cur, where_condition):

    try:
        query = f"""
            WITH total_triggers AS (
                SELECT client_name, COUNT(details) AS trigger_qty
                FROM client_trigger_events
                {where_condition}
                AND details NOT LIKE '%clear%'
                GROUP BY client_name
            )
            SELECT te.client_name, COUNT(te.details) AS trigger_qty_clean, tt.trigger_qty
            FROM client_trigger_events te
            JOIN total_triggers tt
            ON te.client_name = tt.client_name 
            {where_condition}
            AND details NOT LIKE '%clear%'
            AND (ai_tag = 'Verified' OR ai_tag IS NULL)
            GROUP BY 1, 3
            ORDER BY 2 DESC
        """

        return cur.execute(query).fetchall()

    except Exception:
        app_utils.print_red("Fetching Total Client Triggers Failed:")
        traceback.print_exc()


# Fetches Total triggers per Client Camera for specified date period (Grouped per Client Camera)
def fetch_total_camera_triggers(cur, where_condition):

    try:
        query = f"""
            WITH total_triggers AS (
                SELECT client_name, details, COUNT(details) AS trigger_qty
                FROM client_trigger_events
                {where_condition}
                AND details NOT LIKE '%clear%'
                GROUP BY client_name, details
                ORDER BY 3 DESC
            )
            SELECT te.client_name, te.details, COUNT(te.details) AS trigger_qty_clean, tt.trigger_qty
            FROM client_trigger_events te
            JOIN total_triggers tt
            ON te.client_name = tt.client_name 
            AND te.details = tt.details
            {where_condition}
            AND te.details NOT LIKE '%clear%'
            AND (te.ai_tag = 'Verified' OR ai_tag IS NULL)
            GROUP BY te.client_name, te.details, tt.trigger_qty
            ORDER BY 3 DESC
        """

        return cur.execute(query).fetchall()

    except Exception:
        app_utils.print_red("Fetching Total Camera Triggers Failed:")
        traceback.print_exc()


# Fetches Total triggers per Hour for specified date period (Grouped per Hour)
def fetch_total_hourly_triggers(cur, where_condition):

    try:
        query = f"""
            WITH total_triggers AS (
                SELECT 
                strftime('%H:00', server_time) AS hour_of_day,
                COUNT(*) AS total_entries
                FROM client_trigger_events
                {where_condition}
                AND details NOT LIKE '%clear%'
                GROUP BY 
                1
                ORDER BY 
                hour_of_day ASC
            )
            SELECT 
            strftime('%H:00', te.server_time) AS hour_of_day_clean,
            COUNT(*) AS total_entries_clean,
            tt.total_entries
            FROM client_trigger_events te
            JOIN total_triggers tt
            ON strftime('%H:00', te.server_time) = hour_of_day
            {where_condition}
            AND details NOT LIKE '%clear%'
            AND (ai_tag = 'Verified' OR ai_tag IS NULL)
            GROUP BY 
            1, 3
            ORDER BY 
            2 DESC
        """

        return cur.execute(query).fetchall()

    except Exception:
        app_utils.print_red("Fetching Total Hourly Triggers Failed:")
        traceback.print_exc()


# Creates / Inserts a single event entry to the DB
def record_event(cur, event_data):
    cur.execute(
        """
        INSERT INTO client_trigger_events (
            sa_date,
            sa_time,
            client_name,
            event_id,
            details,
            ai_tag,
            ai_sub_tag,
            input1,
            server_date,
            server_time
            )
            VALUES (?,?,?,?,?,?,?,?,?,?)
            ON CONFLICT (event_id) DO NOTHING
            """,
        (
            event_data[0],
            event_data[1],
            event_data[2],
            event_data[3],
            event_data[4],
            event_data[5],
            event_data[6],
            event_data[7],
            event_data[8],
            event_data[9],
        ),
    )
