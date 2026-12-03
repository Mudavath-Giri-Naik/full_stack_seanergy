# UI Contract: SLA display (001-sla)

The client shows only server values. It does no date arithmetic and never sends `created_at`,
`deadline` or `overdue`.

## Types (`frontend/src/lib/api.ts`)

- `Ticket` gains `created_at: string; deadline: string; overdue: boolean`.
  `TicketInput` is unchanged.
- New `TicketSummary {total:number; active:number; overdue:number; resolved_closed:number; as_of:string}`.
- New helper `utcLabel(iso) -> "YYYY-MM-DD HH:MM UTC"`. It only formats; it computes nothing.

## Summary panel (`SlaSummary`, rendered at the top of `TicketList`)

- Accessible region: `<section aria-label="SLA summary">`.
- Shows four labelled values as text: `Total: N`, `Active: N`, `Overdue: N`, `Resolved/closed: N`.
- Loads on every mount (each navigation to Tickets) and reloads in the background every 30 s
  while mounted. Previous values stay visible during a refresh. The interval is cleared on unmount.
- Doesn't change when the list's status or priority filter or page changes.
- An error is shown through the existing `Feedback` component with a retry button.

## Ticket list item and ticket detail

- Text `Deadline: 2026-12-04 09:00 UTC`.
- An SLA status text label next to it: `Overdue` when `overdue` is true, otherwise `On time`.
  Color or styling may be added, but the text is always present.
- The detail view shows the same two lines. After an agent saves a status, the reloaded ticket
  shows the updated SLA status.

## Stable selectors for Playwright

- `getByRole('region',{name:'SLA summary'})` with its texts `Overdue: N`, `Active: N` and so on.
- Per ticket item: `getByRole('listitem').filter({hasText:'<title>'})`, then the texts `Deadline:`
  and `Overdue` or `On time`.
