import { useState } from "react";

import { useAuth } from "../../auth/useAuth";
import { PageHeader, StatCard } from "../../components/widgets";
import { formatNumber } from "../../utils/format";
import { bmiCategory } from "../../utils/labels";
import { ProfileForm } from "./ProfileForm";
import { profileKey } from "./profileInput";
import { WeightSection } from "./WeightSection";

export function ProfilePage() {
  const { user } = useAuth();
  const profile = user?.profile ?? null;
  const [saved, setSaved] = useState(false);

  return (
    <section className="stack">
      <PageHeader title="Профіль" />
      {profile && (
        <div className="grid grid--stats">
          <StatCard label="ІМТ" value={formatNumber(profile.bmi)} hint={bmiCategory(profile.bmi)} />
          <StatCard label="Вік" value={`${profile.age} р.`} />
          <StatCard label="Вага" value={`${formatNumber(profile.weight_kg)} кг`} />
        </div>
      )}
      {/* Re-created when the profile changes (e.g. a new weight entry) so it never shows stale data. */}
      <ProfileForm
        key={profileKey(profile)}
        profile={profile}
        saved={saved}
        onSavedChange={setSaved}
      />
      <WeightSection hasProfile={profile !== null} />
    </section>
  );
}
