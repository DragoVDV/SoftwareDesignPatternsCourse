import { useState, type FormEvent } from "react";
import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { ErrorMessage } from "../../components/ErrorMessage";
import { QueryState } from "../../components/QueryState";
import { useAddWeight, useWeights } from "../../queries/fitness";
import { useChartPalette } from "../../theme/useChartPalette";
import { formatDate } from "../../utils/format";

export function WeightSection({ hasProfile }: { hasProfile: boolean }) {
  const [weight, setWeight] = useState("");
  const query = useWeights();
  const add = useAddWeight();
  const palette = useChartPalette();
  const axis = { stroke: palette.grid, tick: { fill: palette.axis } };

  const handleSubmit = (event: FormEvent) => {
    event.preventDefault();
    add.mutate(Number(weight), { onSuccess: () => setWeight("") });
  };

  return (
    <div className="card stack">
      <h2>Вага</h2>
      <form className="row" onSubmit={handleSubmit}>
        <label className="field">
          Поточна вага, кг
          <input
            type="number"
            step="0.1"
            min={30}
            max={300}
            required
            value={weight}
            onChange={(event) => setWeight(event.target.value)}
          />
        </label>
        <button
          type="submit"
          className="btn btn--primary"
          disabled={!hasProfile || add.isPending || !weight}
        >
          Записати
        </button>
      </form>
      {!hasProfile && <p className="muted">Спочатку збережіть профіль.</p>}
      {add.isError && <ErrorMessage error={add.error} />}
      <QueryState
        query={query}
        empty={(entries) => entries.length === 0}
        emptyText="Історія ваги порожня."
      >
        {(entries) => (
          <ResponsiveContainer width="100%" height={220}>
            <LineChart data={entries}>
              <CartesianGrid strokeDasharray="3 3" stroke={palette.grid} />
              <XAxis
                {...axis}
                dataKey="date"
                tickFormatter={(value: string) => formatDate(value)}
              />
              <YAxis {...axis} domain={["dataMin - 2", "dataMax + 2"]} />
              <Tooltip
                labelFormatter={(value: string) => formatDate(value)}
                contentStyle={{
                  background: palette.tooltip.background,
                  borderColor: palette.tooltip.border,
                  color: palette.tooltip.color,
                  borderRadius: 10,
                }}
              />
              <Line
                dataKey="weight_kg"
                name="Вага, кг"
                stroke={palette.series[0]}
                strokeWidth={2}
              />
            </LineChart>
          </ResponsiveContainer>
        )}
      </QueryState>
    </div>
  );
}
