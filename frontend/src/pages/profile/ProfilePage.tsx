import { useAuth } from "../../auth/useAuth";
import { PageHeader, StatCard } from "../../components/widgets";
import { formatNumber } from "../../utils/format";
import { bmiCategory } from "../../utils/labels";
import { ProfileForm } from "./ProfileForm";
import { WeightSection } from "./WeightSection";

export function ProfilePage() {
  const { user } = useAuth();
  const profile = user?.profile ?? null;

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
      <ProfileForm key={profile ? "filled" : "empty"} profile={profile} />
      <WeightSection hasProfile={profile !== null} />
    </section>
  );
}
