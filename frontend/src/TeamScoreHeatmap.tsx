import type { ScoreSummary } from "./types";
import { format, heatColor } from "./presentation";

export function TeamScoreHeatmap({ data }: { data: ScoreSummary }) {
  const questions = Object.keys(data.questions);
  return (
    <section
      className="team-score-map"
      aria-label="Team Engagement Score Heatmap"
    >
      <h3>Team Engagement Score Heatmap</h3>
      <p className="section-description">
        This displays the average scores for each survey question across{" "}
        {data.team_scores.length === 11 ? "all teams" : "your authorized team"},
        using a color gradient to highlight areas of strength and opportunities
        for improvement.
      </p>
      <p className="heatmap-scope">
        {data.year} survey · Absolute scores, not differences from the
        healthcare benchmark.
      </p>
      <div
        className="heatmap-scroll"
        tabIndex={0}
        role="region"
        aria-label="Scrollable team scores"
      >
        <table className="team-score-heatmap">
          <caption>
            Average employee-response scores by team and question · {data.year}
          </caption>
          <thead>
            <tr>
              <th scope="col" rowSpan={2}>
                Teams
              </th>
              <th colSpan={questions.length} scope="colgroup">
                Questions
              </th>
            </tr>
            <tr>
              {questions.map((q) => (
                <th key={q} scope="col">
                  {q}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {data.team_scores.map((team) => (
              <tr key={team.team_id}>
                <th scope="row">{team.team_name}</th>
                {questions.map((q) => (
                  <td
                    key={q}
                    style={{ backgroundColor: heatColor(team.means[q]) }}
                    title={`${team.team_name} · ${q} · ${data.year}: ${format(team.means[q])} out of 5`}
                    aria-label={`${team.team_name}, ${q}: ${format(team.means[q])} out of 5`}
                  >
                    {format(team.means[q])}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <div
        className="score-gradient-legend"
        aria-label="Score color scale from 1.0 low score to 5.0 high score"
      >
        <div
          style={{
            background: `linear-gradient(to right, ${heatColor(1)}, ${heatColor(3)}, ${heatColor(5)})`,
          }}
        />
        <span>1.0 · Low score</span>
        <span>3.0</span>
        <span>5.0 · High score</span>
      </div>
    </section>
  );
}
