import { Button } from "@mui/material";
import ResourcePage from "../components/ResourcePage.jsx";
import useOptions from "../useOptions.js";

export default function Invoices() {
  const isClient = localStorage.getItem("role") === "client";
  const projects = useOptions(isClient ? null : "/projects", (p) => p.name);

  return (
    <ResourcePage title="Invoices" url="/invoices"
      columns={["invoice_number", "project", "total", "paid", "balance", "due_date", "status"]}
      fields={isClient ? undefined : [
        { name: "project_id", label: "Project", options: projects },
        { name: "total", label: "Total", type: "number" },
        { name: "due_date", label: "Due date", type: "date" },
      ]}
      actions={isClient ? undefined : (row, send) => row.status !== "paid" && (
        <Button onClick={() => {
          const amount = window.prompt(`Amount received (balance ${row.balance})`);
          if (amount) send("post", `/invoices/${row.id}/payments`, { amount });
        }}>Record payment</Button>
      )} />
  );
}
