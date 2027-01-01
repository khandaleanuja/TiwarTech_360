import { Stack } from "@mui/material";
import ResourcePage, { Choice } from "../components/ResourcePage.jsx";
import useOptions from "../useOptions.js";

export default function Tickets() {
  const role = localStorage.getItem("role");
  const isClient = role === "client";
  const isAdmin = ["super_admin", "business_admin"].includes(role);
  const staff = useOptions(isAdmin ? "/staff" : null, (s) => s.name, (s) => s.role === "employee");

  function actions(row, send) {
    return (
      <Stack direction="row" spacing={1}>
        {isAdmin && (
          <Choice value={row.assignee_id || ""} options={staff.map((s) => s.value)}
            onChange={(assignee_id) => send("put", `/tickets/${row.id}/assign`, { assignee_id })} />
        )}
        <Choice value={row.status} options={["open", "in_progress", "resolved", "closed"]}
          onChange={(status) => {
            const response = window.prompt("Response to client", row.response || "");
            if (response !== null) send("put", `/tickets/${row.id}`, { status, response });
          }} />
      </Stack>
    );
  }

  const priorities = ["low", "medium", "high"].map((p) => ({ value: p, label: p }));

  return (
    <ResourcePage title="Support Tickets" url="/tickets"
      columns={["id", "category", "priority", "description", "status", "response"]}
      fields={isClient ? [
        { name: "category", label: "Category" },
        { name: "priority", label: "Priority", options: priorities },
        { name: "description", label: "Description" },
      ] : undefined}
      actions={isClient ? undefined : actions} />
  );
}
