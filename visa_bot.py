import os
import requests
from bs4 import BeautifulSoup

BOT_TOKEN = os.environ["BOT_TOKEN"]
CHAT_ID = "1499110605"
F1_URL = "https://checkvisaslots.com/latest-us-visa-availability/f-1-regular/"

def send_alert(text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    requests.post(url, json={"chat_id": CHAT_ID, "text": text, "parse_mode": "Markdown"}, timeout=10)

def check_once():
    res = requests.get(F1_URL, headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
    if res.status_code != 200:
        return

    soup = BeautifulSoup(res.text, "html.parser")
    for row in soup.find_all("tr"):
        cols = [c.get_text(" ", strip=True) for c in row.find_all("td")]
        if len(cols) >= 7:
            location = cols[0]
            if "VISA LOCATION" in location.upper():
                continue

            try:
                slots_count = int(cols[3])
            except ValueError:
                slots_count = 0

            total_dates = cols[4]
            last_seen = cols[5]
            relative_time = cols[6].lower()

            # Trigger only if slots > 0 and reported within the last 5 minutes
            is_fresh = "just now" in relative_time or any(f"{m} min" in relative_time for m in range(1, 15))

            if slots_count > 0 and is_fresh:
                slot_type = "Biometrics (OFC/VAC)" if "VAC" in location.upper() else "Consulate Interview"
                msg = (
                    f"🚨 *F-1 SLOTS OPEN NOW!* 🚨\n\n"
                    f"📍 *Location:* {location}\n"
                    f"📌 *Type:* {slot_type}\n"
                    f"🔢 *Slots Open:* {slots_count}\n"
                    f"📅 *Dates Available:* {total_dates}\n"
                    f"🕒 *Reported:* {relative_time} ({last_seen})\n"
                    f"🔗 [Open USVisaScheduling](https://www.usvisascheduling.com/)"
                )
                send_alert(msg)
                print(f"Alert sent: {location} ({slots_count} slots)")

if __name__ == "__main__":
    check_once()

