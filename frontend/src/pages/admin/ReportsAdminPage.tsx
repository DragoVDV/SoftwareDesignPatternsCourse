import { useState } from "react";

import { PeriodPicker } from "../../components/PeriodPicker";
import { QueryState } from "../../components/QueryState";
import { ReportView } from "../../components/ReportView";
import { PageHeader, Segmented } from "../../components/widgets";
import { useReport, type ReportName } from "../../queries/fitness";
import { defaultPeriod } from "../../utils/format";

const REPORTS: { value: ReportName; label: string }[] = [
  { value: "popularWorkouts", label: "R2 · Популярні тренування" },
  { value: "averageActivity", label: "R3 · Середня активність" },
];

export function ReportsAdminPage() {
  const [name, setName] = useState<ReportName>("popularWorkouts");
  const [period, setPeriod] = useState(() => defaultPeriod());
  const query = useReport(name, period);

  return (
    <section className="stack">
      <PageHeader title="Звіти" actions={<PeriodPicker value={period} onChange={setPeriod} />} />
      <Segmented label="Звіт" options={REPORTS} value={name} onChange={setName} />
      <QueryState query={query}>
        {(report) => (
          <>
            <h2>{report.title}</h2>
            <ReportView report={report} />
          </>
        )}
      </QueryState>
    </section>
  );
}
