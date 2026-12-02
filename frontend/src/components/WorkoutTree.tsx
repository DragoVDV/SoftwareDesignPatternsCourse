import type { WorkoutNode } from "../api/types";
import { formatNumber, pluralize } from "../utils/format";

function describe(node: WorkoutNode): string {
  if (node.kind === "BLOCK")
    return node.rounds ? pluralize(node.rounds, ["коло", "кола", "кіл"]) : "блок";
  const parts: string[] = [];
  if (node.sets) parts.push(`${node.sets} підх.`);
  if (node.reps) parts.push(`${node.reps} повт.`);
  return parts.join(" × ");
}

function TreeNode({ node }: { node: WorkoutNode }) {
  const details = describe(node);
  return (
    <li className={`tree__node tree__node--${node.kind.toLowerCase()}`}>
      <div className="tree__row">
        <span className="tree__name">
          {node.kind === "BLOCK" ? "▸ " : ""}
          {node.name}
        </span>
        {details && <span className="badge">{details}</span>}
        <span className="muted tree__meta">
          {formatNumber(node.duration_min)} хв · {formatNumber(node.calories)} ккал
        </span>
      </div>
      {node.children.length > 0 && (
        <ul className="tree">
          {node.children.map((child, index) => (
            <TreeNode key={index} node={child} />
          ))}
        </ul>
      )}
    </li>
  );
}

/** Renders the Composite workout structure: exercises and nested blocks. */
export function WorkoutTree({ items }: { items: WorkoutNode[] }) {
  return (
    <ul className="tree tree--root" aria-label="Структура тренування">
      {items.map((node, index) => (
        <TreeNode key={index} node={node} />
      ))}
    </ul>
  );
}
