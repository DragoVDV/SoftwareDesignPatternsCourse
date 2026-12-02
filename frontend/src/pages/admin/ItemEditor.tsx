import type { WorkoutItemInput } from "../../api/admin";
import type { Exercise, WorkoutType } from "../../api/types";
import { newBlock, newExercise } from "../../utils/workoutTree";

interface Props {
  item: WorkoutItemInput;
  type: WorkoutType;
  exercises: Exercise[];
  onChange: (item: WorkoutItemInput) => void;
  onRemove: () => void;
}

function NumberField(props: {
  label: string;
  value: number | null | undefined;
  min?: number;
  step?: string;
  onChange: (value: number | null) => void;
}) {
  return (
    <label className="field field--compact">
      {props.label}
      <input
        type="number"
        required
        min={props.min ?? 1}
        step={props.step ?? "1"}
        value={props.value ?? ""}
        onChange={(event) => props.onChange(event.target.value ? Number(event.target.value) : null)}
      />
    </label>
  );
}

/** One node of the Composite tree: an exercise leaf or a block with its own children. */
export function ItemEditor({ item, type, exercises, onChange, onRemove }: Props) {
  const set = (patch: Partial<WorkoutItemInput>) => onChange({ ...item, ...patch });
  const setChild = (index: number, child: WorkoutItemInput | null) =>
    set({
      children: child
        ? item.children.map((current, i) => (i === index ? child : current))
        : item.children.filter((_, i) => i !== index),
    });

  if (item.kind === "EXERCISE") {
    return (
      <div className="item-editor item-editor--exercise">
        <label className="field field--compact">
          Вправа
          <select
            required
            value={item.exercise_id ?? ""}
            onChange={(event) => set({ exercise_id: Number(event.target.value) || null })}
          >
            <option value="">— оберіть —</option>
            {exercises.map((exercise) => (
              <option key={exercise.id} value={exercise.id}>
                {exercise.name}
              </option>
            ))}
          </select>
        </label>
        {type === "STRENGTH" ? (
          <>
            <NumberField label="Підходи" value={item.sets} onChange={(sets) => set({ sets })} />
            <NumberField label="Повтори" value={item.reps} onChange={(reps) => set({ reps })} />
          </>
        ) : (
          <NumberField
            label="Хвилин"
            value={item.duration_min}
            min={0.5}
            step="0.5"
            onChange={(duration_min) => set({ duration_min })}
          />
        )}
        <button
          type="button"
          className="btn btn--ghost"
          aria-label="Прибрати вправу"
          onClick={onRemove}
        >
          ✕
        </button>
      </div>
    );
  }

  return (
    <fieldset className="item-editor item-editor--block">
      <legend className="row">
        <label className="field field--compact">
          Назва блоку
          <input
            required
            maxLength={100}
            value={item.name ?? ""}
            onChange={(event) => set({ name: event.target.value })}
          />
        </label>
        <NumberField label="Кола" value={item.rounds} onChange={(rounds) => set({ rounds })} />
        <button
          type="button"
          className="btn btn--ghost"
          aria-label="Прибрати блок"
          onClick={onRemove}
        >
          ✕
        </button>
      </legend>
      {item.children.map((child, index) => (
        <ItemEditor
          key={index}
          item={child}
          type={type}
          exercises={exercises}
          onChange={(updated) => setChild(index, updated)}
          onRemove={() => setChild(index, null)}
        />
      ))}
      <div className="row">
        <button
          type="button"
          className="btn btn--ghost"
          onClick={() => set({ children: [...item.children, newExercise()] })}
        >
          + Вправа в блок
        </button>
        <button
          type="button"
          className="btn btn--ghost"
          onClick={() => set({ children: [...item.children, newBlock()] })}
        >
          + Вкладений блок
        </button>
      </div>
    </fieldset>
  );
}
