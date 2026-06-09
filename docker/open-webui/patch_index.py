from pathlib import Path


index = Path("/app/build/index.html")
html = index.read_text()
tag = '\n\t\t<script src="/static/coachos-questionnaire.js?v=20260609-2" defer crossorigin="use-credentials"></script>'

if "coachos-questionnaire.js" not in html:
    html = html.replace(
        '\n\t\t<script src="/static/loader.js" defer crossorigin="use-credentials"></script>',
        '\n\t\t<script src="/static/loader.js" defer crossorigin="use-credentials"></script>' + tag,
        1,
    )
else:
    html = html.replace(
        '\n\t\t<script src="/static/coachos-questionnaire.js" defer crossorigin="use-credentials"></script>',
        tag,
    )

index.write_text(html)
