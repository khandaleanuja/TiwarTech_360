import ResourcePage, { Choice } from "../components/ResourcePage.jsx";

export default function Clients() {
  return (
    <ResourcePage title="Clients" url="/clients"
      columns={["id", "name", "phone", "address", "status"]}
      actions={(row, send) => (
        <Choice value={row.status} options={["pending", "approved", "suspended"]}
          onChange={(status) => send("put", `/clients/${row.id}/status`, { status })} />
      )} />
  );
}
