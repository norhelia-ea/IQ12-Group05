"""Separate downstream QA; never edits or regenerates data."""
import json
import sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/"backend"),str(root)]
from iq12.data import DataRepository
repo=DataRepository()
reports=[]
for team in repo.teams:
    for year in range(2022,2027):
        analysis=repo.analysis(team["team_id"],year)
        reports.append({"team":team["team_name"],"year":year,"alpha":analysis["alpha"],"counts":analysis["coverage"],"shortfall":analysis["coverage_shortfall"],"types":{kind:sum(i["type"]==kind for i in analysis["inventory"]) for kind in ["Score Difference","Connected Strength","Connected Weakness","Unique Relationship"]},"issues":len({i["issue_id"] for i in analysis["inventory"]})})
(root/"runtime/coverage-report.json").write_text(json.dumps(reports,indent=2))
print(json.dumps({"team_years":len(reports),"shortfalls":sum(r["shortfall"] for r in reports),"tiers":{str(a):sum(r["alpha"]==a for r in reports) for a in [.05,.1,.15,.2]},"data_regenerated":False},indent=2))
