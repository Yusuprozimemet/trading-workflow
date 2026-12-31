"""The style block every page starts with: its colours and layout, with nothing from outside."""

BLOCK = """<style>
body { background: #f5f5f5; color: #333; font-family: system-ui, sans-serif; max-width: 1200px; margin: 0 auto; padding: 20px; }
section[data-part="summary"] { background: #fff; border-radius: 10px; padding: 20px; }
.good { background: #dcfce7; color: #166534; }
.bad { background: #fee2e2; color: #991b1b; }
.plain { background: #e5e7eb; color: #333; }
.good, .bad, .plain { display: inline-block; padding: 8px 16px; border-radius: 20px; font-weight: bold; }
.cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 16px; }
.card { background: #fff; border-radius: 10px; padding: 12px; border: 1px solid #ddd; }
.label { display: block; color: #666; font-size: 14px; }
.value { display: block; font-size: 24px; }
table { border-collapse: collapse; }
th, td { padding: 4px 8px; border-bottom: 1px solid #ddd; text-align: left; }
</style>
"""
