import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import { OperatorDashboard } from "@/components/operator-dashboard";
import type { DashboardData } from "@/lib/api";

const emptyData: DashboardData = {
  calls: [],
  bookings: [],
  escalations: [],
  selectedDetail: null
};

const data: DashboardData = {
  calls: [
    {
      id: 1,
      vapi_call_id: "call-booking",
      caller_name: "Nino K.",
      caller_phone: "CALLER_PHONE_PLACEHOLDER",
      status: "ended",
      summary: "Caller requested a business tax consultation.",
      transcript: "assistant: Thanks for calling.\nuser: I need business tax help.",
      primary_intent: "booking",
      extracted_details: { service: "Business tax planning" },
      has_booking: 1,
      has_escalation: 0,
      created_at: "2026-06-02T18:00:00Z",
      updated_at: "2026-06-02T18:10:00Z",
      ended_at: "2026-06-02T18:10:00Z"
    },
    {
      id: 2,
      vapi_call_id: "call-urgent",
      caller_name: "George M.",
      caller_phone: "CALLER_PHONE_PLACEHOLDER",
      status: "ended",
      summary: "Caller has an IRS deadline tomorrow.",
      transcript: "user: The IRS deadline is tomorrow.",
      primary_intent: "urgent_escalation",
      extracted_details: { deadline: "tomorrow" },
      has_booking: 0,
      has_escalation: 1,
      created_at: "2026-06-02T19:00:00Z",
      updated_at: "2026-06-02T19:10:00Z",
      ended_at: "2026-06-02T19:10:00Z"
    }
  ],
  bookings: [
    {
      id: 1,
      call_id: 1,
      caller_name: "Nino K.",
      caller_phone: "CALLER_PHONE_PLACEHOLDER",
      service_reason: "Business tax planning",
      preferred_time: "Tuesday afternoon",
      notes: "Owns a restaurant",
      status: "new",
      created_at: "2026-06-02T18:05:00Z",
      updated_at: "2026-06-02T18:05:00Z"
    }
  ],
  escalations: [
    {
      id: 1,
      call_id: 2,
      caller_name: "George M.",
      caller_phone: "CALLER_PHONE_PLACEHOLDER",
      urgency_reason: "IRS deadline notice due tomorrow",
      raw_trigger_text: "The IRS deadline is tomorrow.",
      sms_status: "sent",
      status: "new",
      created_at: "2026-06-02T19:05:00Z",
      updated_at: "2026-06-02T19:05:00Z"
    }
  ],
  selectedDetail: {
    call: {
      id: 1,
      vapi_call_id: "call-booking",
      caller_name: "Nino K.",
      caller_phone: "CALLER_PHONE_PLACEHOLDER",
      status: "ended",
      summary: "Caller requested a business tax consultation.",
      transcript: "assistant: Thanks for calling.\nuser: I need business tax help.",
      primary_intent: "booking",
      extracted_details: { service: "Business tax planning" },
      has_booking: 1,
      has_escalation: 0,
      created_at: "2026-06-02T18:00:00Z",
      updated_at: "2026-06-02T18:10:00Z",
      ended_at: "2026-06-02T18:10:00Z"
    },
    bookings: [
      {
        id: 1,
        call_id: 1,
        caller_name: "Nino K.",
        caller_phone: "CALLER_PHONE_PLACEHOLDER",
        service_reason: "Business tax planning",
        preferred_time: "Tuesday afternoon",
        notes: "Owns a restaurant",
        status: "new",
        created_at: "2026-06-02T18:05:00Z",
        updated_at: "2026-06-02T18:05:00Z"
      }
    ],
    escalations: [],
    tool_events: [
      {
        id: 1,
        tool_name: "create-booking",
        vapi_tool_call_id: "tool-1",
        request_payload: {},
        result: { ok: true },
        created_at: "2026-06-02T18:05:00Z"
      }
    ]
  }
};

describe("OperatorDashboard", () => {
  it("renders an empty state when no calls exist", () => {
    render(<OperatorDashboard initialData={emptyData} />);

    expect(screen.getByText("No calls yet")).toBeInTheDocument();
    expect(screen.getByText("Total calls").closest("section")).toHaveTextContent("0");
  });

  it("displays booking and urgent badges", () => {
    render(<OperatorDashboard initialData={data} />);

    expect(screen.getAllByText("Booking").length).toBeGreaterThan(0);
    expect(screen.getAllByText("Urgent")[0]).toBeInTheDocument();
  });

  it("sorts urgent calls above non-urgent calls", () => {
    render(<OperatorDashboard initialData={data} />);

    const rows = screen.getAllByRole("button").filter((button) => button.className.includes("call-row"));
    expect(rows[0]).toHaveTextContent("George M.");
    expect(rows[1]).toHaveTextContent("Nino K.");
  });

  it("shows summary transcript extracted fields booking and tool event details", () => {
    render(<OperatorDashboard initialData={data} />);

    const detail = screen.getByLabelText("Call detail");
    expect(within(detail).getByText("Caller requested a business tax consultation.")).toBeInTheDocument();
    expect(within(detail).getAllByText("Business tax planning").length).toBeGreaterThan(0);
    expect(within(detail).getByText("Tuesday afternoon")).toBeInTheDocument();
    expect(within(detail).getByText("create-booking")).toBeInTheDocument();
    expect(within(detail).getByText(/business tax help/i)).toBeInTheDocument();
  });

  it("loads selected call detail when a row is clicked", async () => {
    const user = userEvent.setup();
    vi.stubGlobal(
      "fetch",
      vi.fn(async () => ({
        ok: true,
        json: async () => ({
          call: data.calls[1],
          bookings: [],
          escalations: data.escalations,
          tool_events: []
        })
      }))
    );

    render(<OperatorDashboard initialData={data} apiBaseUrl="http://test.local" />);
    await user.click(screen.getByText("George M."));

    expect(await screen.findByText("IRS deadline notice due tomorrow")).toBeInTheDocument();
    vi.unstubAllGlobals();
  });
});
