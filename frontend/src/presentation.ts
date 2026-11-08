/** Presentation only: never round data before analysis or determine qualification. */
export const format = (n: number | null | undefined, d = 1): string => {
  if (typeof n !== "number" || !Number.isFinite(n)) return "—";
  const text = n.toFixed(d);
  return Number(text) === 0 ? (0).toFixed(d) : text;
};
export function ordinal(n: number): string {
  if (!Number.isFinite(n)) return "—";
  const rounded = Math.round(n), last = rounded % 100;
  const suffix = last >= 11 && last <= 13 ? "th" : ({1:"st",2:"nd",3:"rd"}[rounded % 10] ?? "th");
  return `${rounded}${suffix}`;
}
/** Count only the final retained relationships, once per stable finding ID. */
export function displayedRelationships<T extends {id:string; displayed:boolean; type:string; questions:string[]}>(items: T[]): T[] {
  return [...new Map(items.filter(i => i.displayed && i.type !== "Score Difference" &&
    (i.questions.length === 2 || i.questions.length === 3)).map(i => [i.id, i])).values()];
}
export const technicalFormat = (n: number | null | undefined): string =>
  typeof n === "number" && Number.isFinite(n)
    ? n.toPrecision(6)
    : "Not evaluable";
export const scoreTone = (
  mean: number,
): "low" | "moderate" | "high" | "unavailable" =>
  !Number.isFinite(mean)
    ? "unavailable"
    : mean >= 4
      ? "high"
      : mean >= 3
        ? "moderate"
        : "low";
export const scoreColors = {
  low: "#945446",
  moderate: "#80651f",
  high: "#4f6842",
  unavailable: "#d9ded4",
};
export const scoreColor = (mean: number) => scoreColors[scoreTone(mean)];

/** Absolute 1–5 score gradient; benchmark gaps and correlations never enter it. */
export function heatColor(mean: number): string {
  if (!Number.isFinite(mean)) return "#f4f5ef";
  const n = Math.min(5, Math.max(1, mean));
  const red = [207, 139, 126],
    yellow = [235, 211, 134],
    green = [113, 157, 111];
  const [a, b, t]: [number[], number[], number] =
    n <= 3 ? [red, yellow, (n - 1) / 2] : [yellow, green, (n - 3) / 2];
  return `rgb(${a.map((value, i) => Math.round(value + (b[i] - value) * t)).join(", ")})`;
}
export const hierarchyLabel = (label: string) =>
  label === "Individual" ? "Individual Contribution" : label;
export function hierarchyPalette(label: string) {
  switch (hierarchyLabel(label)) {
    case "Basic Needs":
      return { fill: "#edf1e5", stroke: "#91a778" };
    case "Individual Contribution":
      return { fill: "#f0eee5", stroke: "#b4a06c" };
    case "Teamwork":
      return { fill: "#e8f0ee", stroke: "#83aaa2" };
    case "Growth":
      return { fill: "#eeecf1", stroke: "#a192b2" };
    default:
      return { fill: "#eceee7", stroke: "#687360" };
  }
}
export function relationshipStyle(r: number) {
  const magnitude = Math.abs(r);
  return magnitude > 0.7
    ? { label: "Strong", color: "#526e43" }
    : magnitude >= 0.4
      ? { label: "Moderate", color: "#89611b" }
      : { label: "Weak", color: "#9b5f51" };
}

// Preserve the existing team palette under filtering, not array position.
export function teamColor(teamId: string): string {
  const palette = [
    "#778865",
    "#b09b68",
    "#8e9da3",
    "#b88c80",
    "#8b7e9f",
    "#6b9692",
    "#a2a66a",
    "#8f9581",
    "#b9a18d",
    "#7f91aa",
    "#a2ac91",
  ];
  const ordinal = /T(\d+)$/.exec(teamId);
  const index = ordinal
    ? Number(ordinal[1]) - 1
    : [...teamId].reduce((n, c) => n + c.charCodeAt(0), 0);
  return palette[((index % palette.length) + palette.length) % palette.length];
}
