import {
  Bar,
  CartesianGrid,
  ComposedChart,
  Legend,
  Line,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import type { Cell, Report } from "../api/types";
import { formatDate, formatNumber } from "../utils/format";
import { WORKOUT_TYPES } from "../utils/labels";

const COLORS = ["#2563eb", "#16a34a", "#d97706", "#9333ea", "#dc2626"];
const CHART_HEIGHT = 300;
const MAX_BAR_WIDTH = 56;

function formatCell(value: Cell): string {
  if (value === null) return "—";
  if (typeof value === "number") return formatNumber(value);
  if (value in WORKOUT_TYPES) return WORKOUT_TYPES[value as keyof typeof WORKOUT_TYPES];
  return /^\d{4}-\d{2}-\d{2}$/.test(value) ? formatDate(value) : value;
}

/** Renders any report of the common {columns, rows, chart} shape: chart plus table. */
export function ReportView({ report }: { report: Report }) {
  const { chart } = report;
  const hasLines = chart.series.some((series) => series.kind === "line");
  const hasBars = chart.series.some((series) => series.kind === "bar");

  return (
    <div className="report">
      <div className="card report__chart">
        <ResponsiveContainer width="100%" height={CHART_HEIGHT}>
          <ComposedChart data={chart.points}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey={chart.x_key} tickFormatter={(value: Cell) => formatCell(value)} />
            <YAxis yAxisId="left" />
            {hasLines && hasBars && <YAxis yAxisId="right" orientation="right" />}
            <Tooltip
              labelFormatter={(value: Cell) => formatCell(value)}
              formatter={(value: number) => formatNumber(value)}
            />
            <Legend />
            {chart.series.map((series, index) =>
              series.kind === "bar" ? (
                <Bar
                  key={series.key}
                  yAxisId="left"
                  dataKey={series.key}
                  name={series.title}
                  maxBarSize={MAX_BAR_WIDTH}
                  fill={COLORS[index % COLORS.length]}
                />
              ) : (
                <Line
                  key={series.key}
                  yAxisId={hasBars ? "right" : "left"}
                  dataKey={series.key}
                  name={series.title}
                  stroke={COLORS[index % COLORS.length]}
                  connectNulls
                />
              ),
            )}
          </ComposedChart>
        </ResponsiveContainer>
      </div>
      <div className="card table-wrap">
        <table>
          <thead>
            <tr>
              {report.columns.map((column) => (
                <th key={column.key}>{column.title}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {report.rows.map((row, index) => (
              <tr key={index}>
                {report.columns.map((column) => (
                  <td key={column.key}>{formatCell(row[column.key] ?? null)}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
        {report.rows.length === 0 && <p className="muted">За цей період даних немає.</p>}
      </div>
    </div>
  );
}
