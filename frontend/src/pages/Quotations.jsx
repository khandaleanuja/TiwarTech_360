import { useEffect, useState } from "react";
import { Button } from "@mui/material";
import api from "../api.js";
import ResourcePage from "../components/ResourcePage.jsx";

export default function Quotations() {
  const role = localStorage.getItem("role");
  const isClient = role === "client";
  const isAdmin = ["super_admin", "business_admin"].includes(role);
  const [leads, setLeads] = useState([]);

  useEffect(() => {
    if (!isClient) {
      api.get("/leads").then((res) =>
        setLeads(res.data.map((l) => ({ value: l.id, label: `#${l.id} ${l.contact_name}` }))));
    }
  }, [isClient]);

  const fields = [
    { name: "lead_id", label: "Lead", options: leads },
    { name: "scope", label: "Scope" },
    { name: "amount", label: "Amount", type: "number" },
    { name: "tax", label: "Tax", type: "number" },
    { name: "valid_until", label: "Valid until", type: "date" },
    { name: "organisation_id", label: "Company ID (visitor lead only)", type: "number", optional: true },
  ];

  function actions(row, send) {
    const url = `/quotations/${row.id}`;
    if (isClient) {
      if (row.status !== "sent") return null;
      const decide = (decision) =>
        send("put", `${url}/decision`, { decision, comment: window.prompt("Comment (optional)") || "" });
      return (
        <>
          <Button color="success" onClick={() => decide("approved")}>Approve</Button>
          <Button color="error" onClick={() => decide("rejected")}>Reject</Button>
        </>
      );
    }
    if (row.status === "draft") return <Button onClick={() => send("put", `${url}/send`)}>Send</Button>;
    if (row.status === "approved" && isAdmin) {
      return (
        <Button onClick={() => {
          const name = window.prompt("Project name");
          if (name) send("post", `${url}/project`, { name });
        }}>Create project</Button>
      );
    }
    return null;
  }

  return (
    <ResourcePage title="Quotations" url="/quotations"
      columns={["id", "scope", "amount", "tax", "status", "client_comment"]}
      fields={isClient ? undefined : fields} actions={actions} />
  );
}
