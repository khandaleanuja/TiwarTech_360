import ResourcePage, { Choice } from "../components/ResourcePage.jsx";

const STAGES = ["new", "contacted", "qualified", "proposal", "negotiation", "won", "lost"];

export default function Leads() {
  return (
    <ResourcePage title="Leads" url="/leads"
      columns={["id", "contact_name", "contact_email", "requirements", "owner"]}
      actions={(row, send) => (
        <Choice value={row.stage} options={STAGES}
          onChange={(stage) => send("put", `/leads/${row.id}`,
            { stage, notes: row.notes, follow_up_date: row.follow_up_date && new Date(row.follow_up_date).toISOString().slice(0, 10) })} />
      )} />
  );
}
