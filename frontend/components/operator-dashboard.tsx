"use client";

import {
  AlertTriangle,
  CalendarCheck,
  Clock3,
  MessageSquareText,
  PhoneCall,
  RefreshCcw,
  Siren,
  UserRound
} from "lucide-react";
import { useMemo, useState } from "react";

import {
  API_BASE_URL,
  BookingRecord,
  CallDetail,
  CallRecord,
  DashboardData,
  EscalationRecord,
  fetchCallDetail,
  fetchDashboardData
} from "@/lib/api";

type OperatorDashboardProps = {
  initialData: DashboardData;
  apiBaseUrl?: string;
};

function hasFlag(value: number | boolean | undefined): boolean {
  return value === true || value === 1;
}

function formatDate(value?: string | null): string {
  if (!value) return "Pending";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  return new Intl.DateTimeFormat("en-US", {
    month: "short",
    day: "numeric",
    hour: "numeric",
    minute: "2-digit"
  }).format(date);
}

function latestTime(calls: CallRecord[]): string {
  const first = calls[0];
  return formatDate(first?.ended_at ?? first?.updated_at ?? first?.created_at);
}

function Stat({
  label,
  value,
  icon,
  tone = "neutral"
}: {
  label: string;
  value: string | number;
  icon: React.ReactNode;
  tone?: "neutral" | "booking" | "urgent";
}) {
  return (
    <section className={`stat stat-${tone}`} aria-label={label}>
      <div className="stat-icon">{icon}</div>
      <div>
        <p>{label}</p>
        <strong>{value}</strong>
      </div>
    </section>
  );
}

function Badge({
  children,
  tone
}: {
  children: React.ReactNode;
  tone: "booking" | "urgent" | "quiet";
}) {
  return <span className={`badge badge-${tone}`}>{children}</span>;
}

function EmptyState() {
  return (
    <div className="empty-state">
      <PhoneCall aria-hidden="true" size={28} />
      <h2>No calls yet</h2>
      <p>Completed Vapi calls will appear here after the end-of-call webhook is received.</p>
    </div>
  );
}

function CallRow({
  call,
  selected,
  onSelect
}: {
  call: CallRecord;
  selected: boolean;
  onSelect: (call: CallRecord) => void;
}) {
  return (
    <button
      className={`call-row ${selected ? "selected" : ""} ${
        hasFlag(call.has_escalation) ? "urgent-row" : ""
      }`}
      onClick={() => onSelect(call)}
      type="button"
    >
      <span className="caller">
        <strong>{call.caller_name || "Unknown caller"}</strong>
        <small>{call.caller_phone || "No phone captured"}</small>
      </span>
      <span className="intent">{call.primary_intent || "Unlabeled"}</span>
      <span className="badges">
        {hasFlag(call.has_escalation) ? <Badge tone="urgent">Urgent</Badge> : null}
        {hasFlag(call.has_booking) ? <Badge tone="booking">Booking</Badge> : null}
        {!hasFlag(call.has_booking) && !hasFlag(call.has_escalation) ? (
          <Badge tone="quiet">Message</Badge>
        ) : null}
      </span>
      <span className="summary">{call.summary || "No summary yet"}</span>
      <time>{formatDate(call.ended_at ?? call.updated_at)}</time>
    </button>
  );
}

function FieldList({ detail }: { detail: CallDetail }) {
  const entries = Object.entries(detail.call.extracted_details ?? {});
  return (
    <dl className="field-list">
      <div>
        <dt>Name</dt>
        <dd>{detail.call.caller_name || "Not captured"}</dd>
      </div>
      <div>
        <dt>Phone</dt>
        <dd>{detail.call.caller_phone || "Not captured"}</dd>
      </div>
      <div>
        <dt>Intent</dt>
        <dd>{detail.call.primary_intent || "Unlabeled"}</dd>
      </div>
      {entries.map(([key, value]) => (
        <div key={key}>
          <dt>{key.replaceAll("_", " ")}</dt>
          <dd>{String(value)}</dd>
        </div>
      ))}
    </dl>
  );
}

function BookingCard({ booking }: { booking: BookingRecord }) {
  return (
    <article className="record-card booking-card">
      <header>
        <CalendarCheck size={16} aria-hidden="true" />
        <strong>{booking.service_reason}</strong>
      </header>
      <p>{booking.preferred_time}</p>
      {booking.notes ? <small>{booking.notes}</small> : null}
    </article>
  );
}

function EscalationCard({ escalation }: { escalation: EscalationRecord }) {
  return (
    <article className="record-card escalation-card">
      <header>
        <Siren size={16} aria-hidden="true" />
        <strong>{escalation.urgency_reason}</strong>
      </header>
      {escalation.raw_trigger_text ? <p>{escalation.raw_trigger_text}</p> : null}
      <small>SMS: {escalation.sms_status}</small>
    </article>
  );
}

