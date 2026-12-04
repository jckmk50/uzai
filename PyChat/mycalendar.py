import calendar
from datetime import datetime, date


def show_calendar(app):
    now = datetime.now()
    year = now.year
    month = now.month

    oylar = [
        "", "YANVAR", "FEVRAL", "MART", "APREL",
        "MAY", "IYUN", "IYUL", "AVGUST",
        "SENTABR", "OKTABR", "NOYABR", "DEKABR"
    ]

    hafta = ["Du", "Se", "Cho", "Pa", "Ju", "Sha", "Ya"]

    def chiqar():
        cal = calendar.Calendar(firstweekday=0)
        weeks = cal.monthdayscalendar(year, month)

        lines = [
            f"       {oylar[month]} {year}",
            "  ".join(hafta),
            "-" * 27
        ]

        for week in weeks:
            row = []

            for day in week:
                if day == 0:
                    row.append("  ")
                elif day == now.day and month == now.month and year == now.year:
                    row.append(f"[{day:02d}]")
                else:
                    row.append(f" {day:02d} ")

            lines.append(" ".join(row))

        lines.append("-" * 27)
        lines.append(f"Bugun: {now.strftime('%d.%m.%Y')}")
        lines.append(f"Hafta kuni: {hafta[now.weekday()]}")

        return "\n".join(lines)

    app.say(chiqar())

    app.card(
        "KALENDAR",
        f"{now.day:02d}",
        f"{oylar[month]} {year}"
    )