import json
import re
import urllib.error
import urllib.request

import duckdb


#configuration
API_URL = (
    "https://api.github.com/repos/"
    "DataTalksClub/data-engineering-zoomcamp/issues"
)

DATABASE_PATH = "taxi_rides.duckdb"

HEADERS = {
    "Accept": "application/vnd.github+json",
    "User-Agent": "data-engg-workspace",
}

TIMEOUT = 30
PER_PAGE = 100


#fetch one API page
def fetch_page(url):
    request = urllib.request.Request(url, headers=HEADERS)

    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
            if response.status != 200:
                raise RuntimeError(
                    f"API request failed with status: {response.status}"
                )

            data = json.loads(response.read().decode("utf-8"))
            link_header = response.headers.get("Link")

            return data, link_header

    except urllib.error.HTTPError as error:
        raise RuntimeError(
            f"HTTP error {error.code}: {error.reason}"
        ) from error

    except urllib.error.URLError as error:
        raise RuntimeError(
            f"Network error: {error.reason}"
        ) from error


#extract the next page URL
def get_next_url(link_header):
    if not link_header:
        return None

    match = re.search(r'<([^>]+)>;\s*rel="next"', link_header)

    if match:
        return match.group(1)

    return None


#fetch all pages
def fetch_all_issues():
    url = f"{API_URL}?state=all&per_page={PER_PAGE}"

    all_issues = []
    page_number = 1

    while url:
        print(f"Fetching page {page_number}...")

        data, link_header = fetch_page(url)

        if not isinstance(data, list):
            raise RuntimeError("Unexpected API response format.")

        all_issues.extend(data)

        print(f"Records fetched from page: {len(data)}")

        url = get_next_url(link_header)
        page_number += 1

    print(f"\nTotal pages fetched: {page_number - 1}")
    print(f"Total records fetched: {len(all_issues)}")

    return all_issues


#normalize nested JSON records
def normalize_issue(issue):
    user = issue.get("user") or {}
    reactions = issue.get("reactions") or {}
    labels = issue.get("labels") or []

    return (
        issue["id"],
        issue.get("number"),
        issue.get("title"),
        issue.get("state"),
        user.get("login"),
        user.get("id"),
        issue.get("comments", 0),
        issue.get("created_at"),
        issue.get("updated_at"),
        issue.get("closed_at"),
        "pull_request" in issue,
        json.dumps([label.get("name") for label in labels]),
        reactions.get("total_count", 0),
        issue.get("html_url"),
    )


#create table and load records into DuckDB
def load_into_duckdb(issues):
    connection = duckdb.connect(DATABASE_PATH)

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS github_issues (
                id BIGINT PRIMARY KEY,
                issue_number INTEGER,
                title VARCHAR,
                state VARCHAR,
                user_login VARCHAR,
                user_id BIGINT,
                comments INTEGER,
                created_at TIMESTAMPTZ,
                updated_at TIMESTAMPTZ,
                closed_at TIMESTAMPTZ,
                is_pull_request BOOLEAN,
                labels VARCHAR,
                reactions_total_count INTEGER,
                html_url VARCHAR
            )
        """)

        insert_query = """
            INSERT OR REPLACE INTO github_issues VALUES (
                ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
            )
        """

        rows = [normalize_issue(issue) for issue in issues]

        if rows:
            connection.executemany(insert_query, rows)

        total_rows = connection.execute("""
            SELECT COUNT(*) FROM github_issues
        """).fetchone()[0]

        print(f"\nRecords loaded/updated: {len(rows)}")
        print(f"Total records in github_issues: {total_rows}")

    finally:
        connection.close()


#main execution
def main():
    issues = fetch_all_issues()

    if not issues:
        print("No records received from the API.")
        return

    load_into_duckdb(issues)

    print("\nGitHub API ingestion completed successfully.")


if __name__ == "__main__":
    main()