import { OperatorDashboard } from "@/components/operator-dashboard";
import { fetchDashboardData } from "@/lib/api";

export default async function Home() {
  let initialData;
  try {
    initialData = await fetchDashboardData();
  } catch {
    initialData = {
      calls: [],
      bookings: [],
      escalations: [],
      selectedDetail: null
    };
  }

  return <OperatorDashboard initialData={initialData} />;
}