function DetailPanel({ detail }: { detail: CallDetail | null | undefined }) {
  if (!detail) {
    return (
      <aside className="detail-panel">
        <div className="panel-empty">
          <MessageSquareText aria-hidden="true" />
          <p>Select a call to inspect transcript, fields, and tool events.</p>
        </div>
      </aside>
    );
  }

  return (
    <aside className="detail-panel" aria-label="Call detail">
      <header className="detail-header">
        <div>
          <p>Call detail</p>
          <h2>{detail.call.caller_name || "Unknown caller"}</h2>
        </div>
        {detail.escalations.length > 0 ? (
          <Badge tone="urgent">Urgent</Badge>
        ) : detail.bookings.length > 0 ? (
          <Badge tone="booking">Booking</Badge>
        ) : (
          <Badge tone="quiet">{detail.call.status}</Badge>
        )}
      </header>

      <section>
        <h3>Summary</h3>
        <p className="summary-block">{detail.call.summary || "No summary captured yet."}</p>
      </section>

      <section>
        <h3>Extracted fields</h3>
        <FieldList detail={detail} />
      </section>

      {detail.bookings.length > 0 ? (
        <section>
          <h3>Booking</h3>
          {detail.bookings.map((booking) => (
            <BookingCard booking={booking} key={booking.id} />
          ))}
        </section>
      ) : null}

      {detail.escalations.length > 0 ? (
        <section>
          <h3>Escalation</h3>
          {detail.escalations.map((escalation) => (
            <EscalationCard escalation={escalation} key={escalation.id} />
          ))}
        </section>
      ) : null}

      <section>
        <h3>Transcript</h3>
        <pre className="transcript">{detail.call.transcript || "No transcript captured yet."}</pre>
      </section>

      <section>
        <h3>Tool events</h3>
        <div className="tool-events">
          {detail.tool_events.length === 0 ? (
            <p>No tool events for this call.</p>
          ) : (
            detail.tool_events.map((event) => (
              <article key={event.id}>
                <strong>{event.tool_name}</strong>
                <small>{formatDate(event.created_at)}</small>
                {event.error ? <p>{event.error}</p> : null}
              </article>
            ))
          )}
        </div>
      </section>
    </aside>
  );
}

export function OperatorDashboard({
  initialData,
  apiBaseUrl = API_BASE_URL
}: OperatorDashboardProps) {
  const [data, setData] = useState<DashboardData>(initialData);
  const [selectedDetail, setSelectedDetail] = useState<CallDetail | null | undefined>(
    initialData.selectedDetail
  );
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const sortedCalls = useMemo(
    () =>
      [...data.calls].sort((a, b) => {
        const urgentDiff = Number(hasFlag(b.has_escalation)) - Number(hasFlag(a.has_escalation));
        if (urgentDiff !== 0) return urgentDiff;
        const aTime = new Date(a.ended_at ?? a.updated_at ?? a.created_at).getTime();
        const bTime = new Date(b.ended_at ?? b.updated_at ?? b.created_at).getTime();
        return bTime - aTime;
      }),
    [data.calls]
  );

  async function refresh() {
    setLoading(true);
    setError(null);
    try {
      const fresh = await fetchDashboardData(apiBaseUrl);
      setData(fresh);
      setSelectedDetail(fresh.selectedDetail ?? null);
    } catch (refreshError) {
      setError(refreshError instanceof Error ? refreshError.message : "Refresh failed");
    } finally {
      setLoading(false);
    }
  }

  async function selectCall(call: CallRecord) {
    setError(null);
    try {
      const detail = await fetchCallDetail(call.id, apiBaseUrl);
      setSelectedDetail(detail);
    } catch (detailError) {
      setError(detailError instanceof Error ? detailError.message : "Unable to load call");
    }
  }

  return (
    <main className="workspace">
      <header className="workspace-header">
        <div>
          <p>RamGrows Voice Front Desk</p>
          <h1>Operator dashboard</h1>
        </div>
        <button className="icon-button" onClick={refresh} type="button" aria-label="Refresh dashboard">
          <RefreshCcw size={18} aria-hidden="true" className={loading ? "spinning" : ""} />
        </button>
      </header>

      {error ? (
        <div className="error-banner" role="alert">
          <AlertTriangle size={16} aria-hidden="true" />
          {error}
        </div>
      ) : null}

      <section className="stats-grid" aria-label="Dashboard totals">
        <Stat label="Total calls" value={data.calls.length} icon={<PhoneCall size={18} />} />
        <Stat
          label="Bookings"
          value={data.bookings.length}
          icon={<CalendarCheck size={18} />}
          tone="booking"
        />
        <Stat
          label="Urgent"
          value={data.escalations.length}
          icon={<Siren size={18} />}
          tone="urgent"
        />
        <Stat label="Latest call" value={latestTime(sortedCalls)} icon={<Clock3 size={18} />} />
      </section>

      <section className="operator-layout">
        <div className="calls-panel">
          <div className="section-title">
            <h2>Recent calls</h2>
            <span>{sortedCalls.length} records</span>
          </div>
          {sortedCalls.length === 0 ? (
            <EmptyState />
          ) : (
            <div className="call-table" role="list" aria-label="Recent calls">
              {sortedCalls.map((call) => (
                <CallRow
                  call={call}
                  key={call.id}
                  selected={selectedDetail?.call.id === call.id}
                  onSelect={selectCall}
                />
              ))}
            </div>
          )}
        </div>

        <DetailPanel detail={selectedDetail} />
      </section>
    </main>
  );
}
