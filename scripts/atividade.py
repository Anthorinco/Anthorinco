"""Gera a arte do perfil usando somente a CLI do GitHub e a biblioteca padrão."""
from collections import Counter
from html import escape
from pathlib import Path
import json
import subprocess

query = """
query($endCursor: String) {
  user(login:"Anthorinco") {
    contributionsCollection {
      totalCommitContributions
      contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }
    }
    repositories(first:100, after:$endCursor, privacy:PUBLIC, isFork:false, ownerAffiliations:[OWNER]) {
      nodes { primaryLanguage { name } }
      pageInfo { hasNextPage endCursor }
    }
  }
}
"""
pages = json.loads(subprocess.check_output([
    "gh", "api", "graphql", "--paginate", "--slurp", "-f", "query=" + query
]))
users = [page["data"]["user"] for page in pages]
stats = users[0]["contributionsCollection"]
calendar = stats["contributionCalendar"]
weeks = calendar["weeks"]
languages = Counter(repo["primaryLanguage"]["name"] for user in users
                    for repo in user["repositories"]["nodes"] if repo["primaryLanguage"])
bars = []
counts = [sum(day["contributionCount"] for day in w["contributionDays"]) for w in weeks]
for i, count in enumerate(counts):
    height = max(4, round(90 * (count / max(1, max(counts))) ** .5))
    color = "#c0ff56" if count == max(counts) and count else "#a58af9" if count else "#383448"
    bars.append(f'<rect x="{445+i*13}" y="{165-height}" width="9" height="{height}" rx="4" fill="{color}"/>')
date = "/".join(reversed(weeks[-1]["contributionDays"][-1]["date"].split("-")))
ranking = " · ".join(f"{escape(lang)} ({num})" for lang,num in languages.most_common(4))
svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="270" viewBox="0 0 1200 270">
<title>Atividade de Anthorinco nos últimos 12 meses até {date}</title>
<rect width="1200" height="270" rx="24" fill="#100e1b"/>
<g font-family="monospace" font-size="20" fill="#d6cfee">
<text x="46" y="48" fill="#c0ff56">ÚLTIMOS 12 MESES</text>
<text x="445" y="48">CONTRIBUIÇÕES POR SEMANA</text>
<text x="1150" y="48" text-anchor="end">{date}</text>
<text x="44" y="130" font-size="68" font-weight="bold" fill="#f9f8ff">{stats['totalCommitContributions']}</text>
<text x="46" y="165">commits</text>
<text x="233" y="130" font-size="68" font-weight="bold" fill="#c3aaff">{calendar['totalContributions']}</text>
<text x="235" y="165">contribuições</text>
{''.join(bars)}
<path d="M46 196H1150" stroke="#39344b"/>
<text x="46" y="240" fill="#bbb0da">Repos públicos por linguagem</text>
<text x="1150" y="240" text-anchor="end" fill="#f8f7ff">{ranking}</text>
</g></svg>"""
Path("assets/atividade.svg").write_text(svg, encoding="utf-8")
