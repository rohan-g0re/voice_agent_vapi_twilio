export type CallRecord = {
  id: number;
  vapi_call_id: string;
  caller_phone?: string | null;
  caller_name?: string | null;
  status: string;
  transcript?: string | null;
  summary?: string | null;
  started_at?: string | null;
  ended_at?: string | null;
  primary_intent?: string | null;
  extracted_details?: Record<string, unknown>;
  has_booking?: number | boolean;
  has_escalation?: number | boolean;
  created_at: string;
  updated_at: string;
};

export type BookingRecord = {
  id: number;
  call_id: number;
  caller_name: string;
  caller_phone: string;
  service_reason: string;
  preferred_time: string;
  notes?: string | null;
  status: string;
  created_at: string;
  updated_at: string;
};

export type EscalationRecord = {
  id: number;
  call_id: number;
  caller_name: string;
  caller_phone: string;
  urgency_reason: string;
  raw_trigger_text?: string | null;
  sms_status: string;
  status: string;
  created_at: string;
  updated_at: string;
};

export type ToolEvent = {
  id: number;
  tool_name: string;
  vapi_tool_call_id?: string | null;
  request_payload: Record<string, unknown>;
  result?: Record<string, unknown> | null;
  error?: string | null;
  created_at: string;
};

export type CallDetail = {
  call: CallRecord;
  bookings: BookingRecord[];
  escalations: EscalationRecord[];
  tool_events: ToolEvent[];
};

export type DashboardData = {
  calls: CallRecord[];
  bookings: BookingRecord[];
  escalations: EscalationRecord[];
  selectedDetail?: CallDetail | null;
};

export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

async function getJson<T>(path: string, apiBaseUrl = API_BASE_URL): Promise<T> {
  const response = await fetch(`${apiBaseUrl}${path}`, {
    cache: "no-store",
    headers: { Accept: "application/json" }
  });
  if (!response.ok) {
    throw new Error(`Request failed for ${path}: ${response.status}`);
  }
  return response.json() as Promise<T>;
}

export async function fetchDashboardData(apiBaseUrl = API_BASE_URL): Promise<DashboardData> {
  const [callsResponse, bookingsResponse, escalationsResponse] = await Promise.all([
    getJson<{ calls: CallRecord[] }>("/api/calls", apiBaseUrl),
    getJson<{ bookings: BookingRecord[] }>("/api/bookings", apiBaseUrl),
    getJson<{ escalations: EscalationRecord[] }>("/api/escalations", apiBaseUrl)
  ]);
  const firstCall = callsResponse.calls[0];
  const selectedDetail = firstCall
    ? await getJson<CallDetail>(`/api/calls/${firstCall.id}`, apiBaseUrl)
    : null;

  return {
    calls: callsResponse.calls,
    bookings: bookingsResponse.bookings,
    escalations: escalationsResponse.escalations,
    selectedDetail
  };
}

export async function fetchCallDetail(
  callId: number,
  apiBaseUrl = API_BASE_URL
): Promise<CallDetail> {
  return getJson<CallDetail>(`/api/calls/${callId}`, apiBaseUrl);
}
