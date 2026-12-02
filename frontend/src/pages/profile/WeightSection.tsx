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
import { formatDate } from "../../utils/format";

export function WeightSection({ hasProfile }: { hasProfile: boolean }) {
  const [weight, setWeight] = useState("");
  const query = useWeights();
  const add = useAddWeight();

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
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="date" tickFormatter={(value: string) => formatDate(value)} />
              <YAxis domain={["dataMin - 2", "dataMax + 2"]} />
              <Tooltip labelFormatter={(value: string) => formatDate(value)} />
              <Line dataKey="weight_kg" name="Вага, кг" stroke="#2563eb" />
            </LineChart>
          </ResponsiveContainer>
        )}
      </QueryState>
    </div>
  );
}
