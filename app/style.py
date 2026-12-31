"""The style block every page starts with: the look of the maintainer's site, with nothing from outside.

The line before it has a phone lay the page out at its own width.
"""

BLOCK = """<meta name="viewport" content="width=device-width">
<style>
:root { --ink: #fff; --soft: #a3a3a3; --rule: #2b2b2b; --line: #7db4ff; }
* { box-sizing: border-box; }
body { background: #000; color: var(--ink); font: 17px/1.5 "Bricolage Grotesque", system-ui, sans-serif; width: min(66rem, 100% - 3rem); margin: 0 auto; padding: 2rem 0 6rem; }
a { color: inherit; text-underline-offset: 0.25em; text-decoration-thickness: 1px; }
a:hover, summary:hover { color: var(--line); }
:focus-visible { outline: 2px solid var(--line); outline-offset: 4px; }
h1 { font-size: clamp(2.5rem, 8vw, 5rem); line-height: 1; letter-spacing: -0.045em; margin: 2.5rem 0 1.5rem; overflow-wrap: anywhere; }
h2 { font-size: clamp(1.625rem, 3.4vw, 2.25rem); line-height: 1.1; letter-spacing: -0.03em; margin: 4rem 0 1.25rem; }
p { max-width: 42rem; }
.note, .shares { color: var(--soft); }
.good { background: #12351f; color: #86efac; }
.bad { background: #451519; color: #fca5a5; }
.plain { background: var(--rule); color: var(--ink); }
.good, .bad, .plain { display: inline-block; margin: 0 0 1.5rem; padding: 0.25rem 1rem; border-radius: 2rem; font-size: 1.375rem; font-weight: 700; }
.cards { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 14rem), 1fr)); gap: 1.5rem; }
.card { padding-top: 0.75rem; border-top: 2px solid var(--line); }
.label { display: block; color: var(--soft); font-size: 1rem; }
.value { display: block; font-size: 1.75rem; font-weight: 700; letter-spacing: -0.02em; }
dl { display: flex; flex-wrap: wrap; gap: 0.5rem 2rem; }
dt { color: var(--soft); }
dt, dd { display: inline; margin: 0; }
dd { margin-right: 1rem; }
form { display: inline-block; margin: 1rem 1rem 0 0; }
button { padding: 0.375rem 1.25rem; border: 1px solid var(--line); border-radius: 2rem; background: none; color: var(--ink); font: inherit; cursor: pointer; }
button:hover { background: var(--line); color: #000; }
div[data-part^=chart] { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 24rem), 1fr)); gap: 1rem; }
div[data-part^=chart] img { display: block; width: 100%; height: auto; }
details { padding: 0.75rem 0; border-top: 1px solid var(--rule); overflow-x: auto; }
summary { cursor: pointer; }
table { border-collapse: collapse; margin: 1rem 0 2rem; font-size: 1rem; }
caption { padding-bottom: 0.5rem; font-size: 1.25rem; font-weight: 700; text-align: left; }
th { color: var(--soft); font-weight: 400; }
th, td { padding: 0.375rem 1.5rem 0.375rem 0; border-bottom: 1px solid var(--rule); text-align: left; vertical-align: top; }
td[data-field=day] { white-space: nowrap; }
</style>
"""
