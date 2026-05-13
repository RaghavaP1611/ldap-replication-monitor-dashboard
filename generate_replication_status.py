import json
from datetime import datetime
from pathlib import Path


INPUT_FILE = "sample_replication_status.json"
OUTPUT_FILE = "replication_status.html"


def get_lag_class(lag_time):
    try:
        hours, minutes, seconds = map(int, lag_time.split(":"))
        total_minutes = hours * 60 + minutes

        if total_minutes <= 5:
            return "within-5"
        elif total_minutes <= 15:
            return "within-15"
        else:
            return "over-15"
    except ValueError:
        return "unknown"


def main():
    with open(INPUT_FILE, "r") as file:
        data = json.load(file)

    formatted_time = datetime.now().strftime("%A, %m/%d/%Y %I:%M:%S %p")

    html_output = f"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Directory Server Replication Status</title>
<style>
body {{
    font-family: Arial, sans-serif;
    margin: 20px;
    background-color: #f4f4f4;
}}
.header {{
    background-color: #1e608b;
    color: white;
    padding: 12px;
    text-align: center;
    font-weight: bold;
}}
.timestamp {{
    font-size: 0.8em;
    margin-top: 5px;
}}
.legend {{
    margin: 15px auto;
    padding: 10px;
    background-color: #e0e0e0;
    border-radius: 5px;
    text-align: center;
}}
.legend span {{
    display: inline-block;
    margin: 5px;
    padding: 6px 12px;
    border-radius: 5px;
}}
.within-5 {{
    background-color: #d5f5e3;
}}
.within-15 {{
    background-color: #ffff80;
}}
.over-15 {{
    background-color: #f51212;
    color: white;
}}
.unknown {{
    background-color: #f51212;
    color: white;
}}
.error-text {{
    color: red;
    font-weight: bold;
}}
table {{
    width: 100%;
    border-collapse: collapse;
    margin-bottom: 20px;
}}
th, td {{
    border: 1px solid #ccc;
    padding: 10px;
    text-align: left;
    font-size: 0.9em;
}}
th {{
    background-color: #7fb3d5;
}}
.server-header {{
    background-color: #b2babb;
    text-align: center;
    font-weight: bold;
}}
.replica-details {{
    background-color: #4682B4;
    color: white;
    text-align: center;
    font-weight: bold;
}}
</style>
</head>
<body>
<div class="header">
    Directory Server Replication Status
    <div class="timestamp">Generated: {formatted_time}</div>
</div>

<div class="legend">
    <strong>Replication Lag Legend:</strong>
    <span class="within-5">Within 5 minutes</span>
    <span class="within-15">Within 15 minutes</span>
    <span class="over-15">Over 15 minutes</span>
    <span class="unknown">Unknown</span>
</div>
"""

    for server in data.get("items", []):
        for replica in server.get("data", []):
            replica_id = replica.get("replica_id", "N/A")

            if replica_id in ["65535", "N/A"]:
                continue

            replica_root = replica.get("replica_root", "N/A")
            max_csn = replica.get("maxcsn", "N/A")

            html_output += f"""
<table>
<tr>
    <th colspan="7" class="server-header">Server: {server.get("name", "N/A")}</th>
</tr>
<tr>
    <td colspan="7" class="replica-details">
        Replica ID: {replica_id} | Replica Root: {replica_root} | Max CSN: {max_csn}
    </td>
</tr>
<tr>
    <th>Replica</th>
    <th>Replication Lag Time</th>
    <th>Last Update Status</th>
    <th>Update Started</th>
    <th>Update Ended</th>
    <th>Replication Status</th>
    <th>Replica Enabled</th>
</tr>
"""

            for agreement in replica.get("agmts_status", []):
                lag_time = ", ".join(agreement.get("replication-lag-time", ["Unknown"]))
                lag_class = get_lag_class(lag_time)

                last_update_status = ", ".join(agreement.get("last-update-status", ["Unknown"]))

                if "Error (0)" not in last_update_status:
                    last_update_status = f'<span class="error-text">{last_update_status}</span>'

                html_output += f"""
<tr>
    <td>{", ".join(agreement.get("replica", ["N/A"]))}</td>
    <td class="{lag_class}">{lag_time}</td>
    <td>{last_update_status}</td>
    <td>{", ".join(agreement.get("last-update-start", ["N/A"]))}</td>
    <td>{", ".join(agreement.get("last-update-end", ["N/A"]))}</td>
    <td>{", ".join(agreement.get("replication-status", ["N/A"]))}</td>
    <td>{", ".join(agreement.get("replica-enabled", ["N/A"]))}</td>
</tr>
"""

            html_output += "</table>"

    html_output += """
</body>
</html>
"""

    Path(OUTPUT_FILE).write_text(html_output)
    print(f"HTML report generated successfully: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
