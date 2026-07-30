"""
-------------------------------------------------------------------------
get_events.py performs tasks as:

    collecting data from server:
        collects all the existing clients from the server (in a list containing dictionaries per client).

    Clients gets looped for the remainder of tasks:

    updating local file data:
        updates the newman collection to include the updated authentication details and dates for requests.

    downloading files from server:
        downloads the client event file, (this evolved from saving the response xlsx files, to instead directly using the response.content).

    updates events on the database
        starts the function process_client_for_date on parse_events.py with the required input arguments.

=========================================================================
"""

import app_utils
import db_utils
import parse_events

import os


# Removes any whitespaces and replaces spaces between name with underscore
def clean_client_name(name):
    name = name.strip()

    name = name.replace(" ", "_").title()

    return name


# Collects a list containing all clients from server,
# this ensures any newly added clients will automatically be included
def get_clients():

    # List provided below just for illustrative functionality:
    client_list = [
        {
            "groupid": 1,
            "title": "Client A",
        },
        {
            "groupid": 2,
            "title": "Client B",
        },
        {
            "groupid": 3,
            "title": "Client C",
        },
        {
            "groupid": 4,
            "title": "Client D",
        },
        {
            "groupid": 5,
            "title": "Client E",
        },
    ]

    return client_list


# Updates newman collection with new IAS keys and dates in the client url's
def download_event_file(client_name, date):

    # Client files provided in folder: eventsData Folder
    client_events_file = f"{client_name}.xlsx"
    file_path = os.path.join("eventsData", str(date), client_events_file)

    # previous returned the response.content
    # returning file path for illustrative functionality
    return file_path


# Gets all the clients then loops them to get new events and then start the parsing of the events
def run_client_tasks(conn, cur, process_date):

    client_list = get_clients()
    for client in client_list:

        # Checks if an entry exists in client_update_log for the (date + client)
        # to prevent re-run of tasks
        client_update_check = db_utils.is_client_data_updated(cur, process_date, client["title"])
        if client_update_check:
            app_utils.print_red("<< -- Client events already updated — skipping -- >>")
            continue

        app_utils.print_yellow("=== Client Event-Data Update Starting ===")

        client_title_raw = client["title"]
        client_title = clean_client_name(client_title_raw)

        client_data = download_event_file(client_title, process_date)
        app_utils.print_green("Got Updated Event data.")

        app_utils.print_yellow("Pushing Updated Events to Database...")
        totals_data = parse_events.process_client_for_date(
            conn, process_date, client_data, client_title
        )
        app_utils.print_green(f"Database update completed for {client_title}.\n")

    return totals_data
