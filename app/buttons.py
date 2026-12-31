"""The buttons of an idea's page: the paths a press answers, and the forms or the stopped line the page shows.

Standard library and app.ideas only. The press itself is answered by app/page.py, which checks the token.
"""

import html

from app import ideas


def pressed(path):
    """The idea and the action of a press to a button's path, the query cut; None for any other path."""
    parts = path.split("?")[0].split("/")
    if len(parts) != 4 or parts[0] or parts[1] != "idea":
        return None
    if parts[3] not in ("approve", "stop"):
        return None
    return parts[2], parts[3]


def forms(name, mine, token):
    """The stopped line of a stopped idea; otherwise its Approve form while it is proposed, then its Stop form."""
    stopped = [event for event in mine if event["event"] == "stopped"]
    if stopped:
        day = html.escape(stopped[-1]["day"])
        return f'<p data-field="stopped">stopped on {day}</p>\n'
    approve = ""
    if ideas.state(mine) == "proposed":
        approve = _form(name, "approve", "Approve", token)
    note = "Stop ends this idea for good: nothing more can be done with it."
    return (
        approve + _form(name, "stop", "Stop", token) + f'<p class="note">{note}</p>\n'
    )


def _form(name, action, label, token):
    """A form that posts the page's token to one button's path; no data-field or data-part on it."""
    return (
        f'<form method="post" action="/idea/{html.escape(name)}/{action}" data-button="{action}">'
        f'<input type="hidden" name="token" value="{html.escape(token)}">'
        f"<button>{label}</button></form>\n"
    )
